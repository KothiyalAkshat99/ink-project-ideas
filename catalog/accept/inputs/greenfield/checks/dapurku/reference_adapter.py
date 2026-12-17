# Reference adapter for dapurku: a worked example for the check_adapter call, written against Siti's docs/ (she fixes the command lines there).
# No build exists yet, so how the program is started is a guess.
import os
import shlex

BUILD = ""
EXE = ["node", "src/main.ts"]


def _dk(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x.endswith(".ts") else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-r", folder, d])
    return d


def smoke(ctx):
    return _dk(ctx, "--help")


def _in(ctx, folder, command):
    """in a copy of the folder: the commands one after the other (separated by ;), up to the first refusal; the result is the last one's"""
    d = _copy(ctx, folder)
    r = None
    for c in command.split(";"):
        r = _dk(ctx, *shlex.split(c), cwd=d)
        if r["rc"] != 0:
            break
    return r


act_isi = act_write = act_terbuang = act_bisa = act_masak = act_hampir = act_nilai = act_ukur = act_sisa = act_belanja = act_stalls = act_sms = act_eats = act_gabung = act_dobel = act_periksa = act_geser = act_base = act_beda = act_no_week = _in


def act_log_after(ctx, folder, command, file):
    d = _copy(ctx, folder)
    for c in command.split(";"):
        _dk(ctx, *shlex.split(c), cwd=d)
    return {"rc": 0, "result": ctx.read(os.path.join(d, file)), "out": "", "err": ""}


def act_minggu(ctx, folder, kitchen, first, key, tool, show):
    d = _copy(ctx, folder)
    r = _dk(ctx, "minggu", kitchen, "--dari", first, "--stats", cwd=d)
    if show == "tried":
        r["result"] = r["err"].strip().splitlines()[-1] if r["err"].strip() else ""
        return r
    p = os.path.join(ctx.out, "printed.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    t = ctx.run(["python3", tool, p, os.path.join(d, kitchen), first, key])
    t["err"] = r["err"]
    return t


act_puasa = act_fixed = act_minggu
