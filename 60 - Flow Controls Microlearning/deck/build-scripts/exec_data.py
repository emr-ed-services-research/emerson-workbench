# -*- coding: utf-8 -*-
"""Executive summary boxes.

Each box: Tom's own content themes (reused verbatim from his slides 12 and 13
wherever the course survives), then the models that series is built on.
Themes were rewritten only for courses he did not have — 14102, 1450, 13103 —
and for 1428, whose themes described FlowScanner rather than Nuclear Advanced.
"""

EXEC1 = {
    "title": "Executive Summary: Core Maintenance & Engineering",
    "sub": "Proposed microlearning series by class, with the models each series is built on.",
    "classes": [
        ("1400", "Trim & Body Maintenance", [
            "Packing, disassembly and trim / seat / plug inspection",
            "Gasket, torque, stem and linkage reassembly",
            "Actuator alignment, travel verification and troubleshooting",
        ], [
            "Models   easy-e · 657 · 667 · 585C/685 · 9500 · 8580 · V150 ·",
            "         V500 · 1052 · 2052 · 1061 · 3582 · DVC6200",
            "13 models  ·  4 micros built",
        ]),
        ("14102", "Sliding Stem Valve Maintenance", [
            "Direct-acting sliding-stem assembly maintenance",
            "Reverse-acting and piston assemblies",
            "Digital valve controller commissioning",
        ], [
            "Models   easy-e · 657 · 667 · 585C/685 · DVC6200",
            "5 models  ·  none new, all built for 1400",
        ]),
        ("13101", "Valve Engineering Basic (FF2)", [
            "Pressure, flow, ΔP basics; valve style and trim characteristics",
            "Rangeability, unbalanced forces, fail action and materials",
            "Cavitation / choked flow and complete application data sets",
        ], [
            "Models   easy-e · 657 · 585C/685 · 9500 · V150 · 2052",
            "6 models  ·  none new, all built for 1400",
        ]),
        ("13102", "Basic Valve Engineering (FSM)", [
            "Liquid, gas and steam sizing review; Cv and valve authority",
            "Thrust / torque margin, noise and cavitation index",
            "Packing, bonnet and materials; spec gaps and escalation",
        ], [
            "Models   easy-e · 657 · 585C/685 · 9500 · V150 · 2052",
            "6 models  ·  none new, shares its set with 13101",
        ]),
        ("1350", "Control Valve Engineering III", [
            "Characteristic selection, installed gain and oversizing",
            "Rangeability margin, cavitation / noise and actuator dynamics",
            "Severe-service solutions and structured design review",
        ], [
            "Models   easy-e · 657 · 585C/685 · V150 · 2052",
            "5 models  ·  none new, all built for 1400",
        ]),
    ],
}

EXEC2 = {
    "title": "Executive Summary: Digital, Instrumentation, Diagnostics & Specialty",
    "sub": "Proposed microlearning series by class, with the models each series is built on.",
    "classes": [
        ("17101", "Control Valve Instrumentation", [
            "Signal path, supply air and I/P checks",
            "Bench set, zero / span, linkage and 4–20 mA loop",
            "Positioner replacement and as-left documentation",
        ], [
            "Models   I/P transducer · 3582/3600 · 3610J/3620J ·",
            "         DVC6200 · easy-e",
            "5 models  ·  2 new: transducer, 3610J/3620J",
        ]),
        ("1450", "Valve & Instrument Troubleshooting", [
            "Symptom-to-cause on signal, supply and mechanical faults",
            "Grounding / polarity, air instability, lost motion, deadband",
            "Solenoids, boosters, fail-action test and escalation",
        ], [
            "Models   the full 1400 and 17101 sets, plus trip valve",
            "         and volume booster",
            "15 models  ·  1 new: trip valve / booster (377, VBL)",
        ]),
        ("1751", "FIELDVUE + Mobile", [
            "Connect, identify device and firmware; status and alerts",
            "Travel calibration, tuning and signal response",
            "Backup / restore, comm faults and health checks",
        ], [
            "Models   DVC6200 · sliding-stem and rotary assemblies",
            "3 models  ·  none new",
        ]),
        ("1752", "ValveLink Solo", [
            "Connection, setup wizard and calibration",
            "Signature capture; save, upload and compare datasets",
            "Alerts, travel / pressure / friction traces and export",
        ], [
            "Models   DVC6200 · sliding-stem and rotary assemblies",
            "3 models  ·  none new, same set as 1751",
        ]),
        ("1759", "Advanced Diagnostics", [
            "Data quality and baseline signatures",
            "Friction / stiction, air leakage, seat load, sensor issues",
            "Dataset comparison, process vs. valve faults, priority",
        ], [
            "Models   DVC6200 · host valve assembly",
            "2 models  ·  none new",
        ]),
        ("1427", "Nuclear Data Acquisition — Basic", [
            "Scope, procedure, component ID and prerequisites",
            "Instrument cal status, as-found data and conditions",
            "Traceability, completeness, controlled records",
        ], [
            "Models   657 · 667 · easy-e · rotary assembly ·",
            "         trip valve · DVC6200",
            "6 models  ·  none new",
        ]),
        ("1428", "Nuclear Data Acquisition — Advanced", [
            "Dual transducer and solenoid-equipped assembly testing",
            "Trace review, baseline comparison and anomaly recognition",
            "Diagnostic findings, controlled records and escalation",
        ], [
            "Models   host valve assemblies · DVC6200 · 657 / 667",
            "3 models  ·  none new, all from 1427",
        ]),
        ("13103", "Process Control Loop Introduction", [
            "Final control elements and process sensing instruments",
            "DeltaV architecture and process loop diagrams",
            "Loop configuration and end-to-end validation",
        ], [
            "Models   DVC7K · final control element",
            "2 models  ·  1 new: the DVC7K",
        ]),
        ("1730", "Pneumatic Level Controller", [
            "Mounting orientation, direct / reverse acting, proportional band",
            "Zero / operating point, displacer / torque tube, output",
            "Level-response test, hunting / sluggish response",
        ], [
            "Models   249 displacer sensor · 2500 / 2500T / 2502",
            "2 models  ·  2 new, the only family outside the valve set",
        ]),
    ],
}
