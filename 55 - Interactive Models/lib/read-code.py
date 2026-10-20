# -*- coding: utf-8 -*-
"""Read a completion code back.

    python lib/read-code.py SA-K7QM9

A model issues a code when a learner passes a task (see `code()` in
lib/sheet/assess.js). The code is opaque so a learner cannot read their
attempt count off it; this recovers it by trying each count against the
same hash.

It tells you WHAT was done, never WHO did it. Identity comes from
Synthesia, which knows who is watching. Training evidence, not
certification -- a code can be passed between people.
"""
import sys

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

# every task a model can issue a code for: prefix -> (id, target, band)
TASKS = {
    "SA": ("657-set-spring-adjuster", 3, 0.25),
}


def fnv1a(s):
    h = 0x811c9dc5
    for ch in s:
        h ^= ord(ch)
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def encode(task_id, attempts, target, band):
    h = fnv1a("|".join([task_id, str(attempts), str(target), str(band)]))
    out = ""
    for _ in range(5):
        out += ALPHABET[h & 31]
        h >>= 5
    return out


def read(code, max_attempts=50):
    code = code.strip().upper()
    if "-" not in code:
        return None
    prefix, body = code.split("-", 1)
    if prefix not in TASKS:
        return None
    task_id, target, band = TASKS[prefix]
    for n in range(1, max_attempts + 1):
        if encode(task_id, n, target, band) == body:
            return {"task": task_id, "attempts": n,
                    "target": target, "band": band}
    return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    r = read(sys.argv[1])
    if not r:
        print("not a valid completion code: %s" % sys.argv[1])
        sys.exit(1)
    print("task      %s" % r["task"])
    print("passed    yes, within +/-%s of %s" % (r["band"], r["target"]))
    print("attempts  %d%s" % (r["attempts"],
                              "  (first try)" if r["attempts"] == 1 else ""))
