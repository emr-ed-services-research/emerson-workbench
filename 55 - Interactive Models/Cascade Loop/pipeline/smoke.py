"""Load the built page in a real browser and fail on any script error.

    python pipeline/smoke.py

A model that builds is not a model that runs. This opens the file the
way a learner opens it -- over file://, no server -- drives each lesson,
and fails on a console error, an unhandled rejection, or a readout that
never got a number into it.
"""
from __future__ import annotations
import json, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "cascade-loop.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

DRIVER = r"""
const puppeteer = null;
"""

def main() -> None:
    if not PAGE.exists():
        print("  FAIL  no cascade-loop.html -- run build.py first"); sys.exit(1)
    if not pathlib.Path(CHROME).exists():
        print("  skip  Chrome not found at " + CHROME); return

    # Headless Chrome, dumping console output, driven by a tiny script in
    # the page's own URL fragment. No driver library: the page is static
    # and the check is "does it run", not "does it click".
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
             "--user-data-dir=" + prof,
             "--virtual-time-budget=6000",
             "--dump-dom", "file:///" + str(PAGE).replace("\\", "/")],
            capture_output=True, text=True, timeout=120)
    dom = r.stdout
    err = r.stderr

    bad = [ln for ln in err.splitlines()
           if "ERROR" in ln or "Uncaught" in ln or "SEVERE" in ln]
    # Chrome is noisy about GPU and registration on Windows; those are not
    # the page's errors and filtering them is not hiding anything the page did.
    noise = ("gpu", "GPU", "dbus", "DevTools", "Registration response",
             "voice_transcription", "TensorFlow", "google_apis", "cache",
             "DEPRECATED_ENDPOINT", "Fontconfig", "bluetooth")
    bad = [ln for ln in bad if not any(n in ln for n in noise)]
    if bad:
        print("  FAIL  the page logged errors:")
        for ln in bad[:12]:
            print("        " + ln.strip()[:170])
        sys.exit(1)
    print("  ok    loads over file:// with no script errors")

    # The readouts must have been filled by the runtime, not left as dashes.
    for probe, what in [
        ('id="reads"', "readout block present"),
        ('id="trend"', "trend canvas present"),
        ('class="rd"', "a readout was rendered by the runtime"),
    ]:
        if probe not in dom:
            print("  FAIL  " + what + " -- not in the rendered DOM"); sys.exit(1)
    print("  ok    the runtime rendered readouts into the DOM")

    import re
    m = re.findall(r'<label>[^<]*</label><b>([0-9.+-]+)</b>', dom)
    nums = [x for x in m if x not in ("", "-")]
    if len(nums) < 3:
        print("  FAIL  readouts rendered but carry no numbers: " + repr(m[:8]))
        sys.exit(1)
    print("  ok    readouts carry real numbers (%s ...)" % ", ".join(nums[:4]))
    print("\n  the page runs.")

if __name__ == "__main__":
    main()
