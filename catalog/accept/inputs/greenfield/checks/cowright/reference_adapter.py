# Reference adapter for cowright: a worked example for the check_adapter call, written against Eilidh's docs/ (she fixes the command lines there).
# No build exists yet, so how the program is started is a guess.
import os
import shlex
import shutil
import zlib

BUILD = ""
EXE = ["node", "src/main.ts"]


def _cw(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x.endswith(".ts") else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _cw(ctx, "--help")


def _scene(ctx, folder, scenes, scene, tools):
    """plays a scene in a copy of the folder: several people, each with a folder of their own"""
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-r", folder, d])
    ctx.run(["chmod", "-R", "u+w", d])
    out = []
    with open(os.path.join(scenes, scene + ".scene"), encoding="utf-8") as f:
        steps = [l.rstrip("\n") for l in f if l.strip()]
    for l in steps:
        w, _, rest = l.partition(" ")
        a = shlex.split(rest)
        if w in ("=", ".", "err", "sum"):
            r = _cw(ctx, *a, cwd=d)
            end = f"(exit {r['rc']})\n" if r["rc"] else ""
            if w == "=":
                out.append(f"$ {rest}\n{r['out']}{end}")
            elif w == "err":
                out.append(f"$ {rest}\n{r['out']}{r['err']}{end}")
            elif w == "sum":
                out.append(f"$ {rest}\n{r['out'].count(chr(10))} lines, {zlib.crc32(r['out'].encode()):08x}\n{end}")
            elif r["rc"]:
                out.append(f"$ {rest}\n{end}")
        elif w == "same":
            x = [_cw(ctx, "show", q, cwd=d) for q in a]
            out.append(" ".join(a) + (": the same play\n" if not any(q["rc"] for q in x) and len({q["out"] for q in x}) == 1 else ": NOT the same play\n"))
        elif w == "tool":
            # the play worked out from the log or the pack, against what `show` says
            p = os.path.join(ctx.out, "shown.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write(_cw(ctx, "show", a[1], cwd=d)["out"])
            r = ctx.run(["python3", os.path.join(tools, "playcheck.py"), os.path.join(d, a[0]), p])
            out.append(f"{a[0]}: {r['out']}{r['err'][-200:]}")
        elif w == "size":
            n = sum(os.path.getsize(os.path.join(p, q)) for p, _, fs in os.walk(os.path.join(d, a[0])) for q in fs)
            out.append(f"{a[0]}: " + (f"at most {a[1]} bytes\n" if n <= int(a[1]) else f"{n} bytes, more than {a[1]}\n"))
        elif w == "cp":
            x, y = (os.path.join(d, q) for q in a)
            shutil.copytree(x, y) if os.path.isdir(x) else shutil.copyfile(x, y)
        elif w == "there":
            out.append(f"{a[0]}: " + ("there\n" if os.path.exists(os.path.join(d, a[0])) else "not there\n"))
        elif w == "short":
            # the last N bytes of a file are lost
            with open(os.path.join(d, a[0]), "r+b") as f:
                f.truncate(os.path.getsize(os.path.join(d, a[0])) - int(a[1]))
    return {"rc": 0, "result": "".join(out), "out": "".join(out), "err": ""}


act_write = act_order = act_read = act_part = act_cast = act_join = act_both = act_choose = act_lock = act_waiting = act_undo = act_redo = act_suggest = act_decide = act_old = act_history = act_rename = act_mentions = act_tidy = act_packs = act_broken = act_rescue = _scene
