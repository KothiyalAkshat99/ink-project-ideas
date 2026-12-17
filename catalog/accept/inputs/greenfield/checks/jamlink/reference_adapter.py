# Reference adapter for jamlink: a worked example for the check_adapter call, written against Bastien's docs/ (he fixes the command lines and the formats there).
# No build exists yet, so how it is built and where the program ends up is a guess.
import os
import shlex
import zlib

BUILD = "cmake -S . -B build -G Ninja && cmake --build build"
EXE = ["build/jam"]


def _jam(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x == "build/jam" else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _jam(ctx, "--help")


def _copy(ctx, folder):
    d = os.path.join(ctx.out, "in")
    if not os.path.isdir(d):
        ctx.run(["cp", "-r", folder, d])
        ctx.run(["chmod", "-R", "u+w", d])
    return d


def _text(ctx, folder, command):
    return _jam(ctx, *shlex.split(command), cwd=_copy(ctx, folder))


act_who = act_graph = act_lane = act_seats = act_breaths = act_level = act_page = act_compare = act_refuse = _text


def _sound(ctx, folder, command, out, memory=0):
    """runs it and describes the file it has written"""
    d = _copy(ctx, folder)
    r = _jam(ctx, *shlex.split(command), cwd=d)
    if r["rc"] != 0:
        return r
    with open(os.path.join(d, out), "rb") as f:
        b = f.read()
    r["result"] = r["out"] + f"{out}: {len(b)} bytes, {zlib.crc32(b):08x}\n"
    if memory and (r.get("max_rss_mb") or 0) > int(memory):
        r["result"] += f"memory: {r['max_rss_mb']} MB\n"
    return r


act_play = act_send = act_mix = act_rough = act_saved = act_hello = _sound


def act_live(ctx, folder, rec, who, tool):
    d = _copy(ctx, folder)
    r = _jam(ctx, "live", rec, "live.wav", "--who", who, "--log", "live.log", cwd=d)
    return r if r["rc"] else ctx.run(["python3", tool, rec, "live.log", "live.wav", who], cwd=d)


act_live_rough = act_live


def act_looks(ctx, folder, rec, who):
    r = _jam(ctx, "live", rec, "live.wav", "--who", who, "--stats", cwd=_copy(ctx, folder))
    if r["rc"] == 0:
        w = r["err"].strip().splitlines()[-1]
        r["result"] = "most looks: at most 400" if w.startswith("most looks: ") and int(w.split()[-1]) <= 400 else w
    return r


def act_clock(ctx, seed, millionths, wander, seconds, tool):
    t = os.path.join(ctx.out, "evening.times")
    ctx.run(["python3", tool, "make", t, seed, millionths, wander, seconds])
    r = _jam(ctx, "clock", t)
    if r["rc"] != 0:
        return r
    p = os.path.join(ctx.out, "rates.txt")
    with open(p, "w") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, "check", seed, millionths, wander, seconds, p])


def act_no_prophet(ctx, folder, one, other, seconds):
    """two files that are the same up to a second: the rates up to then have to be the same"""
    d = _copy(ctx, folder)
    a, b = (_jam(ctx, "clock", x, cwd=d) for x in (one, other))
    n = int(seconds)
    x, y = (q["out"].split("\n")[:n] for q in (a, b))
    a["result"] = f"the same for {n} seconds" if x == y and len(x) == n else "different: " + next((f"{p} / {q}" for p, q in zip(x, y) if p != q), "too short")
    return a


def act_bend(ctx, seconds, rate, tool):
    i, o = os.path.join(ctx.out, "i.wav"), os.path.join(ctx.out, "o.wav")
    ctx.run(["python3", tool, "make", i, seconds])
    r = _jam(ctx, "bend", i, o, rate)
    return r if r["rc"] else ctx.run(["python3", tool, "check", i, o, rate])


def act_old_friend(ctx, folder, wav, hello, tool):
    """what last year's program hears of what we send to somebody with this hello"""
    d = _copy(ctx, folder)
    r = _jam(ctx, "send", wav, "o.rec", "--who", "3", "--number", "65400", "--to", hello, cwd=d)
    if r["rc"] != 0:
        return r
    t = ctx.run(["python3", tool, "o.rec", "o.wav"], cwd=d)
    with open(os.path.join(d, "o.wav"), "rb") as f:
        t["result"] = r["out"] + t["out"] + f"{zlib.crc32(f.read()):08x}\n"
    return t
