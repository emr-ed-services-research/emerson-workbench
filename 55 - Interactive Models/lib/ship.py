"""Write the copy of a model that LEAVES the building.

    python lib/ship.py "<Model> Working Model/<model>.html" [--check]

WHY THIS EXISTS. The model file carries its reasons in its comments, and
those comments quote the person who gave them by name. That is right for
the source and wrong for a copy handed to someone outside the work: a
reviewer who opens View Source should see the model, not 246 references
to what a colleague said about a button in October.

So the rename happens on the way OUT, not in the repository. The source
keeps every quote and `lib/sheet/sync.py` stays green, because the
library regions embedded in the model are untouched on disk.

It is a script rather than an edit for one reason: an edit is undone by
the next build, silently, and nobody finds out until the file is already
sent. Run this, publish what it writes, and the rename cannot be lost.

--check reports what WOULD be replaced and writes nothing.
"""
import io, os, re, sys

# Left side is what appears in the source; right side is what ships.
RENAMES = [("Franz", "Peter")]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    if not args:
        print(__doc__); return 2
    src = args[0]
    text = io.open(src, encoding="utf-8").read()

    counts = {a: len(re.findall(re.escape(a), text)) for a, _ in RENAMES}
    for a, b in RENAMES:
        print("  %-10s -> %-10s %d occurrence(s)" % (a, b, counts[a]))
    if check:
        return 0

    # BESIDE the source, not in a subfolder. The page loads its footage by
    # relative path, so a copy one directory down cannot be opened, checked
    # or screenshotted -- and an unverifiable copy is the one you should
    # least be publishing. The leading underscore matches the folder's
    # existing convention for files that are not source (_frozen-*).
    dest = os.path.join(os.path.dirname(src) or ".",
                        "_ship-" + os.path.basename(src))

    shipped = text
    for a, b in RENAMES:
        shipped = shipped.replace(a, b)

    # The transform is a rename and nothing else. A length change that is
    # not exactly what the renames account for means something else moved,
    # and this file is about to be published -- so it fails instead.
    expected = len(text) + sum(counts[a] * (len(b) - len(a)) for a, b in RENAMES)
    if len(shipped) != expected:
        print("REFUSED: length %d, expected %d -- the transform did more than rename"
              % (len(shipped), expected))
        return 1
    for a, _ in RENAMES:
        if re.search(re.escape(a), shipped):
            print("REFUSED: %r still present after the rename" % a)
            return 1

    io.open(dest, "w", encoding="utf-8", newline="\n").write(shipped)
    print("  wrote %s (%.1f MB)" % (dest, len(shipped) / 1048576.0))
    print("  publish THIS file, not the source")
    return 0

if __name__ == "__main__":
    sys.exit(main())
