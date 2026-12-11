# Reference CLI adapter for creasecheck, hand-written 2026-12-11 against the idea file's "Test surface"
# (`creasecheck hinges|fold|clash|profile|obj|save|open|range|proof`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import os
import re
import xml.etree.ElementTree as ET

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
EXE = "./build/creasecheck"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _common(dieline, sequence, boards):
    return [dieline, "--seq", sequence, "--boards", boards]


def act_hinges(ctx, dieline):
    return _out(ctx.run([EXE, "hinges", dieline, "--csv"]))


def act_fold_points(ctx, dieline, sequence, points, boards, caliper_um):
    a = [EXE, "fold"] + _common(dieline, sequence, boards) + ["--points", points, "--csv"]
    if caliper_um:
        a += ["--caliper-um", str(caliper_um)]
    return _out(ctx.run(a))


def act_first_clash(ctx, dieline, sequence, boards):
    return _out(ctx.run([EXE, "clash"] + _common(dieline, sequence, boards) + ["--first", "--csv"]))


def act_profile(ctx, dieline, sequence, boards):
    return _out(ctx.run([EXE, "profile"] + _common(dieline, sequence, boards) + ["--csv"]))


def _obj(ctx, dieline, sequence, boards, name):
    out = os.path.join(ctx.out, name)
    r = ctx.run([EXE, "obj"] + _common(dieline, sequence, boards) + ["-o", out])
    return r, out


def act_obj_bbox(ctx, dieline, sequence, boards):
    r, out = _obj(ctx, dieline, sequence, boards, "folded.obj")
    vs = []
    if os.path.exists(out):
        for line in ctx.read(out).splitlines():
            if line.startswith("v "):
                vs.append([float(x) for x in line.split()[1:4]])
    if vs:
        mn = [min(v[i] for v in vs) for i in range(3)]
        mx = [max(v[i] for v in vs) for i in range(3)]
        r["result"] = "min_x,min_y,min_z,max_x,max_y,max_z\n" + ",".join(f"{x:.4f}" for x in mn + mx) + "\n"
    else:
        r["result"] = "min_x,min_y,min_z,max_x,max_y,max_z\n"
    return r


def act_obj_export(ctx, dieline, sequence, boards):
    r, out = _obj(ctx, dieline, sequence, boards, "folded.obj")
    r["result"] = ctx.read(out) if os.path.exists(out) else ""
    return r


def act_save_reopen(ctx, dieline, sequence, boards):
    r1, direct = _obj(ctx, dieline, sequence, boards, "direct.obj")
    proj = os.path.join(ctx.out, "proto.ccproj")
    ctx.run([EXE, "save"] + _common(dieline, sequence, boards) + ["-o", proj])
    again = os.path.join(ctx.out, "reopened.obj")
    r = ctx.run([EXE, "open", proj, "obj", "-o", again])
    same = (os.path.exists(direct) and os.path.exists(again)
            and open(direct, "rb").read() == open(again, "rb").read())
    r["result"] = "same\n" if same else "differs\n"
    return r


def act_pair_status(ctx, dieline, sequence, boards, mill):
    return _out(ctx.run([EXE, "range"] + _common(dieline, sequence, boards) + ["--mill", mill, "--csv"]))


def act_fold_proof(ctx, dieline, sequence, boards):
    d = os.path.join(ctx.out, "proof")
    r = ctx.run([EXE, "proof"] + _common(dieline, sequence, boards) + ["--dir", d])
    files = sorted(os.path.join(dp, fn) for dp, _, fns in os.walk(d) for fn in fns if fn.endswith(".svg")) \
        if os.path.isdir(d) else []
    valid, steps, bars = 0, set(), 0
    for fp in files:
        try:
            root = ET.fromstring(ctx.read(fp))
        except ET.ParseError:
            continue
        valid += 1
        text = " ".join(t for t in root.itertext())
        steps |= {int(m) for m in re.findall(r"(?i)step\s*(\d+)", text)}
        if re.search(r"\d+(\.\d+)?\s*mm", text):
            bars += 1
    r["result"] = (f"files {len(files)}\nvalid {valid}\nsteps {' '.join(str(s) for s in sorted(steps))}\n"
                   f"scalebar {bars}\n")
    return r


def act_run_tests(ctx):
    r = ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
