# -*- coding: utf-8 -*-
"""Table data for the proposal deck."""

VALIDATION_TBL = [
    ["Listed", "Finding"],
    ["1300", "Archived — replaced by 13101 (FF2) and 13102 (FSM)"],
    ["1700", "Archived"],
    ["1731", "Archived — 1730 Pneumatic Level Controller is the live course"],
    ["1428", "Nuclear Data Acquisition Advanced, not FlowScanner"],
    ["14104", "Not on the share — 14102 Sliding Stem Valve Maintenance is live"],
    ["17101", "Control Valve Instrumentation, a different course. Trim & Body "
              "Maintenance appears elsewhere in this deck as 1400"],
    ["13101 / 13102", "Named here as Control Valve Engineering I and II. Live titles are "
                      "Valve Engineering Basic (FF2) and Basic Valve Engineering (FSM)"],
    ["1350", "Live title is Control Valve Engineering III"],
    ["Not listed", "13103 Process Control Loop Introduction · 1450 Valve & Instrument "
                   "Troubleshooting · 14102 Sliding Stem Valve Maintenance"],
]
VALIDATION_FOOT = ("Three of the fourteen classes are retired and one is a duplicate of its own "
                   "replacements. This accounts for two of the five families with no completion "
                   "records on the volume slide. To decide: 1400 or 14101.")

GRID_TBL = [
    ["Model", "Courses served", "No."],
    ["DVC6200", "1400 · 14102 · 17101 · 1450 · 1751 · 1752 · 1759 · 1427 · 1428", "9"],
    ["657 spring & diaphragm, direct", "1400 · 14102 · 1450 · 1427 · 13101 · 13102 · 1350", "7"],
    ["easy-e sliding-stem body", "1400 · 14102 · 1450 · 13101 · 13102 · 1350", "6"],
    ["667 spring & diaphragm, reverse", "1400 · 14102 · 1450 · 1427", "4"],
    ["585C / 685 piston", "1400 · 14102 · 1450 · 1427", "4"],
    ["3582 / 3600 positioner", "1400 · 17101 · 1450", "3"],
    ["I/P transducer", "1400 · 17101 · 1450", "3"],
    ["3610J / 3620J positioner", "17101 · 1450", "2"],
    ["Rotary actuators 1052 / 2052 / 1061", "1400 · 1450", "2"],
    ["Rotary bodies 9500 / 8580 / V150 / V500", "1400 · 1450", "2"],
    ["Trip valve and volume booster", "1450 · 1427", "2"],
    ["DVC7K", "13103", "1"],
    ["249 / 2500 level", "1730", "1"],
]
GRID_FOOT = ("Five models — DVC6200, 657, easy-e, 667, 585C — carry 12 of the 14 courses. "
             "Four courses are built almost entirely on the DVC6200.")

BACKUP_TBL = [
    ["Competency", "In micro", "What it covers"],
    ["explain-actuator-action", "01", "Direct versus reverse acting; why the stem fails up or down"],
    ["identify-sd-construction", "01", "Parts top to bottom; what the spring adjuster sets"],
    ["read-nameplate", "02", "Bench-set range, rated travel, maximum stem diameter"],
    ["bench-set", "03", "Friction-free initial spring compression; lower and upper pressures"],
    ["set-travel", "04", "Stroke equals nameplate rated travel"],
    ["mount-on-valve", "04", "Actuator onto the bonnet"],
    ["install-stem-connector", "04", "One stem diameter of thread engagement"],
    ["explain-excluded-forces", "04", "Unbalance, seat load, packing friction, dynamic"],
    ["determine-fail-mode", "—", "Not covered — available from the same model"],
    ["select-action-for-failsafe", "—", "Not covered — available from the same model"],
    ["relieve-spring-before-casing", "—", "Not covered — available from the same model"],
    ["torque-diaphragm-casing", "—", "Not covered — available from the same model"],
]
BACKUP_FOOT = ("8 of 12 competencies in 4 micros = 2 competencies per micro. The four uncovered "
               "are available from a model already built.")

BRIDGE_TBL = [
    ["1400 contains", ""],
    ["418 slides", "the delivered deck"],
    ["13 chapters", "its own sections"],
    ["13 devices", "six actuators, five bodies, two instruments"],
    ["~75 micros", "what those chapters and its competency map contain"],
    ["10 listed", "one body type, no actuators"],
]
