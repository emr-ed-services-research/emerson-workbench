# -*- coding: utf-8 -*-
"""Re-time a lesson's choreography to a Synthesia export.

    python lib/retime-to-video.py <model.html> <ROWS_CONST> <captions.srt> [--write]

WHY. A lesson's choreography is narration-clocked: each row of its *_ROWS
array carries t0/t1, and the model reveals parts and animates against
those times. Those timings were measured from Franz's own recording. A
Synthesia render of the same words is the same script at a different pace
-- so the words still match and every timing is wrong.

Rather than ask anyone to build a video to a stopwatch, this conforms the
MODEL to the VIDEO. Build it at whatever pace sounds right; this moves the
choreography to meet it.

HOW. Not row-to-caption matching -- the two split at different places. A
lesson's rows break where a PART IS REVEALED, often mid-sentence ("...it
compresses the internal " / "spring against the "), while captions break
on line length. So instead:

  1. concatenate the rows into the full script, remembering each row's
     character span
  2. read the SRT into (start, end, text) and lay its text end to end,
     giving every character a time by interpolating inside its caption
  3. map each row's character span through that, giving new t0/t1

Character interpolation assumes an even speaking rate inside a caption --
wrong in the small, close enough across a 2-5 second line. If drift ever
shows, a word-level forced aligner is the upgrade, not a fudge factor.

Prints before/after; only writes with --write. The original recording's
timings are preserved in place as a0/a1, because TIMING reads t0/t1 and
overwriting them would silently break the audio version of the lesson.
"""
import io
import os
import re
import sys

TIMEPAT = r"t0:[0-9.]+,\s*t1:[0-9.]+"


def srt_segments(path):
    """[(start_s, end_s, text)] from an SRT."""
    raw = io.open(path, encoding="utf-8-sig").read()
    out = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)",
                      block)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
        body = lines[2:] if re.match(r"^\d+$", lines[0]) else lines[1:]
        out.append((start, end, re.sub(r"\s+", " ", " ".join(body)).strip()))
    if not out:
        raise SystemExit("no captions parsed from %s" % path)
    return out


def rows_of(html, const):
    """[[line_index, text, t0, t1]] for a *_ROWS array, in file order."""
    lines = html.split(chr(10))
    i = next((k for k, l in enumerate(lines)
              if l.startswith("const %s = [" % const)), None)
    if i is None:
        raise SystemExit("no array named %s in that file" % const)
    out = []
    for k in range(i + 1, len(lines)):
        if lines[k].strip().startswith("];"):
            break
        m = re.search(r'\{text:"(.*?)"\s*,\s*t0:([0-9.]+),\s*t1:([0-9.]+)', lines[k])
        if m:
            out.append([k, m.group(1), float(m.group(2)), float(m.group(3))])
    if not out:
        raise SystemExit("%s has no timed rows" % const)
    return out


def char_clock(segs):
    """(total_chars, fn(charpos) -> seconds)."""
    spans, pos = [], 0
    for s, e, t in segs:
        n = len(t) + 1                     # +1 for the space joining captions
        spans.append((pos, pos + n, s, e))
        pos += n

    def at(c):
        c = max(0, min(pos - 1, c))
        for c0, c1, t0, t1 in spans:
            if c0 <= c < c1:
                return t0 + (c - c0) / float(max(1, c1 - c0)) * (t1 - t0)
        return spans[-1][3]
    return pos, at


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    model, const, srt = argv[1], argv[2], argv[3]
    write = "--write" in argv

    html = io.open(model, encoding="utf-8").read()
    rows = rows_of(html, const)
    segs = srt_segments(srt)

    spans, pos = [], 0
    for r in rows:
        t = re.sub(r"\s+", " ", r[1])
        spans.append((pos, pos + len(t)))
        pos += len(t)
    script_chars = pos
    cap_chars, at = char_clock(segs)

    print("rows %d spanning %.2f-%.2fs   captions %d spanning %.2f-%.2fs"
          % (len(rows), rows[0][2], rows[-1][3], len(segs), segs[0][0], segs[-1][1]))
    print("script %d chars vs captions %d chars (%.1f%% apart)"
          % (script_chars, cap_chars,
             100.0 * abs(script_chars - cap_chars) / max(1, script_chars)))
    if abs(script_chars - cap_chars) > 0.08 * max(1, script_chars):
        print("WARNING: the texts differ by more than 8%. This maps POSITION to\n"
              "time, so a script the video does not actually say will misalign\n"
              "everything after the divergence. Check they are the same words.")
    print("")

    scale = cap_chars / float(max(1, script_chars))
    new = []
    for (c0, c1) in spans:
        n0, n1 = at(c0 * scale), at(c1 * scale)
        if new and n0 < new[-1][1]:
            n0 = new[-1][1]                # never run backwards
        new.append((round(n0, 2), round(max(n1, n0 + 0.05), 2)))

    for r, (n0, n1) in zip(rows, new):
        print("  %5.2f-%5.2f -> %5.2f-%5.2f  %s" % (r[2], r[3], n0, n1, r[1][:58]))

    if not write:
        print("\n(dry run -- pass --write to apply)")
        return 0

    lines = html.split(chr(10))
    for r, (n0, n1) in zip(rows, new):
        k = r[0]
        keep = "" if "a0:" in lines[k] else ", a0:%.2f, a1:%.2f" % (r[2], r[3])
        lines[k] = re.sub(TIMEPAT, "t0:%.2f, t1:%.2f%s" % (n0, n1, keep),
                          lines[k], count=1)
    io.open(model, "w", encoding="utf-8", newline=chr(10)).write(chr(10).join(lines))
    print("\nwritten: %d rows retimed in %s" % (len(rows), os.path.basename(model)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
