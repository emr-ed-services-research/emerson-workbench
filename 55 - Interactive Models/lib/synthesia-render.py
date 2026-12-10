# -*- coding: utf-8 -*-
"""Submit a lesson's Synthesia render spec and fetch the result.

    python lib/synthesia-render.py <lesson-NN.json> [--out DIR] [--no-wait]

The spec (e.g. Fisher 657 Working Model/synthesia/lesson-02.json) IS the
video. This sends it to POST /v2/videos, polls until it is complete, then
downloads the .mp4 and the .srt (the .srt is what retime-to-video.py reads).

KEY. Read from the SYNTHESIA_API_KEY environment variable, else from the
file named in SYNTHESIA_API_KEY_FILE. Never put the key in the repo.

TEST vs PAID. The spec's "test" flag is sent as written. test:true renders
free and watermarked. This script refuses to send test:false unless
--paid is passed, because that flip spends credits and needs Franz's
written approval (see the spec's own _about).

Keys beginning with "_" are our commentary and are stripped before sending.
A ctaSettings url still marked PLACEHOLDER is dropped with a warning.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.synthesia.io/v2/videos"


def key():
    k = os.environ.get("SYNTHESIA_API_KEY")
    if not k and os.environ.get("SYNTHESIA_API_KEY_FILE"):
        with open(os.environ["SYNTHESIA_API_KEY_FILE"], encoding="utf-8") as f:
            k = f.read()
    if not k or not k.strip():
        sys.exit("No key: set SYNTHESIA_API_KEY or SYNTHESIA_API_KEY_FILE.")
    return k.strip()


def strip(o):
    if isinstance(o, dict):
        return {a: strip(b) for a, b in o.items() if not a.startswith("_")}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o


def call(method, url, k, body=None):
    req = urllib.request.Request(
        url, method=method, headers={"Authorization": k, "Content-Type": "application/json"},
        data=json.dumps(body).encode("utf-8") if body is not None else None)
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s from %s: %s" % (e.code, url, e.read().decode("utf-8", "replace")))


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        sys.exit(__doc__)
    spec_path = args[0]
    out = args[args.index("--out") + 1] if "--out" in args else os.path.dirname(os.path.abspath(spec_path))
    with open(spec_path, encoding="utf-8") as f:
        spec = strip(json.load(f))

    if not spec.get("test", True) and "--paid" not in args:
        sys.exit("Spec has test:false (a paid render). Re-run with --paid only with Franz's written approval.")

    cta = spec.get("ctaSettings")
    if cta and "PLACEHOLDER" in cta.get("url", ""):
        print("warning: ctaSettings url is a placeholder; sending without a CTA")
        del spec["ctaSettings"]

    k = key()
    v = call("POST", API, k, spec)
    vid = v["id"]
    print("submitted", vid, "status", v.get("status"), "test" if spec.get("test", True) else "PAID")
    if "--no-wait" in args:
        return

    while v.get("status") not in ("complete", "failed", "rejected"):
        time.sleep(10)
        v = call("GET", API + "/" + vid, k)
        print("  status:", v.get("status"))
    if v["status"] != "complete":
        sys.exit("render ended as " + v["status"])

    stem = os.path.splitext(os.path.basename(spec_path))[0] + ("-TEST-render" if spec.get("test", True) else "")
    got = [("download", ".mp4", v.get("download"))]
    got.append(("srt", ".srt", (v.get("captions") or {}).get("srt")))
    for _, ext, url in got:
        if url:
            dest = os.path.join(out, stem + ext)
            urllib.request.urlretrieve(url, dest)
            print("wrote", dest)


if __name__ == "__main__":
    main()
