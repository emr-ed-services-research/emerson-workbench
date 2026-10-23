# -*- coding: utf-8 -*-
"""Convert Synthesia's SRT captions to WebVTT for a <track> element.

    python lib/srt-to-vtt.py <in.srt> <out.vtt>

WHY. Every presenter video in this project was rendered by Synthesia, and
Synthesia hands back an SRT alongside the file. Nothing was using it: the
model shipped five videos and zero captions, which for Emerson training is
both an accessibility failure and a practical one -- a lot of people watch
training muted at a desk.

<track> wants WebVTT, not SRT. The two are nearly the same format and the
differences are small enough that hand-editing feels tempting and is
exactly how a caption file ends up silently not loading:

  - WebVTT starts with a WEBVTT header line. Without it browsers reject
    the file and the track just never appears, with no error.
  - Timestamps use a dot before the milliseconds, not a comma.
  - The numeric cue counter is optional, so it is dropped.

The text itself is passed through untouched. These captions are the
spoken script, and the spoken script is the thing this project checks
everything else against -- rewriting it here would create a third copy
to drift.
"""
import io
import re
import sys

NL = chr(10)
STAMP = re.compile(r"(\d{2}:\d{2}:\d{2}),(\d{3})")


def convert(src, dst):
    raw = io.open(src, encoding="utf-8-sig").read()
    cues, n = [], 0
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        if re.match(r"^\d+$", lines[0]):          # drop the cue counter
            lines = lines[1:]
        if "-->" not in lines[0]:
            continue
        lines[0] = STAMP.sub(r"\1.\2", lines[0])  # comma -> dot
        cues.append(NL.join(lines))
        n += 1
    if not n:
        raise SystemExit("%s: no cues parsed -- is it really an SRT?" % src)
    out = "WEBVTT" + NL + NL + (NL + NL).join(cues) + NL
    io.open(dst, "w", encoding="utf-8", newline=NL).write(out)
    print("%s -> %s   %d cues" % (src, dst, n))
    return n


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    convert(argv[1], argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
