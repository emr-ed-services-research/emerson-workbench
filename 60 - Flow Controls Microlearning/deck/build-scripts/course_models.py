# -*- coding: utf-8 -*-
"""Every teaching module in 1400, attributed to the model it is performed on."""
import io, json, os

P = os.path.join(os.environ["USERPROFILE"], "Documents-Local", "Projects", "EmersonWorkbench",
                 "10 - Courses", "14101 Valve Trim and Body Maintenance",
                 "Presentation", "course", "course.json")

# module title -> model. Chapter fallback where every module shares one model.
BY_MODULE = {
    "Fisher 667 — Identify & Bench Set": "667 spring & diaphragm, reverse",
    "Fisher 667 — Mount & Service": "667 spring & diaphragm, reverse",
    "Butterfly valve types & operation": "9500 traditional butterfly",
    "Fisher 9500 maintenance": "9500 traditional butterfly",
    "High-performance butterfly valves": "8580 high-performance butterfly",
    "8580 / Control-Disk maintenance": "8580 high-performance butterfly",
    "Fisher 2052 spring & diaphragm actuator": "2052 rotary spring & diaphragm",
    "Fisher 1052 spring & diaphragm actuator": "1052 rotary spring & diaphragm",
    "Fisher 1061 piston actuator": "1061 rotary piston",
    "Mounting orientation & fail state": "Rotary actuators (all three)",
}
BY_CHAPTER = {
    "Control Valve Specifications for Maintenance": "easy-e sliding-stem body",
    "Fisher Easy-E Valve Maintenance": "easy-e sliding-stem body",
    "Sliding-Stem Spring & Diaphragm Actuator Maintenance": "657 spring & diaphragm, direct",
    "Sliding-Stem Piston Actuator Maintenance": "585C / 685 piston",
    "Vee-Ball Valve Maintenance": "V150 Vee-Ball",
    "Eccentric Plug Valve Maintenance": "V500 / CV500 eccentric plug",
    "Rotary Valve Packing Maintenance": "Rotary valve packing",
    "Basics of Positioner Operation": "3582 / 3600 positioner",
    "FIELDVUE Digital Valve Controller": "DVC6200",
    "Connecting to a Device with ValveLink Mobile": "DVC6200",
    "DVC6200 Configuration & Calibration": "DVC6200",
}

# model -> (order, note). Order follows the course, sliding stem first.
MODEL_ORDER = [
    ("easy-e sliding-stem body", ""),
    ("657 spring & diaphragm, direct", ""),
    ("667 spring & diaphragm, reverse", ""),
    ("585C / 685 piston", ""),
    ("9500 traditional butterfly", ""),
    ("8580 high-performance butterfly", ""),
    ("V150 Vee-Ball", ""),
    ("V500 / CV500 eccentric plug", ""),
    ("Rotary valve packing", "no model of its own — performed on the rotary bodies"),
    ("2052 rotary spring & diaphragm", ""),
    ("1052 rotary spring & diaphragm", ""),
    ("1061 rotary piston", ""),
    ("Rotary actuators (all three)", ""),
    ("3582 / 3600 positioner", ""),
    ("DVC6200", ""),
]

# which competency-map module each course module corresponds to, where one exists
MAPKEY = {
    "Reading a Valve's Specifications": "ch1-m1",
    "Valve Bodies, Plugs & Seating": "ch2-m1",
    "Plug Guiding, Cages & Flow Characteristics": "ch2-m2",
    "easy-e Trim Seals & Packing": "ch2-m3",
    "Body Disassembly & Seal Replacement": "ch2-m4",
    "Valve Lapping": "ch2-m5",
    "Packing Replacement & Adjustment": "ch2-m6",
    "Reassembly & Gaskets": "ch2-m7",
    "Actuator Action, Fail Mode & Bench Set": "ch3-m1",
    "Fisher 657 — Identify & Bench Set": "ch3-m2",
    "Fisher 657 — Mount & Service": "ch3-m3",
    "Deadband": "ch3-m6",
    "Piston actuator operation & fail action": "ch4",
    "Fisher 585C / 685 double-acting actuators": "ch4",
    "585C maintenance & travel setting": "ch4",
}


def modules():
    """-> list of dicts: part, chapter, module, model, mapkey"""
    d = json.load(io.open(P, encoding="utf-8"))
    out = []
    for day in d["days"]:
        part = day.get("title") or day.get("name")
        for ch in day.get("chapters", []):
            cht = ch.get("title") or ch.get("name")
            if ch.get("workshop") or cht.lower().startswith("workshop"):
                continue
            for m in ch.get("modules", []):
                mt = m.get("title") or m.get("name")
                model = BY_MODULE.get(mt) or BY_CHAPTER.get(cht)
                out.append({"part": part, "chapter": cht, "module": mt,
                            "model": model or "(unassigned)",
                            "mapkey": MAPKEY.get(mt, "")})
    return out


if __name__ == "__main__":
    ms = modules()
    print("teaching modules:", len(ms))
    seen = {}
    for m in ms:
        seen.setdefault(m["model"], []).append(m["module"])
    for name, _ in MODEL_ORDER:
        print("  %-34s %d" % (name, len(seen.get(name, []))))
    extra = set(seen) - {n for n, _ in MODEL_ORDER}
    if extra:
        print("  UNASSIGNED:", extra)
    print("mapped modules:", sum(1 for m in ms if m["mapkey"]))
