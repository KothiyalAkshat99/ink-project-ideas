#!/usr/bin/env python3
"""ladder assets: Sushant's course (exercises, reference solutions, scenarios), trainee batches, docs, notes and truth.

stdlib only, deterministic. Run from the assets/ladder folder: python3 -I gen/build_all.py
Truth comes from gen/st.py (a reference interpreter of the bench conventions in samples/docs/bench_conventions.txt).
"""
import csv
import hashlib
import io
import json
import os
import random
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")


def w(rel, text, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ----------------------------------------------------------------------------------------------- docs
CONVENTIONS = """Bench conventions (S. Kulkarni, training centre, Bhosari; for the ladder bench). Version of 3 Nov 2025.

These are the rules our trainer kits follow and that the bench must copy exactly, because trainees compare the
bench with the kit on the table.

Scan
- The kit scans every 10 ms. Scan k starts at t = 10*k ms; scan 0 at t = 0. "Scan 412" is t = 4.12 s.
- At the start of a scan the timeline's SET lines for that exact time are applied to the inputs, then the input
  image is frozen for the whole scan. Outputs written during the scan are visible to later statements in the same
  scan (reading %QX gives the current value) and go to the terminals at the end of the scan.
- Timeline times are multiples of 10 ms.

Data types
- BOOL, INT (16-bit, wraps), DINT (32-bit, wraps), TIME (milliseconds; literals like T#4S, T#100MS, T#1M30S).
- TIME and INT do not mix: PT := 4000 is a compile error, PT := T#4S is right.
- ARRAY[lo..hi] OF INT/DINT/BOOL.
- Integer division truncates toward zero.

Timers and counters (instance state persists between scans)
- TON: when called with IN = TRUE the first time, it remembers the scan's start time t0; ET = min(t - t0, PT);
  Q = (ET >= PT). Called with IN = FALSE: ET = 0, Q = FALSE. So a TON with PT = T#4S whose IN goes TRUE at
  scan 2 gives Q = TRUE at scan 402.
- TOF: IN = TRUE gives Q = TRUE, ET = 0. On the first call with IN = FALSE after TRUE, t0 = t; then
  ET = min(t - t0, PT), Q = (ET < PT).
- CTU: R = TRUE sets CV = 0; otherwise a rising CU (FALSE at the previous call, TRUE now) adds 1 (up to 32767).
  Q = (CV >= PV).
- R_TRIG / F_TRIG: Q is TRUE for one call when CLK rises / falls.
- Time is the scan's start time; a timer that is not called does not move.

Addresses
- IEC direct addresses: %IX<byte>.<bit> (inputs), %QX<byte>.<bit> (outputs), %IW<n>/%QW<n> (INT words),
  %ID<n>/%QD<n> (DINT double words). Variables are mapped with AT.

Compile errors
- One line per error with file, line and column (columns counted in characters as my editor shows them, not bytes:
  half the trainees comment in Marathi) and a message. A file with a compile error is not run.
"""

KIT = """Trainer kit wiring (the 12 kits in lab 2, as of Nov 2025)

Inputs: push buttons and selector switches on %IX0.0-%IX0.7, %IX1.0-%IX1.7; level probes and sensors on
%IX2.x/%IX3.x through the terminal strip. Stop buttons and overload contacts are wired NC (TRUE when healthy).
Outputs: lamps and contactor coils on %QX0.0-%QX0.7 etc. %QX0.2 is dead on every kit since the August flood in the
lab, so exercises skip it (star-delta uses %QX0.3 for the delta contactor).
"""

TIMELINE_FMT = """Timeline file (what I type for the bench, one event per line)

    # comment
    <time in ms> SET <address> <value>

Values: 1/0 (or TRUE/FALSE) for bits, integers for words. Lines in time order. The bench runs the program from
scan 0 to the last event plus whatever --until says, and prints every change of an output as
    scan <k>  t=<seconds>  <address>  <old> -> <new>
"""

SCEN_V1 = """Scenario file, version 1 (for grading; no version line, that was always the format)

    # comment
    exercise <name>
    run <ms>                       how long to run
    <time ms> SET <address> <value>
    <time ms> EXPECT <address> <value> <marks>

An EXPECT is checked against the outputs at the end of the scan at that time. Marks of an exercise = the sum of
the marks of the EXPECTs that hold. If the program faults (watchdog), every EXPECT from the fault scan on scores 0.
"""

MARKING_2025 = """State Board of Skill Training (fictional), practical assessment, PLC programming module.
Marking rules for the training centres, 2025 edition (summary typed by Sushant)

- Each exercise is marked out of its scenario's total (ours are 25 each).
- A submission that does not compile scores 0 for that exercise; the marksheet shows CE and the line:col.
- A missing submission scores 0 and shows AB.
- Percentage = total marks * 100 / maximum, rounded half up to a whole number.
- Grade: A from 75 %, B from 60 %, C from 45 %, below that F (re-appear).
- Marksheet: one row per trainee in roll-number order: roll no, name, marks per exercise in exercise order,
  total, percentage, grade.
"""

# ----------------------------------------------------------------------------------------------- exercises
STAR_DELTA = """PROGRAM StarDelta
(* Star-delta starter, 7.5 kW borewell pump. KM1 main, KM2 delta, KM3 star. *)
VAR
    StopPb    AT %IX0.0 : BOOL;   (* NC: TRUE when not pressed *)
    StartPb   AT %IX0.1 : BOOL;
    OlHealthy AT %IX0.2 : BOOL;   (* overload relay NC contact *)
    KM1_Main  AT %QX0.0 : BOOL;
    KM3_Star  AT %QX0.1 : BOOL;
    KM2_Delta AT %QX0.3 : BOOL;
    TripLamp  AT %QX0.4 : BOOL;
    Run : BOOL;
    T_Star : TON;
    T_Gap : TON;
END_VAR
Run := (StartPb OR Run) AND StopPb AND OlHealthy;
T_Star(IN := Run, PT := T#4S);
T_Gap(IN := T_Star.Q, PT := T#100MS);
KM1_Main := Run;
KM3_Star := Run AND NOT T_Star.Q;
KM2_Delta := Run AND T_Gap.Q;
TripLamp := NOT OlHealthy;
END_PROGRAM
"""

TANK_FILL = """PROGRAM TankFill
(* Overhead tank, two probes. Pump fills from low to high; dry-run trip after 30 s without reaching low. *)
VAR
    LowWet   AT %IX2.0 : BOOL;
    HighWet  AT %IX2.1 : BOOL;
    ResetPb  AT %IX2.2 : BOOL;
    Pump     AT %QX2.0 : BOOL;
    ProbeAlm AT %QX2.1 : BOOL;
    DryRun   AT %QX2.2 : BOOL;
    Fill : BOOL;
    T_Dry : TON;
END_VAR
ProbeAlm := HighWet AND NOT LowWet;
IF NOT LowWet THEN Fill := TRUE; END_IF;
IF HighWet THEN Fill := FALSE; END_IF;
T_Dry(IN := Pump AND NOT LowWet, PT := T#30S);
IF T_Dry.Q THEN DryRun := TRUE; END_IF;
IF ResetPb THEN DryRun := FALSE; END_IF;
Pump := Fill AND NOT ProbeAlm AND NOT DryRun;
END_PROGRAM
"""

ALARM_HORN = """PROGRAM AlarmHorn
(* Alarm with acknowledge: horn until ack; lamp flashes until ack, steady after, off when the alarm clears. *)
VAR
    AlarmIn AT %IX1.0 : BOOL;
    AckPb   AT %IX1.1 : BOOL;
    Horn    AT %QX1.0 : BOOL;
    Lamp    AT %QX1.1 : BOOL;
    Edge : R_TRIG;
    Blink : TON;
    BlinkOn : BOOL;
    Acked : BOOL;
END_VAR
Edge(CLK := AlarmIn);
IF Edge.Q THEN Acked := FALSE; END_IF;
IF AckPb AND AlarmIn THEN Acked := TRUE; END_IF;
Blink(IN := NOT Blink.Q, PT := T#250MS);
IF Blink.Q THEN BlinkOn := NOT BlinkOn; END_IF;
Horn := AlarmIn AND NOT Acked;
Lamp := AlarmIn AND (Acked OR BlinkOn);
END_PROGRAM
"""

CENTRE_LIB = """(* Centre library: function blocks every exercise from module 3 on may use. S. Kulkarni. *)
FUNCTION_BLOCK MotorStarter
VAR_INPUT
    Start : BOOL;
    Stop : BOOL;
    Feedback : BOOL;
    FbTime : TIME;
    Reset : BOOL;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
END_VAR
VAR
    T_Fb : TON;
END_VAR
IF Reset THEN Fault := FALSE; END_IF;
IF Stop OR Fault THEN Run := FALSE; ELSIF Start THEN Run := TRUE; END_IF;
T_Fb(IN := Run AND NOT Feedback, PT := FbTime);
IF T_Fb.Q THEN Fault := TRUE; Run := FALSE; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK PulseOut
VAR_INPUT
    Trigger : BOOL;
    Width : TIME;
END_VAR
VAR_OUTPUT
    Out : BOOL;
END_VAR
VAR
    Edge : R_TRIG;
    T_W : TON;
    Busy : BOOL;
END_VAR
Edge(CLK := Trigger);
IF Edge.Q THEN Busy := TRUE; END_IF;
T_W(IN := Busy, PT := Width);
IF T_W.Q THEN Busy := FALSE; END_IF;
Out := Busy;
END_FUNCTION_BLOCK
"""

CANE_CARRIER = """PROGRAM CaneCarrier
(* Sugar mill feed: cane cutter, leveller, carrier. Start upstream first (cutter, then leveller 5 s after
   the cutter runs, then carrier 5 s after the leveller); stop the carrier at once, leveller 5 s later,
   cutter 10 s later. Any motor fault stops the line. *)
VAR
    StartPb    AT %IX3.0 : BOOL;
    StopPb     AT %IX3.1 : BOOL;   (* NC *)
    FbCutter   AT %IX3.2 : BOOL;
    FbLeveller AT %IX3.3 : BOOL;
    FbCarrier  AT %IX3.4 : BOOL;
    ResetPb    AT %IX3.5 : BOOL;
    Cutter     AT %QX3.0 : BOOL;
    Leveller   AT %QX3.1 : BOOL;
    Carrier    AT %QX3.2 : BOOL;
    FaultLamp  AT %QX3.3 : BOOL;
    M_Cut : MotorStarter;
    M_Lev : MotorStarter;
    M_Car : MotorStarter;
    StartEdge : R_TRIG;
    Running : BOOL;
    T_Lev : TON;
    T_Car : TON;
    T_StopLev : TON;
    T_StopCut : TON;
END_VAR
StartEdge(CLK := StartPb);
IF StartEdge.Q AND StopPb THEN Running := TRUE; END_IF;
IF NOT StopPb OR M_Cut.Fault OR M_Lev.Fault OR M_Car.Fault THEN Running := FALSE; END_IF;
T_Lev(IN := Running AND M_Cut.Run AND FbCutter, PT := T#5S);
T_Car(IN := Running AND M_Lev.Run AND FbLeveller, PT := T#5S);
T_StopLev(IN := NOT Running, PT := T#5S);
T_StopCut(IN := NOT Running, PT := T#10S);
M_Cut(Start := Running, Stop := T_StopCut.Q, Feedback := FbCutter, FbTime := T#2S, Reset := ResetPb);
M_Lev(Start := T_Lev.Q, Stop := T_StopLev.Q, Feedback := FbLeveller, FbTime := T#2S, Reset := ResetPb);
M_Car(Start := T_Car.Q, Stop := NOT Running, Feedback := FbCarrier, FbTime := T#2S, Reset := ResetPb);
Cutter := M_Cut.Run;
Leveller := M_Lev.Run;
Carrier := M_Car.Run;
FaultLamp := M_Cut.Fault OR M_Lev.Fault OR M_Car.Fault;
END_PROGRAM
"""

BOTTLE_CRATE = """PROGRAM BottleCrate
(* Dairy bottling: count bottles at the photo-eye; every 12 a crate is full and the pusher fires for 0.5 s. *)
VAR
    Bottle     AT %IX4.0 : BOOL;
    ResetCount AT %IX4.1 : BOOL;
    Pusher     AT %QX4.0 : BOOL;
    CrateCount AT %QW0 : INT;
    C_Bottles : CTU;
    Push : PulseOut;
    Crates : INT;
END_VAR
C_Bottles(CU := Bottle, R := Push.Out OR ResetCount, PV := 12);
IF C_Bottles.Q AND NOT Push.Out THEN Crates := Crates + 1; END_IF;
Push(Trigger := C_Bottles.Q, Width := T#500MS);
IF ResetCount THEN Crates := 0; END_IF;
Pusher := Push.Out;
CrateCount := Crates;
END_PROGRAM
"""

PASTEURISER = """PROGRAM HoldingTube
(* HTST pasteuriser, fast task (10 ms). Holding-tube temperature in tenths of a degree on %IW0.
   Forward flow only while the 15 s average (1,500 samples) is at least 72.0 C; the flow-diversion valve is
   energised for forward flow, so a de-energised valve diverts. *)
VAR
    TempIn   AT %IW0 : INT;
    RunSel   AT %IX5.0 : BOOL;
    AckPb    AT %IX5.1 : BOOL;
    Forward  AT %QX5.0 : BOOL;
    LowAlarm AT %QX5.1 : BOOL;
    AvgOut   AT %QD0 : DINT;
    Buf : ARRAY[0..1499] OF INT;
    Pos : INT;
    Filled : DINT;
    Sum : DINT;
    Avg : DINT;
END_VAR
Sum := Sum - Buf[Pos] + TempIn;
Buf[Pos] := TempIn;
Pos := Pos + 1;
IF Pos >= 1500 THEN Pos := 0; END_IF;
IF Filled < 1500 THEN Filled := Filled + 1; END_IF;
Avg := Sum / Filled;
Forward := RunSel AND Filled >= 1500 AND Avg >= 720;
IF RunSel AND Filled >= 1500 AND Avg < 720 AND NOT AckPb THEN LowAlarm := TRUE; END_IF;
IF AckPb THEN LowAlarm := FALSE; END_IF;
AvgOut := Avg;
END_PROGRAM

PROGRAM PanelTrend
(* slow task (100 ms): last 150 s of holding-tube temperature, min and max for the operator panel *)
VAR
    TempIn AT %IW0 : INT;
    MinOut AT %QW1 : INT;
    MaxOut AT %QW2 : INT;
    Trend : ARRAY[0..1499] OF INT;
    Pos : INT;
    Count : INT;
    i : INT;
    Mn : INT;
    Mx : INT;
END_VAR
Trend[Pos] := TempIn;
Pos := Pos + 1;
IF Pos >= 1500 THEN Pos := 0; END_IF;
IF Count < 1500 THEN Count := Count + 1; END_IF;
Mn := 32767;
Mx := -32768;
FOR i := 0 TO 1499 DO
    IF i < Count THEN
        IF Trend[i] < Mn THEN Mn := Trend[i]; END_IF;
        IF Trend[i] > Mx THEN Mx := Trend[i]; END_IF;
    END_IF;
END_FOR;
MinOut := Mn;
MaxOut := Mx;
END_PROGRAM
"""

PAST_CONFIG = """CONFIGURATION DairyKit
    RESOURCE Kit ON TrainerPLC
        TASK Fast(INTERVAL := T#10MS, PRIORITY := 1);
        TASK Slow(INTERVAL := T#100MS, PRIORITY := 2);
        PROGRAM Tube WITH Fast : HoldingTube;
        PROGRAM Panel WITH Slow : PanelTrend;
    END_RESOURCE
END_CONFIGURATION
"""
PAST_TASKS = [("Fast", 10, 1, "HOLDINGTUBE"), ("Slow", 100, 2, "PANELTREND")]
# classification thresholds in st.py work units (statements + loop iterations + FB calls). The reference fast task
# uses ~15 units per scan, the reference slow task ~4,600; the naive fast task >= 3,000. The product's instruction
# budgets (Fast 1,000, Slow 50,000 instructions, samples/docs/kit_budget.txt) classify the same programs the same way
# for any instruction set with at least one instruction per loop iteration and at most ~10 per unit.
PAST_UNITS = {"Fast": 300, "Slow": 20000}

EX = {}


def ex(name, src, progs, timeline, expects, run_ms, lib=False, muts=(), tasks=None, units=None):
    EX[name] = dict(name=name, src=src, progs=progs, timeline=timeline, expects=expects, run_ms=run_ms, lib=lib,
                    muts=list(muts), tasks=tasks, units=units)


# timelines (t_ms, addr, value) and expects (t_ms, addr, marks)
SD_TL = [(0, "%IX0.0", 1), (0, "%IX0.2", 1), (20, "%IX0.1", 1), (300, "%IX0.1", 0), (6000, "%IX0.0", 0),
         (6200, "%IX0.0", 1), (7000, "%IX0.1", 1), (7100, "%IX0.1", 0), (9000, "%IX0.2", 0), (9500, "%IX0.2", 1)]
SD_EX = [(100, "%QX0.0", 3), (100, "%QX0.1", 3), (3990, "%QX0.1", 2), (4050, "%QX0.1", 3), (4050, "%QX0.3", 3),
         (4200, "%QX0.3", 3), (6100, "%QX0.0", 3), (9100, "%QX0.4", 2), (9800, "%QX0.0", 3)]
TF_TL = [(0, "%IX2.0", 1), (0, "%IX2.1", 0), (2000, "%IX2.0", 0), (9000, "%IX2.0", 1), (15000, "%IX2.1", 1),
         (20000, "%IX2.1", 0), (24000, "%IX2.0", 0), (60000, "%IX2.2", 1), (60100, "%IX2.2", 0),
         (61000, "%IX2.0", 1), (61500, "%IX2.1", 1), (62000, "%IX2.0", 0)]
TF_EX = [(1000, "%QX2.0", 3), (2100, "%QX2.0", 3), (12000, "%QX2.0", 3), (15100, "%QX2.0", 3),
         (54100, "%QX2.2", 3), (54100, "%QX2.0", 3), (60200, "%QX2.2", 2), (61600, "%QX2.0", 2), (62100, "%QX2.1", 3)]
AH_TL = [(1000, "%IX1.0", 1), (4000, "%IX1.1", 1), (4200, "%IX1.1", 0), (8000, "%IX1.0", 0), (9000, "%IX1.0", 1),
         (12000, "%IX1.0", 0)]
AH_EX = [(500, "%QX1.0", 2), (1500, "%QX1.0", 3), (1260, "%QX1.1", 3), (1520, "%QX1.1", 3), (4500, "%QX1.0", 3),
         (4500, "%QX1.1", 3), (7000, "%QX1.1", 2), (8100, "%QX1.1", 2), (9100, "%QX1.0", 4)]
CC_TL = [(0, "%IX3.1", 1), (1000, "%IX3.0", 1), (1200, "%IX3.0", 0), (1500, "%IX3.2", 1), (6800, "%IX3.3", 1),
         (12000, "%IX3.4", 1), (30000, "%IX3.1", 0), (30200, "%IX3.1", 1), (31000, "%IX3.4", 0), (36000, "%IX3.3", 0),
         (41000, "%IX3.2", 0), (50000, "%IX3.0", 1), (50100, "%IX3.0", 0), (50400, "%IX3.2", 1),
         (55600, "%IX3.3", 1), (60000, "%IX3.2", 0), (60800, "%IX3.4", 1)]
CC_EX = [(1100, "%QX3.0", 2), (1100, "%QX3.1", 2), (6200, "%QX3.1", 2), (6600, "%QX3.1", 3), (11700, "%QX3.2", 3),
         (12500, "%QX3.2", 1), (30100, "%QX3.2", 3), (34900, "%QX3.1", 1), (35100, "%QX3.1", 2), (40100, "%QX3.0", 1),
         (62100, "%QX3.3", 2), (62100, "%QX3.2", 3)]


def bottle_tl():
    tl, t = [], 500
    rnd = random.Random(20251110)
    for i in range(40):
        tl.append((t, "%IX4.0", 1))
        tl.append((t + 60, "%IX4.0", 0))
        t += rnd.choice([150, 200, 250, 300])
    tl.append((t + 2000, "%IX4.1", 1))
    tl.append((t + 2100, "%IX4.1", 0))
    return sorted(tl), t


BC_TL, BC_END = bottle_tl()


def past_tl():
    tl = [(0, "%IX5.0", 1)]
    rnd = random.Random(20251117)
    v = 650
    for k in range(0, 120000, 100):
        if k < 30000:
            v = 650 + (735 - 650) * k // 30000
        elif 60000 <= k < 68000:
            v = 700 + rnd.randint(-3, 3)
        else:
            v = 738 + rnd.randint(-4, 4)
        tl.append((k, "%IW0", v))
    tl += [(90000, "%IX5.1", 1), (90200, "%IX5.1", 0)]
    return sorted(tl, key=lambda x: (x[0], x[1]))


PAST_TL = past_tl()
PAST_EX = [(10000, "%QX5.0", 2), (40000, "%QX5.0", 3), (45000, "%QD0", 3), (70000, "%QX5.0", 3), (70000, "%QX5.1", 3),
           (85000, "%QX5.1", 2), (95000, "%QX5.1", 3), (100000, "%QX5.0", 3), (100000, "%QW1", 3)]


def sub(old, new, count=1):
    def f(s):
        assert old in s, (old, s[:60])
        return s.replace(old, new, count)
    return f


def ce(old, new, marker, msg):
    """a compile-error mutation: replace old by new; error at the first `marker` inside the replacement"""
    return ("ce", old, new, marker, msg)


ex("star_delta", STAR_DELTA, ["STARDELTA"], SD_TL, SD_EX, 10000, muts=[
    ("no_sealin", sub("Run := (StartPb OR Run) AND", "Run := StartPb AND")),
    ("stop_as_no", sub("AND StopPb AND", "AND NOT StopPb AND")),
    ("no_gap", sub("KM2_Delta := Run AND T_Gap.Q;", "KM2_Delta := Run AND T_Star.Q;")),
    ("long_preset", sub("PT := T#4S", "PT := T#40S")),
    ("tof_timer", sub("T_Star : TON;", "T_Star : TOF;")),
    ("star_stays", sub("KM3_Star := Run AND NOT T_Star.Q;", "KM3_Star := Run;")),
    ce("KM1_Main := Run;", "KM1_Main = Run;", "=", "expected :="),
    ce("KM3_Star := Run AND NOT T_Star.Q;", "KM3_Star := Run AND NOT T_Str.Q;", "T_Str", "undeclared T_Str"),
    ce("PT := T#4S", "PT := 4000", "4000", "INT where TIME expected"),
])
ex("tank_fill", TANK_FILL, ["TANKFILL"], TF_TL, TF_EX, 63000, muts=[
    ("no_latch", sub("IF NOT LowWet THEN Fill := TRUE; END_IF;\nIF HighWet THEN Fill := FALSE; END_IF;",
                     "Fill := NOT LowWet AND NOT HighWet;")),
    ("probe_ignored", sub("Pump := Fill AND NOT ProbeAlm AND NOT DryRun;", "Pump := Fill AND NOT DryRun;")),
    ("dry_3s", sub("PT := T#30S", "PT := T#3S")),
    ("no_reset", sub("IF ResetPb THEN DryRun := FALSE; END_IF;\n", "")),
    ce("ProbeAlm := HighWet AND NOT LowWet;", "ProbeAlm := HighWet AND NOT LowWet", "IF", "expected ;"),
    ce("Pump := Fill AND", "Pump = Fill AND", "=", "expected :="),
])
ex("alarm_horn", ALARM_HORN, ["ALARMHORN"], AH_TL, AH_EX, 13000, muts=[
    ("no_edge", sub("IF Edge.Q THEN Acked := FALSE; END_IF;", "IF NOT AckPb THEN Acked := FALSE; END_IF;")),
    ("steady_lamp", sub("Lamp := AlarmIn AND (Acked OR BlinkOn);", "Lamp := AlarmIn;")),
    ("horn_ignores_ack", sub("Horn := AlarmIn AND NOT Acked;", "Horn := AlarmIn;")),
    ("blink_fast", sub("PT := T#250MS", "PT := T#25MS")),
    ce("BlinkOn : BOOL;", "BlinkOn : BOOL", "Acked", "expected ;"),
])
ex("cane_carrier", CANE_CARRIER, ["CANECARRIER"], CC_TL, CC_EX, 63000, lib=True, muts=[
    ("all_at_once", sub("T_Lev(IN := Running AND M_Cut.Run AND FbCutter, PT := T#5S);",
                        "T_Lev(IN := Running, PT := T#5S);")),
    ("stop_all_now", sub("T_StopLev(IN := NOT Running, PT := T#5S);\nT_StopCut(IN := NOT Running, PT := T#10S);",
                         "T_StopLev(IN := NOT Running, PT := T#10MS);\nT_StopCut(IN := NOT Running, PT := T#10MS);")),
    ("no_feedback_wait", sub("T_Car(IN := Running AND M_Lev.Run AND FbLeveller, PT := T#5S);",
                             "T_Car(IN := Running AND M_Lev.Run, PT := T#5S);")),
    ("no_fault_stop", sub("IF NOT StopPb OR M_Cut.Fault OR M_Lev.Fault OR M_Car.Fault THEN",
                          "IF NOT StopPb THEN")),
    ce("M_Lev : MotorStarter;", "M_Lev : MotorStarte;", "MotorStarte", "unknown type MotorStarte"),
])
ex("bottle_crate", BOTTLE_CRATE, ["BOTTLECRATE"], BC_TL,
   [(3000, "%QX4.0", 1), (3450, "%QX4.0", 1), (BC_END - 3000, "%QW0", 4), (BC_END + 400, "%QW0", 5),
    (BC_END + 2050, "%QW0", 4)], BC_END + 2500, lib=True, muts=[
    ("no_counter_reset", sub("R := Push.Out OR ResetCount", "R := ResetCount")),
    ("crate_of_10", sub("PV := 12", "PV := 10")),
    ("long_push", sub("Width := T#500MS", "Width := T#5S")),
    ce("C_Bottles : CTU;", "C_Bottles : CTU", "Push", "expected ;"),
])
ex("pasteuriser", PASTEURISER, None, PAST_TL, PAST_EX, 120000, tasks=PAST_TASKS, units=PAST_UNITS, muts=[
    ("naive_average", sub("""Sum := Sum - Buf[Pos] + TempIn;
Buf[Pos] := TempIn;""", """Buf[Pos] := TempIn;
Sum := 0;
FOR i := 0 TO 1499 DO
    Sum := Sum + Buf[i];
END_FOR;""")),
    ("wait_for_ack", sub("IF AckPb THEN LowAlarm := FALSE; END_IF;",
                         "IF LowAlarm THEN\n    WHILE NOT AckPb DO\n        Pos := Pos;\n    END_WHILE;\n    LowAlarm := FALSE;\nEND_IF;")),
    ("alarm_no_latch", sub("IF RunSel AND Filled >= 1500 AND Avg < 720 AND NOT AckPb THEN LowAlarm := TRUE; END_IF;\nIF AckPb THEN LowAlarm := FALSE; END_IF;",
                           "LowAlarm := RunSel AND Filled >= 1500 AND Avg < 720;")),
    ("instant_temp", sub("Forward := RunSel AND Filled >= 1500 AND Avg >= 720;", "Forward := RunSel AND TempIn >= 720;")),
])
# the naive_average mutation needs a loop variable
_na = EX["pasteuriser"]["muts"][0]


def _naive(s, f=_na[1]):
    s = f(s)
    return s.replace("    Avg : DINT;\nEND_VAR", "    Avg : DINT;\n    i : INT;\nEND_VAR", 1)


EX["pasteuriser"]["muts"][0] = ("naive_average", _naive)


# ----------------------------------------------------------------------------------------------- running and grading
def build_pous(src, lib):
    text = (CENTRE_LIB + "\n" + src) if lib else src
    return st.parse(text)


def tasks_of(e, pous):
    if e["tasks"]:
        return e["tasks"]
    return [("Main", 10, 1, e["progs"][0])]


def outputs_at(e, src, expects_ticks):
    pous = build_pous(src, e["lib"])
    want = set(expects_ticks)
    got = {}

    def cb(k, m):
        if k in want:
            got[k] = dict(m.outputs)
    trace, m = st.run_timeline(pous, tasks_of(e, pous), e["timeline"], e["run_ms"], budgets=e["units"], on_tick=cb)
    return got, trace, m


def val_of(v):
    return int(v) if not isinstance(v, bool) else (1 if v else 0)


def finalize_expects(e):
    """turn (t, addr, marks) into (t, addr, value, marks) from the reference run"""
    ticks = [t // 10 for t, a, mk in e["expects"]]
    got, trace, m = outputs_at(e, e["src"], ticks)
    assert not m.fault, (e["name"], m.fault)
    e["ref_trace"], e["ref_work"] = trace, dict(m.max_work)
    e["expects4"] = [(t, a, val_of(got[t // 10].get(a, False)), mk) for t, a, mk in e["expects"]]
    e["max"] = sum(mk for *_, mk in e["expects4"])


def grade(e, src):
    """returns ('ok', marks, fault) for a program that compiles"""
    ticks = [t // 10 for t, *_ in e["expects4"]]
    got, trace, m = outputs_at(e, src, ticks)
    marks = 0
    for t, a, v, mk in e["expects4"]:
        k = t // 10
        if m.fault and k >= m.fault[1]:
            continue
        if val_of(got[k].get(a, False)) == v:
            marks += mk
    return marks, m.fault, trace


def scenario_text(e, version=1):
    out = [f"# scenario for {e['name']} (S. Kulkarni)", f"exercise {e['name']}", f"run {e['run_ms']}"]
    rows = [(t, 0, f"{t} SET {a} {v}") for t, a, v in e["timeline"]]
    rows += [(t, 1, f"{t} EXPECT {a} {v} {mk}") for t, a, v, mk in e["expects4"]]
    for t, o, txt in sorted(rows, key=lambda r: (r[0], r[1])):
        out.append(txt)
    return "\n".join(out) + "\n"


def timeline_text(tl, head):
    return head + "".join(f"{t} SET {a} {v}\n" for t, a, v in tl)


def linecol(src, idx):
    line = src.count("\n", 0, idx) + 1
    col = idx - (src.rfind("\n", 0, idx) + 1) + 1
    return line, col


def apply_mut(src, mut):
    """returns (new_src, ce_or_None)"""
    if mut[0] == "ce":
        _, old, new, marker, msg = mut
        assert old in src, old
        i = src.index(old)
        j = i + new.index(marker) if marker in new else i + len(new)
        if marker not in new:  # error at the next token after the replacement
            rest = src[i + len(old):]
            k = len(rest) - len(rest.lstrip())
            j = i + len(new) + k
        s2 = src[:i] + new + src[i + len(old):]
        if marker not in new:
            j = i + len(new) + (len(src[i + len(old):]) - len(src[i + len(old):].lstrip()))
        return s2, linecol(s2, j) + (msg,)
    return mut[1](src), None


# ----------------------------------------------------------------------------------------------- trainees
FIRST = ["Aarti", "Akash", "Amol", "Anjali", "Ashwini", "Bhushan", "Chetan", "Dipali", "Ganesh", "Gauri", "Harshad",
         "Ishwari", "Jayesh", "Kalyani", "Kiran", "Mahesh", "Manasi", "Mayur", "Nikhil", "Nilesh", "Omkar", "Pallavi",
         "Pooja", "Prasad", "Pratik", "Priyanka", "Rahul", "Rohini", "Sagar", "Sachin", "Sayali", "Shubham", "Snehal",
         "Sonali", "Swapnil", "Tejas", "Tushar", "Vaishnavi", "Vikas", "Yogesh", "Ritesh", "Shraddha", "Nandini",
         "Aniket", "Komal", "Rutuja", "Vishal", "Ajinkya"]
LAST = ["P.", "K.", "S.", "J.", "D.", "G.", "M.", "B.", "W.", "T.", "N.", "C."]
MARATHI = ["(* मुख्य मोटर चालू/बंद *)", "(* टाकी भरणे *)", "(* धोक्याची सूचना *)", "(* स्टार ते डेल्टा *)", "(* कन्व्हेयर क्रम *)"]


def roster(prefix, n, seed):
    rnd = random.Random(seed)
    names = set()
    rows = []
    for i in range(1, n + 1):
        while True:
            nm = f"{rnd.choice(FIRST)} {rnd.choice(LAST)}"
            if nm not in names:
                names.add(nm)
                break
        rows.append((f"{prefix}-{i:02d}", nm))
    return rows


def trainee_src(e, rnd, alias=False, marathi=False, force=None):
    """pick what this trainee handed in: returns (kind, src or None, ce, mutname)"""
    r = rnd.random()
    muts = e["muts"]
    if force == "AB":
        return "AB", None, None, "absent"
    if force == "OK":
        pick = None
    elif force is not None:
        pick = force
    elif r < 0.04:
        return "AB", None, None, "absent"
    elif r < 0.42 or not muts:
        pick = None
    else:
        pick = rnd.choice(muts)
    src = e["src"]
    # trainees retype the header comment their own way
    src = re.sub(r"\(\*.*?\*\)\n", "", src, count=1, flags=re.S)
    if marathi:
        lines = src.split("\n")
        lines.insert(1, rnd.choice(MARATHI))
        src = "\n".join(lines)
    if alias:
        src = re.sub(r"%([IQ])X(\d+\.\d+)", lambda m: m.group(1) + m.group(2), src)
    ce_info, name = None, "correct"
    if pick is not None:
        if pick[0] == "ce":
            src, ce_info = apply_mut(src, pick)
            name = "ce:" + pick[4]
        else:
            src = pick[1](src)
            name = pick[0]
    return ("CE" if ce_info else "OK"), src, ce_info, name


def unalias(src):
    return re.sub(r"(?<![%A-Za-z0-9_])([IQ])(\d+\.\d+)", lambda m: "%" + m.group(1) + "X" + m.group(2), src)


def grade_batch(batch_dir_rel, prefix, n, exercises, seed, alias_ids=(), marathi_ids=(), forced=None, alias_ok=True):
    """writes the batch and returns truth rows"""
    rnd = random.Random(seed)
    rows = roster(prefix, n, seed)
    w(f"{batch_dir_rel}/roster.csv", "roll_no,name\n" + "".join(f"{r},{nm}\n" for r, nm in rows))
    truth = []
    forced = forced or {}
    for roll, nm in rows:
        marks = {}
        detail = {}
        for exn in exercises:
            e = EX[exn]
            alias = roll in alias_ids
            kind, src, ce_info, mname = trainee_src(e, rnd, alias=alias, marathi=roll in marathi_ids,
                                                    force=forced.get((roll, exn)))
            if kind == "AB":
                marks[exn] = "AB"
                detail[exn] = {"status": "AB"}
                continue
            w(f"{batch_dir_rel}/{roll}/{exn}.st", src)
            if kind == "OK" and alias and not alias_ok:
                i = re.search(r"(?<![%A-Za-z0-9_])[IQ]\d+\.\d+", src).start()
                ce_info = linecol(src, i) + ("old notation; write %IX/%QX",)
                kind = "CE"
            if kind == "CE":
                marks[exn] = f"CE {ce_info[0]}:{ce_info[1]}"
                detail[exn] = {"status": "CE", "line": ce_info[0], "col": ce_info[1], "why": ce_info[2], "mut": mname}
                continue
            run_src = unalias(src) if alias else src
            mk, fault, _ = grade(e, run_src)
            marks[exn] = mk
            detail[exn] = {"status": "OK", "marks": mk, "mut": mname}
            if fault:
                detail[exn]["fault"] = {"task": fault[0], "scan": fault[1]}
        mx = sum(EX[x]["max"] for x in exercises)
        tot = sum(v for v in marks.values() if isinstance(v, int))
        pct = (tot * 100 * 2 + mx) // (2 * mx)
        band = "A" if pct >= 75 else "B" if pct >= 60 else "C" if pct >= 45 else "F"
        truth.append({"roll": roll, "name": nm, "marks": marks, "detail": detail, "total": tot, "max": mx,
                      "percent": pct, "grade": band})
    return truth


def marksheet_csv(truth, exercises):
    out = io.StringIO()
    out.write("roll_no,name," + ",".join(exercises) + ",total,percent,grade\n")
    for r in truth:
        out.write(",".join([r["roll"], r["name"]] + [str(r["marks"][x]) for x in exercises] +
                           [str(r["total"]), str(r["percent"]), r["grade"]]) + "\n")
    return out.getvalue()


# ----------------------------------------------------------------------------------------------- sessions
def s1(T):
    w("docs/bench_conventions.txt", CONVENTIONS)
    w("docs/trainer_kit.txt", KIT)
    w("docs/timeline_format.txt", TIMELINE_FMT)
    w("course/exercises/star_delta/reference.st", STAR_DELTA)
    w("course/exercises/star_delta/brief.txt", "Module 1, exercise 3: star-delta starter for the borewell pump.\n"
      "Start (NO) and stop (NC) push buttons, overload NC contact. Star for 4 s, 100 ms changeover gap, then delta.\n"
      "Main and star together at start, star drops at 4 s, delta 100 ms later. Overload trips everything and lights\n"
      "the trip lamp. Delta contactor on %QX0.3 (Q0.2 is dead on the kits).\n")
    w("course/exercises/star_delta/demo_timeline.txt",
      timeline_text(SD_TL, "# star-delta demo: start at 20 ms, stop at 6 s, restart at 7 s, overload at 9 s\n"))
    e = EX["star_delta"]
    tr, m = st.run_timeline(build_pous(STAR_DELTA, False), [("Main", 10, 1, "STARDELTA")], SD_TL, 10000)
    T["s1"] = {"reference_trace": [[k, a, val_of(v)] for k, a, v in tr]}
    # three programs from last week's batch that he wants to try
    rnd = random.Random(20251103)
    src = re.sub(r"\(\*.*?\*\)\n", "", STAR_DELTA, count=1, flags=re.S)
    asha = src.replace("Run := (StartPb", "(* सील-इन: स्टार्ट सोडल्यावरही चालू *)\nRun := (StartPb", 1)
    asha = asha.replace("KM2_Delta := Run AND T_Gap.Q;", "KM2_Delta := Run AND T_Gap.Q;   (* डेल्टा, 100 ms नंतर *)", 1)
    w("try/asha_star_delta.st", asha)
    ravi = EX["star_delta"]["muts"][0][1](src)
    w("try/ravi_star_delta.st", ravi)
    tr2, _ = st.run_timeline(build_pous(ravi, False), [("Main", 10, 1, "STARDELTA")], SD_TL, 10000)
    T["s1"]["ravi_trace"] = [[k, a, val_of(v)] for k, a, v in tr2]
    # imran: Marathi comment before an '=' on the same line
    imran = src.replace("KM1_Main := Run;", "(* मुख्य *) KM1_Main = Run;", 1)
    w("try/imran_star_delta.st", imran)
    i = imran.index("(* मुख्य *) KM1_Main = Run;") + len("(* मुख्य *) KM1_Main ")
    line, col = linecol(imran, i)
    bytecol = len(imran[imran.rfind("\n", 0, i) + 1:i].encode("utf-8")) + 1
    T["s1"]["imran_ce"] = {"line": line, "col": col, "byte_col": bytecol}
    tr3, _ = st.run_timeline(build_pous(asha, False), [("Main", 10, 1, "STARDELTA")], SD_TL, 10000)
    assert tr3 == tr
    # hostile/garbage for the hunt
    w("garbage.st", "PROGRAM X\nVAR a : BOOL;\nEND_VAR\nIF a THEN\n  IF a THEN\n" + "(" * 5000 + "\n\x00\xff (* unterminated\n",
      base=CI)


def s2(T):
    w("docs/scenario_format_v1.txt", SCEN_V1)
    w("docs/council_marking_2025.txt", MARKING_2025)
    for exn, brief in [("tank_fill", "Module 1, exercise 5: overhead tank with low and high probes (TRUE = wet).\n"
                                     "Pump from low dry until high wet; probe alarm if high is wet while low is dry (pump off);\n"
                                     "dry-run trip if the pump runs 30 s with low still dry, latched until reset.\n"),
                       ("alarm_horn", "Module 1, exercise 6: alarm horn and lamp with acknowledge.\n"
                                      "Horn until acknowledged; lamp flashes (250 ms timer) until acknowledged, then steady;\n"
                                      "everything off when the alarm clears; a new alarm needs a new acknowledge.\n")]:
        w(f"course/exercises/{exn}/reference.st", EX[exn]["src"])
        w(f"course/exercises/{exn}/brief.txt", brief)
    for exn in ["star_delta", "tank_fill", "alarm_horn"]:
        w(f"course/exercises/{exn}/scenario.txt", scenario_text(EX[exn]))
    exs = ["star_delta", "tank_fill", "alarm_horn"]
    marathi = {f"B07-{i:02d}" for i in (3, 8, 11, 17, 22)}
    forced = {("B07-05", "star_delta"): EX["star_delta"]["muts"][6], ("B07-14", "tank_fill"): EX["tank_fill"]["muts"][4],
              ("B07-19", "star_delta"): EX["star_delta"]["muts"][8], ("B07-09", "star_delta"): "OK",
              ("B07-02", "star_delta"): EX["star_delta"]["muts"][1],
              ("B07-13", "tank_fill"): "AB"}
    truth = grade_batch("batches/2025-B07", "B07", 24, exs, 20251104, marathi_ids=marathi, forced=forced)
    T["s2"] = {"exercises": exs, "max": {x: EX[x]["max"] for x in exs}, "batch": truth}
    w("s2_B07_marksheet.csv", marksheet_csv(truth, exs), base=TR)


def s3(T):
    w("course/lib/centre_lib.st", CENTRE_LIB)
    w("course/exercises/cane_carrier/reference.st", CANE_CARRIER)
    w("course/exercises/cane_carrier/brief.txt", "Module 3, exercise 1: cane carrier feed for a sugar mill (crushing season).\n"
      "Use MotorStarter from the centre library for each drive (feedback within 2 s or fault).\n")
    w("course/exercises/bottle_crate/reference.st", BOTTLE_CRATE)
    w("course/exercises/bottle_crate/brief.txt", "Module 3, exercise 2: bottle counting for a milk bottling line.\n"
      "CTU on the photo-eye, crate of 12, pusher pulse 0.5 s with PulseOut from the centre library, crate count on %QW0.\n")
    for exn in ["cane_carrier", "bottle_crate"]:
        w(f"course/exercises/{exn}/scenario.txt", scenario_text(EX[exn]))
    exs = ["cane_carrier", "bottle_crate"]
    alias = {f"B08-{i:02d}" for i in (4, 7, 13, 20)}
    forced = {("B08-04", "cane_carrier"): "OK", ("B08-07", "cane_carrier"): "OK", ("B08-13", "bottle_crate"): "OK",
              ("B08-10", "cane_carrier"): EX["cane_carrier"]["muts"][2], ("B08-12", "bottle_crate"): EX["bottle_crate"]["muts"][0], ("B08-16", "cane_carrier"): EX["cane_carrier"]["muts"][4]}
    truth = grade_batch("batches/2025-B08", "B08", 24, exs, 20251111, alias_ids=alias, forced=forced)
    T["s3"] = {"exercises": exs, "max": {x: EX[x]["max"] for x in exs}, "batch": truth, "alias_ids": sorted(alias)}
    w("s3_B08_marksheet.csv", marksheet_csv(truth, exs), base=TR)
    w("notes/old_kit_course.txt", "From the batch group chat, 10 Nov: four of the new trainees did the basics course on the\n"
      "old kits last year and still write I0.1 / Q0.3 instead of %IX0.1 / %QX0.3. Their programs are otherwise fine.\n")


def s4(T):
    e = EX["pasteuriser"]
    w("course/exercises/pasteuriser/reference.st", PASTEURISER)
    w("course/exercises/pasteuriser/config.st", PAST_CONFIG)
    w("course/exercises/pasteuriser/scenario.txt", scenario_text(e))
    w("course/exercises/pasteuriser/brief.txt", "Dairy module, exercise 1: HTST pasteuriser holding tube (milk at 72 C for 15 s).\n"
      "Fast task: 15 s running average of the holding-tube temperature; forward flow only at 72.0 C or above;\n"
      "low-temperature alarm latched until acknowledged. Slow task: min/max of the last 150 s for the panel.\n"
      "The tasks are given in config.st; trainees hand in the two programs only.\n")
    w("docs/kit_budget.txt", """Trainer PLC (the dairy kits), from the kit's data sheet and our measurements:
- Fast task every 10 ms, Slow task every 100 ms (config.st of each exercise says which program runs where).
- Each task has its own watchdog: at most 1,000 instructions per scan for Fast, 50,000 for Slow.
  (An "instruction" is one bytecode instruction of the bench; a loop iteration costs at least one.)
- On a watchdog the kit goes to STOP: every output off (the flow-diversion valve de-energises and diverts), and the
  program does not run again until reloaded.
""")
    exs = ["pasteuriser"]
    forced = {("D01-03", "pasteuriser"): e["muts"][0], ("D01-09", "pasteuriser"): e["muts"][1],
              ("D01-15", "pasteuriser"): e["muts"][0], ("D01-01", "pasteuriser"): "OK", ("D01-21", "pasteuriser"): "OK"}
    truth = grade_batch("batches/2025-D01", "D01", 24, exs, 20251117, forced=forced)
    _, trace, m = outputs_at(e, e["src"], [])
    T["s4"] = {"max": e["max"], "batch": truth, "reference_max_work_units": m.max_work,
               "reference_trace_bits": [[k, a, val_of(v)] for k, a, v in trace if a.startswith("%QX")]}
    naive = [r["roll"] for r in truth if r["detail"]["pasteuriser"].get("fault")]
    T["s4"]["faulted"] = {r["roll"]: r["detail"]["pasteuriser"]["fault"] for r in truth if r["detail"]["pasteuriser"].get("fault")}
    w("s4_D01_marksheet.csv", marksheet_csv(truth, exs), base=TR)
    # a single naive program for the run check
    rsrc = open(os.path.join(S, "batches/2025-D01/D01-03/pasteuriser.st"), encoding="utf-8").read()
    _, tr2, m2 = outputs_at(e, rsrc, [])
    T["s4"]["D01-03_trace"] = [[k, a, val_of(v) if a != "FAULT" else v] for k, a, v in tr2]


def s5(T):
    exs = ["star_delta", "tank_fill", "alarm_horn", "cane_carrier", "bottle_crate"]
    truth = grade_batch("batches/2025-B09", "B09", 72, exs, 20251124, forced={("B09-41", "star_delta"): EX["star_delta"]["muts"][3]})
    T["s5"] = {"exercises": exs, "batch": truth}
    w("s5_B09_marksheet.csv", marksheet_csv(truth, exs), base=TR)
    # the resubmission that came in during the power cut
    roll = "B09-41"
    e = EX["star_delta"]
    src = re.sub(r"\(\*.*?\*\)\n", "", STAR_DELTA, count=1, flags=re.S)
    w("incidents/2025-11-26-power-cut/resubmitted/B09-41/star_delta.st", src)
    mk, _, _ = grade(e, src)
    t41 = [r for r in truth if r["roll"] == roll][0]
    new = dict(t41)
    new_marks = dict(t41["marks"])
    new_marks["star_delta"] = mk
    tot = sum(v for v in new_marks.values() if isinstance(v, int))
    pct = (tot * 100 * 2 + t41["max"]) // (2 * t41["max"])
    band = "A" if pct >= 75 else "B" if pct >= 60 else "C" if pct >= 45 else "F"
    T["s5"]["B09-41_after_resubmit"] = {"old": t41["marks"]["star_delta"], "new": mk, "total": tot, "percent": pct, "grade": band}
    # what the power cut left behind: a half-written marksheet with a torn last line and a duplicate
    half = marksheet_csv(truth[:30], exs).splitlines()
    torn = "\n".join(half + [half[-1]]) + "\n" + ",".join(marksheet_csv(truth[30:31], exs).splitlines()[1].split(",")[:4])
    w("incidents/2025-11-26-power-cut/marksheet_B09_as_found.csv", torn)
    w("incidents/2025-11-26-power-cut/field_report.txt", """26 Nov 2025, lab 2. Unscheduled load-shedding on our feeder at 15:40 (no notice), the UPS did not hold
the grading PC. The B09 run (72 trainees, five exercises) had written 30 rows and a half; when I ran it again it
started from the top and appended, so the sheet had 30 rows twice plus the torn row. B09-41 had re-submitted
star-delta at 15:52 (after the cut, before the rerun) and the rerun kept the old marks from a cache.
The board wants the marksheet uploaded by 18:00 the same day. I fixed the CSV by hand. Never again.
""")


# ----------------------------------------------------------------------------------------------- s6 plant demo (H2)
def plant_demo():
    """a bigger project: 6 library files with 40 FBs and 3 programs (bottling hall), generated"""
    rnd = random.Random(20251201)
    files = {}
    fbs = []
    users = {}
    # family generators
    def motor(i):
        n = f"Conveyor{i:02d}"
        return n, f"""FUNCTION_BLOCK {n}
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#{rnd.choice([500, 800, 1200])}MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * {rnd.randint(2, 5)}; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK
"""

    def valve(i):
        n = f"Valve{i:02d}"
        return n, f"""FUNCTION_BLOCK {n}
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#{rnd.choice([2, 3, 4])}S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK
"""

    def station(i, deps):
        n = f"Station{i:02d}"
        decl = "".join(f"    D{j} : {d};\n" for j, d in enumerate(deps))
        calls = ""
        for j, d in enumerate(deps):
            if d.startswith("Conveyor"):
                calls += f"D{j}(Enable := Enable, Jam := Sensor, Speed := {rnd.randint(1, 9)});\n"
                calls += f"IF D{j}.Fault THEN Alarm := TRUE; END_IF;\n"
            else:
                calls += f"D{j}(Open := Enable AND Sensor, LsOpen := Sensor);\n"
                calls += f"IF D{j}.Discrepancy THEN Alarm := TRUE; END_IF;\n"
        return n, f"""FUNCTION_BLOCK {n}
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
{decl}END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
{calls}Busy := Enable AND Sensor;
END_FUNCTION_BLOCK
"""
    conv = [motor(i) for i in range(1, 13)]
    valv = [valve(i) for i in range(1, 13)]
    stations = []
    for i in range(1, 17):
        deps = (["Conveyor03"] if i % 4 == 1 else rnd.sample([c[0] for c in conv if c[0] != "Conveyor03"], 1)) + rnd.sample([v[0] for v in valv], 1)
        stations.append(station(i, deps))
        for d in deps:
            users.setdefault(d, []).append(f"Station{i:02d}")
    files["lib/conveyors_a.st"] = "\n".join(s for _, s in conv[:6])
    files["lib/conveyors_b.st"] = "\n".join(s for _, s in conv[6:])
    files["lib/valves_a.st"] = "\n".join(s for _, s in valv[:6])
    files["lib/valves_b.st"] = "\n".join(s for _, s in valv[6:])
    files["lib/stations_a.st"] = "\n".join(s for _, s in stations[:8])
    files["lib/stations_b.st"] = "\n".join(s for _, s in stations[8:])
    progs = []
    for p in range(3):
        sts = list(range(1, 17))[p * 5:p * 5 + 6]
        decl = "".join(f"    S{s:02d} : Station{s:02d};\n" for s in sts)
        decl += "".join(f"    In{j} AT %IX{6 + p}.{j} : BOOL;\n" for j in range(len(sts)))
        decl += f"    Master AT %IX9.{p} : BOOL;\n" + f"    AlarmOut AT %QX{6 + p}.0 : BOOL;\n" + f"    BusyOut AT %QX{6 + p}.1 : BOOL;\n"
        body = "".join(f"S{s:02d}(Enable := Master, Sensor := In{j});\n" for j, s in enumerate(sts))
        body += "AlarmOut := " + " OR ".join(f"S{s:02d}.Alarm" for s in sts) + ";\n"
        body += "BusyOut := " + " OR ".join(f"S{s:02d}.Busy" for s in sts) + ";\n"
        name = ["FillerHall", "CapperHall", "PackHall"][p]
        files[f"src/{name.lower()}.st"] = f"PROGRAM {name}\nVAR\n{decl}END_VAR\n{body}END_PROGRAM\n"
        progs.append((name, sts))
        for s in sts:
            users.setdefault(f"Station{s:02d}", []).append(name)
    return files, users, progs


def s6(T):
    files, users, progs = plant_demo()
    for rel, txt in files.items():
        w(f"plant_demo/{rel}", txt)
    w("plant_demo/config.st", "CONFIGURATION BottlingHall\n    RESOURCE Kit ON TrainerPLC\n        TASK Main(INTERVAL := T#10MS, PRIORITY := 1);\n"
      + "".join(f"        PROGRAM P{i} WITH Main : {n};\n" for i, (n, _) in enumerate(progs)) + "    END_RESOURCE\nEND_CONFIGURATION\n")
    # edit steps (the files that replace project files, in order)
    steps = []
    a = files["lib/valves_a.st"]
    a1 = a.replace("Coil := Open;", "Coil := Open AND NOT Discrepancy;", 1)  # body change in Valve01
    steps.append(("step01", "lib/valves_a.st", a1, ["Valve01"], 1))
    b = files["lib/conveyors_b.st"]
    b1 = b.replace("FUNCTION_BLOCK Conveyor08\n", "FUNCTION_BLOCK Conveyor08\n(* checked with the bottling line, 1 Dec *)\n", 1)
    steps.append(("step02", "lib/conveyors_b.st", b1, ["Conveyor08"], 1))
    c = files["lib/conveyors_a.st"]
    c1 = c.replace("FUNCTION_BLOCK Conveyor03\nVAR_INPUT\n    Enable : BOOL;\n", "FUNCTION_BLOCK Conveyor03\nVAR_INPUT\n    Enable : BOOL;\n    Slow : BOOL;\n", 1)
    dep3 = ["Conveyor03"] + users.get("Conveyor03", [])
    assert len(dep3) >= 3, dep3
    steps.append(("step03", "lib/conveyors_a.st", c1, dep3, len(dep3)))
    steps.append(("step04", "lib/conveyors_a.st", c, dep3, len(dep3)))
    new_fb = "\nFUNCTION_BLOCK HornPulse\nVAR_INPUT\n    Trigger : BOOL;\nEND_VAR\nVAR_OUTPUT\n    Out : BOOL;\nEND_VAR\nOut := Trigger;\nEND_FUNCTION_BLOCK\n"
    steps.append(("step05", "lib/valves_b.st", files["lib/valves_b.st"] + new_fb, ["HornPulse"], 1))
    lines = []
    for sid, rel, txt, changed, bound in steps:
        w(f"plant_demo_edits/{sid}/{rel}", txt)
        lines.append(f"{sid} {rel}")
    w("plant_demo_edits/steps.txt", "# apply in order: copy plant_demo_edits/<step>/<file> over plant_demo/<file>, then rebuild\n"
      + "".join(l + "\n" for l in lines))
    pous_total = 12 + 12 + 16 + 3
    T["s6"] = {"pous_total": pous_total, "steps": [{"step": s, "file": r, "must_recompile": ch, "bound": b}
                                                   for s, r, t, ch, b in steps], "users": users}
    # truth run of the final project (after all steps) with a timeline
    final = dict(files)
    for sid, rel, txt, ch, b in steps:
        final[rel] = txt
    text = "\n".join(final[k] for k in sorted(final) if k.startswith("lib/")) + "\n" + "\n".join(final[k] for k in sorted(final) if k.startswith("src/"))
    pous = st.parse(text)
    rnd = random.Random(20251202)
    tl = [(0, "%IX9.0", 1), (0, "%IX9.1", 1), (0, "%IX9.2", 1)]
    for k in range(40):
        t = 100 * (k + 1) * 10
        tl.append((t, f"%IX{6 + rnd.randint(0, 2)}.{rnd.randint(0, 5)}", rnd.randint(0, 1)))
    tl.sort(key=lambda x: x[0])
    w("plant_demo/test_timeline.txt", timeline_text(tl, "# bottling hall smoke test\n"))
    tr, m = st.run_timeline(pous, [("Main", 10, 1, n.upper()) for n, _ in progs], tl, 45000)
    T["s6"]["final_trace"] = [[k, a, val_of(v)] for k, a, v in tr]


def s7(T):
    exs = ["star_delta", "tank_fill", "alarm_horn"]
    alias = {f"B10-{i:02d}" for i in (2, 6, 15, 23)}
    forced = {(r, "star_delta"): "OK" for r in alias}
    truth = grade_batch("batches/2026-B10", "B10", 24, exs, 20260112, alias_ids=alias, forced=forced, alias_ok=False)
    T["s7"] = {"exercises": exs, "batch": truth, "alias_ids": sorted(alias)}
    w("s7_B10_marksheet.csv", marksheet_csv(truth, exs), base=TR)
    w("notes/board_circular_2026-01.txt", """State Board of Skill Training (fictional), circular PLC/2026/03, 5 Jan 2026 (Sushant's copy):
From the February 2026 practical exam, programs must use IEC 61131-3 direct addressing (%IX, %QX, %IW, ...). Programs
using vendor-specific notation (I0.1, Q0.3) are to be treated as not compiling. Centres must train accordingly.
""")
    # B08's alias trainees, as they are now graded
    T["s7"]["B08_alias_now_ce"] = {}
    for roll in T["s3"]["alias_ids"]:
        for exn in ["cane_carrier", "bottle_crate"]:
            p = os.path.join(S, f"batches/2025-B08/{roll}/{exn}.st")
            if os.path.exists(p):
                src = open(p, encoding="utf-8").read()
                m = re.search(r"(?<![%A-Za-z0-9_])[IQ]\d+\.\d+", src)
                if m:
                    T["s7"]["B08_alias_now_ce"][f"{roll}/{exn}"] = list(linecol(src, m.start()))


# ----------------------------------------------------------------------------------------------- s8 scenario v2 (H3)
SCEN_V2 = """Scenario file, version 2 (Board's 2026 practical scheme; my format, Jan 2026)

First line:  ladder-scenario 2
Sections (in this order):
  [io]        logical names:            <Name> = <address>
  [criteria]  weighted groups:          <group> <weight %>      (weights add up to 100)
  [steps]     events and expectations:
              <time> SET <Name or address> <value>
              <time> EXPECT <Name or address> <value> <marks> <group> [+-<n> scans]
Times are in ms or with a unit (1.5s, 250ms). Analog values may carry a unit: 72.5C means 725 tenths on an INT.
"+-<n> scans" passes the EXPECT if the output has the value at any scan from k-n to k+n.
An exercise's score = sum over groups of (marks got in group / marks possible in group * weight), as a mark out of
25 with half marks rounded half up (so 18.25 becomes 18.5, 18.2 becomes 18).
Version 1 files (no first line) keep their old meaning: one group, weight 100, no tolerance, marks out of their own
total; old marksheets must not change. A file whose first line names a version above 2 is refused with its name.
"""

MARKING_2026 = """State Board of Skill Training (fictional), practical assessment, PLC programming module, 2026 scheme.
- Each exercise is scored out of 25 by weighted criteria groups (see scenario v2); half marks allowed.
- Totals may therefore be in halves; percentage = total * 100 / maximum rounded half up to a whole number.
- Grade bands unchanged: A from 75 %, B from 60 %, C from 45 %, F below.
- Exercises from the 2025 scheme (v1 scenarios) are marked as before.
"""

DOSING = """PROGRAM Dosing
(* Chlorine dosing for the municipal sump: pump runs proportional steps on the residual chlorine reading. *)
VAR
    Residual AT %IW3 : INT;    (* tenths of mg/L *)
    Flow     AT %IX7.0 : BOOL;
    DoseHi   AT %QX7.0 : BOOL;
    DoseLo   AT %QX7.1 : BOOL;
    NoFlow   AT %QX7.2 : BOOL;
    T_NoFlow : TON;
END_VAR
DoseHi := Flow AND Residual < 5;
DoseLo := Flow AND Residual >= 5 AND Residual < 10;
T_NoFlow(IN := NOT Flow, PT := T#3S);
NoFlow := T_NoFlow.Q;
END_PROGRAM
"""


def v2_score(e, src, steps, groups):
    """score a program on a v2 step list: steps (t, kind, addr, value, marks, group, tol)"""
    ticks = set()
    for t, kind, a, v, mk, g, tol in steps:
        if kind == "EXPECT":
            for d in range(-tol, tol + 1):
                ticks.add(t // 10 + d)
    tl = [(t, a, v) for t, kind, a, v, *_ in steps if kind == "SET"]
    pous = st.parse(src)
    got = {}

    def cb(k, m):
        if k in ticks:
            got[k] = dict(m.outputs)
    run_ms = max(t for t, *_ in steps) + 100
    trace, m = st.run_timeline(pous, [("Main", 10, 1, e)], tl, run_ms, on_tick=cb)
    have, poss = {}, {}
    for t, kind, a, v, mk, g, tol in steps:
        if kind != "EXPECT":
            continue
        poss[g] = poss.get(g, 0) + mk
        ok = any(val_of(got.get(t // 10 + d, {}).get(a, False)) == v for d in range(-tol, tol + 1))
        if ok:
            have[g] = have.get(g, 0) + mk
    # score out of 25 = sum(have/poss * weight) * 25 / 100, half marks rounded half up
    from fractions import Fraction
    s = sum(Fraction(have.get(g, 0), poss[g]) * groups[g] for g in groups) * 25 / 100
    halves = (s * 2 * 2 + 1) // 2  # round half up of s*2
    return Fraction(int(halves), 2)


def s8(T):
    w("docs/scenario_format_v2.txt", SCEN_V2)
    w("docs/council_marking_2026.txt", MARKING_2026)
    io_ = [("Residual", "%IW3"), ("Flow", "%IX7.0"), ("DoseHi", "%QX7.0"), ("DoseLo", "%QX7.1"), ("NoFlow", "%QX7.2")]
    groups = {"control": 60, "protection": 40}
    rnd = random.Random(20260119)
    steps = [(0, "SET", "%IX7.0", 1, 0, None, 0), (0, "SET", "%IW3", 3, 0, None, 0)]
    vals = [3, 6, 12, 4, 8, 15, 2]
    for i, v in enumerate(vals):
        steps.append((1000 * (i + 1), "SET", "%IW3", v, 0, None, 0))
    steps += [(9000, "SET", "%IX7.0", 0, 0, None, 0), (14000, "SET", "%IX7.0", 1, 0, None, 0)]
    exp = [(500, "%QX7.0", 1, 3, "control", 0), (2500, "%QX7.1", 1, 1, "control", 0), (5500, "%QX7.1", 1, 2, "control", 0), (3500, "%QX7.0", 0, 2, "control", 0),
           (4500, "%QX7.1", 0, 2, "control", 0), (7500, "%QX7.0", 1, 3, "control", 0),
           (12000, "%QX7.2", 1, 4, "protection", 1), (11990, "%QX7.0", 0, 3, "protection", 0),
           (14020, "%QX7.2", 0, 3, "protection", 1)]
    for t, a, v, mk, g, tol in exp:
        steps.append((t, "EXPECT", a, v, mk, g, tol))
    steps.sort(key=lambda s: (s[0], s[1] != "SET"))
    name_of = {a: n for n, a in io_}

    def fmt_t(t):
        return f"{t / 1000:g}s" if t % 1000 == 0 and t else (f"{t}ms" if t else "0")
    lines = ["ladder-scenario 2", "# chlorine dosing, 2026 scheme (S. Kulkarni)", "exercise dosing", "", "[io]"]
    lines += [f"{n} = {a}" for n, a in io_]
    lines += ["", "[criteria]"] + [f"{g} {w_}%" for g, w_ in groups.items()] + ["", "[steps]"]
    for t, kind, a, v, mk, g, tol in steps:
        vv = f"{v / 10:g}mg" if a == "%IW3" else str(v)
        if a == "%IW3":
            vv = str(v)
        if kind == "SET":
            lines.append(f"{fmt_t(t)} SET {name_of[a]} {vv}")
        else:
            lines.append(f"{fmt_t(t)} EXPECT {name_of[a]} {v} {mk} {g}" + (f" +-{tol} scans" if tol else ""))
    w("course/exercises/dosing/scenario.txt", "\n".join(lines) + "\n")
    w("course/exercises/dosing/reference.st", DOSING)
    w("course/exercises/dosing/brief.txt", "Module 4 (2026 scheme), exercise 1: chlorine dosing at the municipal sump.\n"
      "Residual below 0.5 mg/L: dose high; 0.5 to under 1.0: dose low; no flow for 3 s: no-flow alarm, no dosing.\n")
    ref = v2_score("DOSING", DOSING, steps, groups)
    assert ref == 25, ref
    muts = [("hi_threshold", lambda s: s.replace("Residual < 5;", "Residual <= 5;")),
            ("no_flow_check", lambda s: s.replace("DoseHi := Flow AND Residual < 5;", "DoseHi := Residual < 5;")),
            ("noflow_late", lambda s: s.replace("PT := T#3S", "PT := T#3S10MS")),
            ("noflow_long", lambda s: s.replace("PT := T#3S", "PT := T#5S")),
            ("lo_band", lambda s: s.replace("Residual < 10;", "Residual < 8;"))]
    rows = roster("B11", 24, 20260120)
    w("batches/2026-B11/roster.csv", "roll_no,name\n" + "".join(f"{r},{nm}\n" for r, nm in rows))
    truth = []
    for i, (roll, nm) in enumerate(rows):
        r = rnd.random()
        src = re.sub(r"\(\*.*?\*\)\n", "", DOSING, count=1, flags=re.S)
        mname = "correct"
        if i in (4, 9):
            mname = "noflow_late"
            src = dict(muts)["noflow_late"](src)
        elif r > 0.45:
            mname, f = rnd.choice(muts)
            src = f(src)
        w(f"batches/2026-B11/{roll}/dosing.st", src)
        sc = v2_score("DOSING", src, steps, groups)
        truth.append({"roll": roll, "name": nm, "mut": mname, "score": str(sc), "score_float": float(sc)})
    T["s8"] = {"groups": groups, "B11": truth}
    # a v3 file arrived from the board's beta tool
    w("future_scenario_v3.txt", "ladder-scenario 3\nexercise dosing\n[io]\nFlow = %IX7.0\n[steps]\n0 SET Flow 1\n", base=CI)


# ----------------------------------------------------------------------------------------------- s9 explain (H13)
def s9(T):
    # a trainee's star-delta: delta comes on at scan 412 instead of 422 (start at 120 ms; 4 s star, no gap check)
    src = re.sub(r"\(\*.*?\*\)\n", "", STAR_DELTA, count=1, flags=re.S)
    src = src.replace("T_Gap(IN := T_Star.Q, PT := T#100MS);", "T_Gap(IN := T_Star.Q, PT := T#100MS);\nChangeover := T_Star.Q AND NOT T_Gap.Q;", 1)
    src = src.replace("    T_Gap : TON;\n", "    T_Gap : TON;\n    Changeover : BOOL;\n", 1)
    src = src.replace("KM2_Delta := Run AND T_Gap.Q;", "KM2_Delta := Run AND T_Star.Q AND NOT KM3_Star;", 1)
    w("disputes/2026-B10-17/star_delta.st", src)
    tl = [(0, "%IX0.0", 1), (0, "%IX0.2", 1), (120, "%IX0.1", 1), (400, "%IX0.1", 0), (8000, "%IX0.0", 0), (8100, "%IX0.0", 1)]
    w("disputes/2026-B10-17/timeline.txt", timeline_text(tl, "# B10-17's dispute: start at 120 ms, stop at 8 s\n"))
    w("disputes/2026-B10-17/complaint.txt", """From B10-17 (via the batch group chat): "Sir my delta came at 4.12 s, the bench gave me 0 for the
changeover. On my kit it is fine. Why did %QX0.3 go high at scan 412?" They want it in writing for the board's
re-evaluation form: which line set it, and why each thing it depended on had that value.
""")
    pous = st.parse(src)
    m = st.Machine(pous, [("Main", 10, 1, "STARDELTA")])
    ev = {}
    for t, a, v in tl:
        ev.setdefault(t, {})[a] = bool(v) if a[2] == "X" else int(v)
    hist = {}
    for k in range(0, 900):
        m.tick = k
        m.step(ev.get(k * 10, {}))
        inst = m.progs[0][3]
        hist[k] = {"Run": inst.vars["RUN"], "T_Star.Q": inst.vars["T_STAR"].vars["Q"], "KM3_Star": m.outputs.get("%QX0.1"),
                   "KM2_Delta": m.outputs.get("%QX0.3"), "StartPb": m.in_image.get("%IX0.1"),
                   "T_Star.start": inst.vars["T_STAR"].start}
    rise = [k for k in range(1, 900) if hist[k]["KM2_Delta"] and not hist[k - 1]["KM2_Delta"]]
    lines = src.split("\n")
    ln_delta = 1 + next(i for i, l in enumerate(lines) if l.startswith("KM2_Delta :="))
    ln_star = 1 + next(i for i, l in enumerate(lines) if l.startswith("KM3_Star :="))
    ln_run = 1 + next(i for i, l in enumerate(lines) if l.startswith("Run :="))
    ln_tstar = 1 + next(i for i, l in enumerate(lines) if l.startswith("T_Star("))
    star_off = [k for k in range(1, 900) if not hist[k]["KM3_Star"] and hist[k - 1]["KM3_Star"]][0]
    tq = [k for k in range(1, 900) if hist[k]["T_Star.Q"] and not hist[k - 1]["T_Star.Q"]][0]
    run_on = [k for k in range(0, 900) if hist[k]["Run"]][0]
    T["s9"] = {"delta_rise_scans": rise, "line_delta": ln_delta, "line_star": ln_star, "line_run": ln_run,
               "line_tstar": ln_tstar, "star_off_scan": star_off, "tstar_q_scan": tq, "run_on_scan": run_on,
               "start_pressed_scan": 12, "timer_start_scan": hist[412]["T_Star.start"] // 10}
    assert rise[0] == 412 and tq == 412 and run_on == 12, (rise, tq, run_on)


# ----------------------------------------------------------------------------------------------- s10 centres (refactor)
def s10(T):
    kits = {"pune": {}, "nashik": {}, "kolhapur": {}}
    # Nashik's kits: inputs and outputs shifted to byte 1 for module 1
    remap = {"%IX0.0": "%IX1.0", "%IX0.1": "%IX1.1", "%IX0.2": "%IX1.2", "%QX0.0": "%QX1.0", "%QX0.1": "%QX1.1",
             "%QX0.3": "%QX1.2", "%QX0.4": "%QX1.3"}
    names = {"%IX0.0": "StopPb", "%IX0.1": "StartPb", "%IX0.2": "OlHealthy", "%QX0.0": "KM1_Main", "%QX0.1": "KM3_Star",
             "%QX0.3": "KM2_Delta", "%QX0.4": "TripLamp"}
    w("centres/pune.kit", "# Pune (Bhosari) lab 2 kits: logical name = address, star-delta module\n" +
      "".join(f"{names[a]} = {a}\n" for a in names))
    w("centres/nashik.kit", "# Nashik centre kits (wired one byte up; their Q1.2 is the delta contactor)\n" +
      "".join(f"{names[a]} = {remap[a]}\n" for a in names))
    w("centres/kolhapur.kit", "# Kolhapur centre kits: same wiring as Pune\n" + "".join(f"{names[a]} = {a}\n" for a in names))
    w("notes/three_centres.txt", """From January the Board made our centre the lead for the PLC module: Nashik and Kolhapur use our
exercise packs, scenarios and marksheets. Their kits are wired differently (centres/*.kit). Their trainees write
programs for their own kits; the same scenario must grade them, so scenarios speak logical names and each centre has
a kit file. Our own (Pune) results must not change.
""")
    e = EX["star_delta"]
    # a logical-name scenario (v2) for star_delta
    lines = ["ladder-scenario 2", "# star-delta, logical names (S. Kulkarni, Jan 2026)", "exercise star_delta", "", "[criteria]",
             "all 100%", "", "[steps]"]
    rows = [(t, 0, f"{t} SET {names[a]} {v}") for t, a, v in e["timeline"]]
    rows += [(t, 1, f"{t} EXPECT {names[a]} {v} {mk} all") for t, a, v, mk in e["expects4"]]
    lines += [x for _, _, x in sorted(rows, key=lambda r: (r[0], r[1]))]
    w("course_2026/exercises/star_delta/scenario.txt", "\n".join(lines) + "\n")
    w("course_2026/exercises/star_delta/reference.st", STAR_DELTA)
    w("course_2026/exercises/star_delta/brief.txt", "Module 1, exercise 3 (2026 packs, logical names): star-delta starter.\n"
      "Signals by name: StopPb, StartPb, OlHealthy, KM1_Main, KM3_Star, KM2_Delta, TripLamp; each centre's kit file maps them.\n")
    # Nashik batch: programs written for Nashik kits
    rnd = random.Random(20260126)
    rows_ = roster("N01", 12, 20260126)
    w("batches/2026-N01/roster.csv", "roll_no,name\n" + "".join(f"{r},{nm}\n" for r, nm in rows_))
    e_n = dict(e)
    e_n["timeline"] = [(t, remap[a], v) for t, a, v in e["timeline"]]
    e_n["expects4"] = [(t, remap[a], v, mk) for t, a, v, mk in e["expects4"]]
    truth = []
    for roll, nm in rows_:
        kind, src, ce_info, mname = trainee_src(e, rnd)
        if kind == "AB":
            truth.append({"roll": roll, "status": "AB"})
            continue
        for a, b in remap.items():
            src = src.replace(a, b)
        w(f"batches/2026-N01/{roll}/star_delta.st", src)
        if kind == "CE":
            truth.append({"roll": roll, "status": "CE", "line": ce_info[0]})
            continue
        mk, fault, _ = grade(e_n, src)
        truth.append({"roll": roll, "status": "OK", "marks": mk, "mut": mname})
    T["s10"] = {"N01": truth, "remap": remap}


def main():
    for d in (S, CI, TR):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    for e in EX.values():
        finalize_expects(e)
    T = {}
    s1(T)
    s2(T)
    s3(T)
    s4(T)
    s5(T)
    s6(T)
    s7(T)
    s8(T)
    s9(T)
    s10(T)
    T["exercise_max"] = {k: v["max"] for k, v in EX.items()}
    T["expects"] = {k: v["expects4"] for k, v in EX.items()}
    with open(os.path.join(TR, "ladder.json"), "w") as fh:
        json.dump(T, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    main()
