"""The Automation Lab — a local working surface for the model pipeline.

    python "60 - Flow Controls Microlearning/lab/serve.py"

WHY THIS IS LOCAL AND NOT AN ARTIFACT. A published artifact is sandboxed:
no filesystem, no local network, no shell. It cannot run a pipeline stage
or talk to a Claude session. This page has to reach a process on this
machine, so it is served from the vault and bound to 127.0.0.1. The
Ledger publishes; the lab does not, and should not — it holds absolute
paths, process control and work in progress.

Standard library only, the same bargain LoopBench's faceplate strikes:
nothing to install on a bench laptop, no build step, cursor-based polling
rather than websockets.

WHAT IT CAN RUN. Only the stages named in `stages.json`, by id. The page
cannot hand this server a command — `/run` takes a stage id and looks the
argv up. That matters: a local server that executes arbitrary strings
from a web page is a different and much worse thing than one that runs a
fixed, reviewable list.

`/ask` is the exception and is deliberate: it spawns `claude -p` in the
project directory so the lab is a place to work rather than only to
watch. The prompt is passed as a single argv element, never through a
shell.
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)                      # 60 - Flow Controls Microlearning
VAULT = os.path.dirname(PROJECT)
PORT = int(os.environ.get("LAB_PORT", "8657"))       # 657, for the first model

with open(os.path.join(HERE, "stages.json"), encoding="utf-8") as fh:
    SPEC = json.load(fh)

with open(os.path.join(HERE, "models.json"), encoding="utf-8") as fh:
    MODELS = json.load(fh)["models"]

STAGES = {s["id"]: s for s in SPEC["stages"]}
ACTIVE = {"id": "657"}          # the only model with a pipeline today


def model(mid=None):
    mid = mid or ACTIVE["id"]
    for m in MODELS:
        if m["id"] == mid:
            return m
    return MODELS[0]


def model_dir(mid=None):
    m = model(mid)
    return os.path.join(VAULT, m["dir"]) if m.get("dir") else None


def pipe_dir(mid=None):
    d = model_dir(mid)
    return os.path.join(d, "pipeline") if d else None

POPPLER = r"C:/Users/E1552882/poppler/poppler-26.02.0/Library/bin"
IOM = os.path.join(
    VAULT, "20 - Source Library", "Equipment Manuals", "Actuators",
    "instruction-manual-fisher-657-diaphragm-actuator-sizes-30-30i-"
    "through-70-70i-87-en-11746662.pdf")


def _expand(argv):
    """Fill the two placeholders a stage command may carry."""
    return [a.replace("{poppler}", POPPLER).replace("{iom}", IOM) for a in argv]


class Job:
    """One running thing. There is at most one, on purpose.

    The lab is a place to watch a stage and think about it, not a queue.
    Two stages running at once would also race on `parts2/`, which every
    stage from 4 onward writes into.
    """

    def __init__(self):
        self.lines: list[str] = []
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.label = ""
        self.started = 0.0
        self.ended = 0.0
        self.code: int | None = None

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def write(self, text: str) -> None:
        with self.lock:
            self.lines.append(text)

    def since(self, n: int) -> list[str]:
        with self.lock:
            return self.lines[n:]

    def count(self) -> int:
        with self.lock:
            return len(self.lines)

    def start(self, argv, cwd, label, stream_json: bool = False) -> None:
        if self.running:
            raise RuntimeError("something is already running")
        with self.lock:
            self.lines = []
        self.label = label
        self.started = time.time()
        self.ended = 0.0
        self.code = None
        self.stream_json = stream_json
        self.write("$ " + " ".join(shlex.quote(a) for a in argv))
        self.write("  in " + cwd)
        self.write("")
        self.proc = subprocess.Popen(
            argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", bufsize=1)
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self) -> None:
        assert self.proc and self.proc.stdout
        for line in self.proc.stdout:
            line = line.rstrip("\n")
            if getattr(self, "stream_json", False):
                for rendered in _render_event(line):
                    self.write(rendered)
            else:
                self.write(line)
        self.proc.wait()
        self.code = self.proc.returncode
        self.ended = time.time()
        self.write("")
        self.write("— exit %d in %d ms —"
                   % (self.code, int((self.ended - self.started) * 1000)))

    def stop(self) -> None:
        if self.running and self.proc:
            self.proc.terminate()
            self.write("")
            self.write("— stopped —")


def _render_event(line: str):
    """Turn one stream-json line into something a person reads.

    Everything unrecognised is dropped rather than dumped: the point of
    streaming is to show progress, and raw protocol is not progress.
    """
    line = line.strip()
    if not line or not line.startswith("{"):
        return [line] if line else []
    try:
        ev = json.loads(line)
    except ValueError:
        return []
    kind = ev.get("type")
    if kind == "system":
        sub = ev.get("subtype")
        if sub == "init":
            return ["· session up — %d tools" % len(ev.get("tools") or []), ""]
        if sub == "thinking_tokens":
            # A heartbeat while it thinks. Without something here the page
            # is silent for tens of seconds, which is what read as broken.
            return ["  · thinking (%s tokens)"
                    % ev.get("estimated_tokens", "?")]
        return []
    if kind == "user":
        # Tool results coming back. Worth a tick, not worth the payload.
        n = len((ev.get("message") or {}).get("content") or [])
        return ["  · %d result%s back" % (n, "" if n == 1 else "s")] if n else []
    if kind == "rate_limit_event":
        return []
    if kind == "assistant":
        out = []
        for block in (ev.get("message") or {}).get("content") or []:
            if block.get("type") == "text" and block.get("text", "").strip():
                out.append(block["text"].rstrip())
            elif block.get("type") == "tool_use":
                name = block.get("name", "?")
                inp = block.get("input") or {}
                hint = (inp.get("file_path") or inp.get("pattern")
                        or inp.get("command") or inp.get("prompt") or "")
                out.append("  → %s %s" % (name, str(hint)[:72]))
        return out
    if kind == "result":
        ms = ev.get("duration_ms") or ev.get("duration_api_ms") or 0
        cost = ev.get("total_cost_usd")
        tail = "· done in %.1f s" % (ms / 1000.0) if ms else "· done"
        if cost:
            tail += "  ($%.4f)" % cost
        return ["", tail]
    return []


JOB = Job()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):            # quiet; the page is the log
        pass

    def _send(self, status, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    # ---- GET ----------------------------------------------------------
    def do_GET(self):                                     # noqa: N802
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as fh:
                return self._send(200, fh.read(), "text/html; charset=utf-8")

        if path == "/stages":
            md = model_dir()
            out = []
            for st in SPEC["stages"]:
                art = st.get("art")
                exists = bool(art) and bool(md) and os.path.exists(
                    os.path.join(md, art.replace("/", os.sep)))
                out.append(dict(st, hasArt=exists))
            return self._send(200, {"stages": out, "active": model(),
                                    "hasPipeline": bool(md) and os.path.isdir(md)})

        if path == "/trials":
            spec_p = os.path.join(HERE, "trials", "rasterize-spec.json")
            res_p = os.path.join(HERE, "trials", "results.json")
            spec = res = None
            if os.path.exists(spec_p):
                with open(spec_p, encoding="utf-8") as fh:
                    spec = json.load(fh)
            if os.path.exists(res_p):
                # The harness rewrites this file at the end of a run. A read
                # landing mid-write used to throw here, 500 the route, and
                # leave the panel looking empty rather than broken.
                try:
                    with open(res_p, encoding="utf-8") as fh:
                        res = json.load(fh)
                except ValueError:
                    res = None
            return self._send(200, {"spec": spec, "results": res})

        if path.startswith("/trialart/"):
            name = os.path.basename(path[len("/trialart/"):])
            full = os.path.join(HERE, "trials", "out", name)
            if not os.path.exists(full):
                return self._send(404, {"error": "not here"})
            with open(full, "rb") as fh:
                return self._send(200, fh.read(), "image/png")

        if path == "/models":
            out = []
            for m in MODELS:
                d = os.path.join(VAULT, m["dir"]) if m.get("dir") else None
                out.append(dict(m, hasPipeline=bool(d) and os.path.isdir(d)))
            return self._send(200, {"models": out, "active": ACTIVE["id"]})

        if path == "/out":
            q = self.path.split("?", 1)[1] if "?" in self.path else ""
            since = 0
            for part in q.split("&"):
                if part.startswith("since="):
                    since = int(part[6:] or 0)
            return self._send(200, {
                "lines": JOB.since(since), "n": JOB.count(),
                "running": JOB.running, "label": JOB.label,
                "code": JOB.code,
                "ms": int(((JOB.ended or time.time()) - JOB.started) * 1000)
                      if JOB.started else 0})

        if path.startswith("/art/"):
            rel = path[len("/art/"):]
            # Only ever inside the model folder, whatever the URL claims.
            md = model_dir()
            if not md:
                return self._send(404, {"error": "no pipeline for this model"})
            full = os.path.normpath(os.path.join(md, rel))
            if not full.startswith(os.path.normpath(md)):
                return self._send(403, {"error": "outside the model"})
            if not os.path.exists(full):
                return self._send(404, {"error": "not here"})
            with open(full, "rb") as fh:
                return self._send(200, fh.read(), "image/png")

        return self._send(404, {"error": "no such route"})

    # ---- POST ---------------------------------------------------------
    def _raw_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_OPTIONS(self):                                 # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.end_headers()

    def do_POST(self):                                    # noqa: N802
        path = self.path.split("?")[0]

        if path == "/run":
            self._body_cache = self._body()
            sid = (self._body_cache.get("stage") or "").strip()
            st = STAGES.get(sid)
            if not st:
                return self._send(404, {"error": "no stage %r" % sid})
            if st.get("guard") and not self._body_cache.get("confirm"):
                # A guarded stage overwrites something committed. The page
                # has to say so and send confirm:true; a stray click must
                # not be able to re-derive geometry the model is built on.
                return self._send(428, {"guard": st["guard"],
                                        "stage": sid, "name": st["name"]})
            if not st.get("cmd"):
                return self._send(400, {
                    "error": "%s is a %s gate — it is not run from here"
                             % (st["name"], st.get("gate", "human"))})
            pd = pipe_dir()
            if not pd or not os.path.isdir(pd):
                return self._send(400, {
                    "error": "%s has no pipeline folder yet — this is where "
                             "the next model gets started, not run"
                             % model()["name"]})
            try:
                JOB.start(_expand(st["cmd"]), pd, st["name"])
            except Exception as exc:                      # noqa: BLE001
                return self._send(409, {"error": str(exc)})
            return self._send(200, {"ok": True, "label": st["name"]})

        if path == "/painter-log":
            # The painter posts what Franz actually does -- every erase
            # stroke and every fill, in order, with coordinates. Two uses:
            # it is ground truth for the leader removal (his strokes ARE
            # the correct answer), and each fill is a labelled point
            # prompt, which is exactly what SAM wants.
            #
            # Sent as text/plain so the browser treats it as a simple
            # request and skips the CORS preflight a file:// page would
            # otherwise fail.
            raw = self._raw_body()
            d = os.path.join(PROJECT, "lab", "painter", "sessions")
            os.makedirs(d, exist_ok=True)
            f = os.path.join(d, time.strftime("%Y-%m-%d") + ".jsonl")
            with open(f, "a", encoding="utf-8",
                      newline=chr(10)) as fh:
                fh.write(raw.decode("utf-8", "replace")
                         .rstrip(chr(10)) + chr(10))
            return self._send(200, {"ok": True})

        if path == "/ask":
            prompt = (self._body().get("prompt") or "").strip()
            if not prompt:
                return self._send(400, {"error": "empty prompt"})
            # stream-json so the page shows progress. Plain -p returns
            # NOTHING until the whole answer is done -- 35 s of a spinning
            # timer, which reads as broken. It was not broken; it was mute.
            argv = ["claude", "-p", prompt,
                    "--output-format", "stream-json", "--verbose"]
            try:
                JOB.start(argv, PROJECT, "ask", stream_json=True)
            except Exception as exc:                      # noqa: BLE001
                return self._send(409, {"error": str(exc)})
            return self._send(200, {"ok": True})

        if path == "/trial":
            only = self._body().get("only") or []
            argv = [sys.executable,
                    os.path.join(HERE, "trials", "rasterize.py")] + list(only)
            try:
                JOB.start(argv, PROJECT, "rasterize trial")
            except Exception as exc:                      # noqa: BLE001
                return self._send(409, {"error": str(exc)})
            return self._send(200, {"ok": True})

        if path == "/select":
            mid = (self._body().get("model") or "").strip()
            if not any(m["id"] == mid for m in MODELS):
                return self._send(404, {"error": "no model %r" % mid})
            if JOB.running:
                return self._send(409, {"error": "something is running"})
            ACTIVE["id"] = mid
            return self._send(200, {"ok": True, "active": model()})

        if path == "/stop":
            JOB.stop()
            return self._send(200, {"ok": True})

        return self._send(404, {"error": "no such route"})


def main() -> int:
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = "http://127.0.0.1:%d/" % PORT
    print("\n  Automation Lab")
    print("  " + url)
    print("\n  models: %d in the build sequence, %d with a pipeline"
          % (len(MODELS), sum(1 for m in MODELS if m.get("dir"))))
    print("  stages: %d (%d runnable)"
          % (len(SPEC["stages"]),
             sum(1 for s in SPEC["stages"] if s.get("cmd"))))
    print("\n  Close this window to stop.\n")
    if not os.environ.get("LAB_NO_OPEN"):
        subprocess.Popen(["rundll32.exe", "url.dll,FileProtocolHandler", url])
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
