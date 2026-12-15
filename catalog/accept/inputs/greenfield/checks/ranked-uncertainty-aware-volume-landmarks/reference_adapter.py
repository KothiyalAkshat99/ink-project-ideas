# Reference CLI adapter for landreg (ranked-uncertainty-aware-volume-landmarks), written by hand against the PLANNED
# test surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import struct

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j 4"
BIN = [os.path.abspath("build/landreg")]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v) if k != "tfm" else os.path.join(os.getcwd(), str(v))]
    return out


def _show_files(root):
    for d, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            p = os.path.join(d, f)
            if f.endswith(".png"):
                with open(p, "rb") as fh:
                    head = fh.read(24)
                w, h = struct.unpack(">II", head[16:24])
                print(f"{f}: png {w}x{h}")
            elif f.endswith((".tfm", ".csv", ".json", ".md", ".txt")):
                print(f"== {f}")
                with open(p, encoding="utf-8") as fh:
                    print(fh.read())


def act_lr_task(ctx, task, markups=None, header=None, fixed=None, moving=None, model=None, targets=None, pairs=None,
                combined=None, options=None):
    opts = dict(options or {})
    if task == "run_tests":
        return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"])
    if "tfm" in opts:
        opts["tfm"] = os.path.join(ctx.out, opts["tfm"])
    args = BIN + [task]
    if task == "info":
        args += [markups] if markups else []
        args += ["--header", header] if header else []
    elif task == "fit" and combined:
        args += ["--combined", combined]
    elif task in ("fit", "compare", "tre", "export", "preview"):
        args += ["--fixed", fixed, "--moving", moving]
        if header:
            args += ["--header" if task != "preview" else "--volume", header]
        if model:
            args += ["--model", model]
        if targets:
            args += ["--targets", targets]
    elif task == "batch":
        args += [pairs, "--out", os.path.join(ctx.out, "batch")]
    rerun = opts.pop("rerun", False)
    if task in ("export", "preview"):
        args += ["--out", os.path.join(ctx.out, task)]
    r = ctx.run(args + _opts(opts))
    if "tfm" in opts and os.path.exists(opts["tfm"]):
        with open(opts["tfm"], encoding="utf-8") as fh:
            print(fh.read())
    if task in ("export", "preview"):
        _show_files(os.path.join(ctx.out, task))
    if rerun:
        csvs = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ctx.out, "export")) for f in fs if f.endswith(".csv")]
        return ctx.run(BIN + ["fit", "--pairs", sorted(csvs)[0]] + _opts({k: v for k, v in opts.items() if k == "weights"}))
    return r


UNSUPPORTED = {}
