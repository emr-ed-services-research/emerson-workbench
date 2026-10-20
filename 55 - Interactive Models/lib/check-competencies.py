# -*- coding: utf-8 -*-
"""The ledger check.

    python lib/check-competencies.py [model.html ...]

A model that declares an assessment names the competency it provides
evidence for:

    const BENCH_TASK = new Assessment({
      competency: "mnt.actuator.set-spring-adjuster", ...

Nothing verified that id until now. A typo, a renamed competency, or a
task pointed at a lesson the ledger does not tie it to would all pass
silently -- and the claim "this lesson assesses that competency" would be
an assertion rather than a fact.

This is the gate named in `Building a Model.md` stage 7. It FAILS (exit 1)
rather than reporting, for the same reason castfinish.audit raises: a
build that breaks a provenance claim must not be able to succeed quietly.

WHAT IT CHECKS

  1. every declared competency id exists in the curriculum, which is the
     source of truth -- `10 - Courses/14101 .../Curriculum - 14101.md`
  2. the id is tied to a lesson in the Model Ledger's own MICRO map
     (`60 - Flow Controls Microlearning/deck/build-scripts/gen_artifact.py`)
  3. that lesson actually exists in the model's SECTIONS

(3) is the one that catches the quiet drift: a task can be correct about
its competency and still sit in the wrong lesson.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(os.path.dirname(HERE))
CURRICULUM = os.path.join(
    VAULT, "10 - Courses", "14101 Valve Trim and Body Maintenance",
    "Curriculum — 14101.md")
GENERATOR = os.path.join(
    VAULT, "60 - Flow Controls Microlearning", "deck", "build-scripts",
    "gen_artifact.py")


class CheckFailed(Exception):
    pass


def curriculum_ids(path=CURRICULUM):
    """Every competency id the curriculum declares, with its Bloom level."""
    s = io.open(path, encoding="utf-8").read()
    out = {}
    for cid, bloom in re.findall(
            r"\{\s*id:\s*([a-z0-9_.\-]+),\s*bloom:\s*(\w+)", s):
        out[cid] = bloom
    if not out:
        raise CheckFailed("no competencies parsed from %s -- the format "
                          "changed, and this check is now blind" % path)
    return out


def micro_map(path=GENERATOR):
    """bare competency id -> the microlearning that covers it."""
    s = io.open(path, encoding="utf-8").read()
    m = re.search(r"MICRO\s*=\s*\{(.*?)\}", s, re.S)
    if not m:
        raise CheckFailed("no MICRO map found in %s" % path)
    return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]+)"', m.group(1)))


def declared(path):
    """Assessments a model declares: [(competency, id, statement)]."""
    s = io.open(path, encoding="utf-8").read()
    out = []
    for block in re.findall(r"new Assessment\(\{(.*?)\n\}\)", s, re.S):
        cid = re.search(r'competency:\s*"([^"]+)"', block)
        tid = re.search(r'id:\s*"([^"]+)"', block)
        out.append((cid.group(1) if cid else None,
                    tid.group(1) if tid else "(unnamed)", block))
    return out


def sections(path):
    """Lesson names the model actually carries, in order."""
    s = io.open(path, encoding="utf-8").read()
    return re.findall(r"\{\s*name:\s*'([^']+)'", s)


def check(path):
    """Returns a list of problems. Empty means the claims hold."""
    ids, micro, problems = curriculum_ids(), micro_map(), []
    secs = sections(path)
    tasks = declared(path)
    if not tasks:
        return problems, tasks          # a model with no assessment is fine

    for cid, tid, _block in tasks:
        if cid is None:
            problems.append("%s declares no competency -- an assessment "
                            "with no ledger id is evidence of nothing" % tid)
            continue
        if cid not in ids:
            near = [k for k in ids if k.split(".")[-1] == cid.split(".")[-1]]
            problems.append(
                "%s claims '%s', which the curriculum does not declare.%s"
                % (tid, cid,
                   ("  Did you mean %s?" % near[0]) if near else
                   "  Add it to the curriculum and regenerate, never the "
                   "other way round."))
            continue
        bare = cid.split(".")[-1]
        if bare not in micro:
            problems.append(
                "%s claims '%s' (bloom %s), but the Model Ledger ties it to "
                "no microlearning. Map it in gen_artifact.py's MICRO and "
                "regenerate." % (tid, cid, ids[cid]))
            continue
        lesson = micro[bare]
        # "02 Spring adjuster setting" -> match on the words, since the
        # ledger's label and the model's SECTIONS name are written by
        # different hands and only have to mean the same lesson
        key = re.sub(r"^\d+\s*", "", lesson).lower().split()
        if not any(all(w in s.lower() for w in key[:2]) for s in secs):
            problems.append(
                "%s claims '%s', which the ledger covers with '%s' -- but "
                "this model has no such lesson. Its lessons are: %s"
                % (tid, cid, lesson, ", ".join(secs) or "(none)"))
    return problems, tasks


def main(argv):
    targets = argv[1:]
    if not targets:
        # every built model in the folder
        root = os.path.dirname(HERE)
        targets = [os.path.join(d, f)
                   for d, _, fs in os.walk(root) for f in fs
                   if f.endswith("-working-model.html")]
    failed = False
    for path in targets:
        problems, tasks = check(path)
        name = os.path.basename(path)
        if not tasks:
            print("  %-34s no assessments declared" % name)
            continue
        for cid, tid, _b in tasks:
            print("  %-34s %s -> %s" % (name, tid, cid))
        for p in problems:
            print("    FAIL  %s" % p)
            failed = True
    if failed:
        print("\nledger check FAILED -- a competency claim does not hold.")
        return 1
    print("\nledger check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
