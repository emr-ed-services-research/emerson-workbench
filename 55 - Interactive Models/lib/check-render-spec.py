# -*- coding: utf-8 -*-
"""Check a Synthesia render spec against the things it points at.

    python lib/check-render-spec.py <model dir> [spec.json ...]

A render spec (synthesia/welcome.json, outro.json, lesson-02.json) is a
build sheet: it names a script file, a set of scene assets, and which
paragraph each scene speaks. Every one of those is a reference to
something outside the file, and references rot.

This checks three things, all of which were WRONG on the first draft of
welcome.json and outro.json -- which is the entire argument for the check
existing:

  scriptChars      declared vs the script file's real length. Both specs
                   had a guessed number (795 vs 811, 540 vs 527). A wrong
                   count is harmless on its own; what it means is that
                   nobody had actually opened the file.

  paragraph cover  every paragraph of the script must be spoken by
                   exactly one scene, and no scene may point at a
                   paragraph that does not exist. outro.json mapped three
                   scenes onto a four-paragraph script, which would have
                   silently dropped "Well done." in the editor.

  assets exist     every PNG a scene names must be on disk in footage/.

It deliberately does NOT check the spoken words against anything. The
.txt is the script, full stop -- a spec that carried a copy would be a
second source of truth, which is exactly how lesson 04 shipped saying
"the bench set range for the valve".

Exits 1 on any failure so a build can refuse to proceed.
"""
import io
import json
import os
import sys

NL = chr(10)


def paragraphs(path):
    txt = io.open(path, encoding="utf-8").read().strip()
    return txt, [p for p in txt.split(NL + NL) if p.strip()]


def check(model_dir, spec_path):
    name = os.path.basename(spec_path)
    spec = json.load(io.open(spec_path, encoding="utf-8"))
    ok = True

    if "scriptSource" not in spec:
        # lesson-02.json is the older, POSTable shape: it carries its
        # scriptText inline and addresses backgrounds by Synthesia asset
        # id, so there is no local script or PNG to check against. Say so
        # rather than crashing -- a spec this tool cannot check is a fact
        # about the tool, not a failure of the spec.
        print("  %-18s skipped: inline-script spec (no scriptSource); "
              "nothing local to verify" % name)
        return True

    src = os.path.join(model_dir, spec["scriptSource"])
    if not os.path.exists(src):
        print("  %-18s scriptSource %s MISSING" % (name, spec["scriptSource"]))
        return False
    txt, paras = paragraphs(src)

    declared = spec.get("scriptChars")
    if declared != len(txt):
        print("  %-18s scriptChars %s but the file is %d -- the declared "
              "number was never measured" % (name, declared, len(txt)))
        ok = False

    spoken = []
    for sc in spec.get("scenes", []):
        spoken.extend(sc.get("scriptParagraphs", []))
    want = list(range(1, len(paras) + 1))
    missing = [p for p in want if p not in spoken]
    extra = sorted(set(p for p in spoken if p not in want))
    dupes = sorted(set(p for p in spoken if spoken.count(p) > 1))
    if missing:
        print("  %-18s paragraphs %s are in the script but no scene speaks "
              "them -- they would be silently dropped"
              % (name, ", ".join(str(p) for p in missing)))
        ok = False
    if extra:
        print("  %-18s scenes point at paragraphs %s, which do not exist"
              % (name, ", ".join(str(p) for p in extra)))
        ok = False
    if dupes:
        print("  %-18s paragraphs %s are claimed by more than one scene"
              % (name, ", ".join(str(p) for p in dupes)))
        ok = False

    for sc in spec.get("scenes", []):
        for a in sc.get("assets", []):
            if not os.path.exists(os.path.join(model_dir, "footage", a)):
                print("  %-18s scene %s names footage/%s, which is not there"
                      % (name, sc.get("n"), a))
                ok = False

    if ok:
        print("  %-18s ok   %d chars, %d paragraphs, %d scenes"
              % (name, len(txt), len(paras), len(spec.get("scenes", []))))
    return ok


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    model_dir = argv[1]
    specs = argv[2:]
    if not specs:
        syn = os.path.join(model_dir, "synthesia")
        specs = [os.path.join(syn, f) for f in sorted(os.listdir(syn))
                 if f.endswith(".json")]
    print("render specs in %s" % model_dir)
    ok = all([check(model_dir, s) for s in specs])
    print(NL + ("all specs check out" if ok else "SPEC CHECK FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
