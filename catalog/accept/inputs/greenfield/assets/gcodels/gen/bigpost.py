#!/usr/bin/env python3
"""The 200,000-line CAM-posted surfacing program (s5, H18) and its editing transcript.

python3 -I gen/bigpost.py        (from assets/gcodels, after gen/build_all.py; ~20 s)
writes check_inputs/big/O7000.nc (~6 MB), check_inputs/big/s5_big_edits.jsonl (~6 MB),
samples/posted/O7000_excerpt.nc (first 2,000 lines, committed) and truth/s5_big.json.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcode as gc  # noqa: E402
from build_all import Transcript, init, finish, open_doc, SHOP, rules_map, workspace_files_lenient  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 200_000


def program():
    rnd = random.Random(20251201)
    out = ["%", "O7000 (MOLDE TAPA - SUPERFICIE 3D, POST CAM)", "(MAQUINA: VMC-05)", "(GENERADO POR EL POST, NO EDITAR A MANO)",
           "G21 G90 G17 G40 G80", "T12 M06", "G54 G00 X0.0 Y0.0 S9500 M03", "G43 H12 Z50.0"]
    x, y, z = 10.0, 10.0, -1.0
    step = 0
    while len(out) < N - 3:
        step += 1
        x += rnd.choice([0.25, 0.5, 0.75]) * (1 if (step // 400) % 2 == 0 else -1)
        x = min(max(x, 5.0), 990.0)
        if step % 400 == 0:
            y += 0.5
        z = round(-1.0 - 0.8 * ((x / 990.0) ** 2) + rnd.uniform(-0.05, 0.05), 3)
        line = f"G01 X{x:.3f} Y{y:.3f} Z{z:.3f}"
        if step % 997 == 0:
            line += f" F{rnd.choice([1800, 2400, 3000])}.0"
        out.append(line)
    out += ["G00 Z50.0", "M30", "%"]
    return "\n".join(out) + "\n"


def apply(text_lines, li, new_lines, delete):
    return text_lines[:li] + new_lines + text_lines[li + delete:]


def main():
    text = program()
    lines = text.split("\n")
    rnd = random.Random(20251202)
    t = Transcript()
    init(t)
    t.note("initialized", {})
    open_doc(t, "programs/big/O7000.nc", text)
    version = 1
    edits = []
    plan = ["value"] * 12 + ["insert"] * 8 + ["delete"] * 5 + ["while", "end", "goto", "label", "comment"]
    rnd.shuffle(plan)
    while_line = None
    for kind in plan:
        version += 1
        li = rnd.randint(10, len(lines) - 10)
        if kind == "value":
            ln = lines[li]
            new = ln.replace("X", "X1", 1) if rnd.random() < 0.5 else ln.replace("Z-", "Z", 1)
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": len(ln)}}, "text": new}
            lines = apply(lines, li, [new], 1)
        elif kind == "insert":
            new = rnd.choice(["G01 X1200.0", "S14000", "F20000.0", "T45 M06", "G00 Z50.0", "M98 P7777"])
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        elif kind == "delete":
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li + 1, "character": 0}}, "text": ""}
            lines = apply(lines, li, [], 1)
        elif kind == "while":
            li = 20
            new = "WHILE[#1 LT 3]DO1"
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        elif kind == "end":
            li = len(lines) - 6
            new = "END1"
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        elif kind == "goto":
            li = 30
            new = "IF[#1 GT 2]GOTO500"
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        elif kind == "label":
            li = len(lines) - 5
            new = "N500 G00 Z50.0"
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        else:
            new = "(REVISAR ESTA ZONA CON EL CLIENTE"
            ch = {"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": new + "\n"}
            lines = apply(lines, li, [new], 0)
        t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + "programs/big/O7000.nc", "version": version}, "contentChanges": [ch]})
        edits.append(kind)
    finish(t)
    final = "\n".join(lines)
    os.makedirs(os.path.join(ROOT, "check_inputs/big"), exist_ok=True)
    with open(os.path.join(ROOT, "check_inputs/big/O7000.nc"), "w", newline="\n") as fh:
        fh.write(text)
    with open(os.path.join(ROOT, "check_inputs/big/s5_big_edits.jsonl"), "w", newline="\n") as fh:
        fh.write(t.text())
    os.makedirs(os.path.join(ROOT, "samples/posted"), exist_ok=True)
    with open(os.path.join(ROOT, "samples/posted/O7000_excerpt.nc"), "w", newline="\n") as fh:
        fh.write("\n".join(text.split("\n")[:2000]) + "\n")
    rules = rules_map()
    defined = {7000}
    for txt in workspace_files_lenient().values():  # needs samples/ from gen/build_all.py
        defined |= gc.programs_in(txt)
    diags = gc.check(final, rules, defined)
    os.makedirs(os.path.join(ROOT, "truth"), exist_ok=True)
    with open(os.path.join(ROOT, "truth/s5_big.json"), "w") as fh:
        json.dump({"lines_before": len(text.split("\n")) - 1, "changes": len(plan), "edit_kinds": edits,
                   "diags": [list(d) for d in diags], "diag_count": len(diags),
                   "codes": sorted({d[3] for d in diags})}, fh, indent=1)
        fh.write("\n")
    print(len(plan), len(diags), sorted({d[3] for d in diags}))


if __name__ == "__main__":
    main()
