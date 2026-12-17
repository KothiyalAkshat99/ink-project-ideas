# Reference adapter for driftcart against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx):
    return os.path.join(ctx.src, "build", "driftcart")


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _run(ctx, *a, **k):
    """what is printed; with a refusal also what it says on stderr"""
    r = ctx.run([_exe(ctx)] + [str(x) for x in a], **k)
    r["result"] = r["out"] if r["rc"] == 0 else _all(r)
    return r


def _line(text):
    return {"rc": 0, "out": text, "err": "", "result": text.rstrip("\n") + "\n"}


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_screen(ctx, track, keys, at):
    return _run(ctx, "drive", track, "--keys", keys, *(["--at", at] if at != "" else []))


def act_window(ctx, track, keys, at, tool):
    r = act_screen(ctx, track, keys, at)
    if r["rc"]:
        return r
    f = os.path.join(ctx.out, "s.txt")
    open(f, "w").write(r["out"])
    return ctx.run(["python3", tool, "view", track, f])


def act_about_there(ctx, track, keys, at, tool, tol, want, want2):
    r = act_screen(ctx, track, keys, at)
    if r["rc"]:
        return r
    f = os.path.join(ctx.out, "s.txt")
    open(f, "w").write(r["out"])
    return ctx.run(["python3", tool, "screen", str(tol), f, want, want2])


def act_film(ctx, track, keys, every):
    r = _run(ctx, "drive", track, "--keys", keys, "--film", every)
    if r["rc"]:
        return r
    S = [x.split("\n") for x in r["out"].rstrip("\n").split("\n----\n")]
    return _line("screens=%d lines=%s times=%s" % (len(S), ",".join(sorted({str(len(x)) for x in S})), ",".join((x[-1].split(" | ") + [""] * 4)[3] for x in S)))


def act_trial(ctx, track, keys, against, physics):
    return _run(ctx, "trial", track, "--keys", keys, *(["--against", against] if against else []), *(["--physics", physics] if physics else []))


def act_about_trial(ctx, track, keys, against, tool, tol, want, want2):
    r = act_trial(ctx, track, keys, against, "")
    if r["rc"]:
        return r
    f = os.path.join(ctx.out, "s.txt")
    open(f, "w").write(r["out"])
    return ctx.run(["python3", tool, "times", str(tol), f, want, want2])


def act_keep_ghost(ctx, track, keys, name, tools, show):
    f = os.path.join(ctx.out, "a.ghost")
    r = _run(ctx, "trial", track, "--keys", keys, "--ghost-out", f, "--name", name)
    if r["rc"]:
        return r
    if show == "judge":
        return ctx.run(["python3", os.path.join(tools, "judge.py"), "ghost", track, f, keys, name])
    r = _run(ctx, "ghost", track, f)
    r["result"] = re.sub(r"\d+:\d\d\.\d\d \(\d+\)", "#", r["result"])
    return r


def act_ghost(ctx, track, ghost):
    return _run(ctx, "ghost", track, ghost)


def act_race(ctx, track, keys, seed, more):
    return _run(ctx, "race", track, "--keys", keys, "--seed", seed, *more.split())


def act_state_file(ctx, track, keys):
    f = os.path.join(ctx.out, "state.txt")
    r = _run(ctx, "race", track, "--keys", keys, "--state", f)
    if r["rc"]:
        return r
    t = _run(ctx, "race", track, "--keys", keys, "--trace", 1)
    last = "tick " + t["out"].split("\ntick ")[-1].split("\n1. ")[0].strip()
    return _line("rest=" + ("yes" if ctx.read(f).strip() == last else "no"))


def act_builds(ctx, track, keys):
    got = []
    for i, flags in enumerate(("-O0 -funsigned-char", "-O3 -ffast-math -march=native", "-O2 -fsanitize=address,undefined")):
        b = os.path.join(ctx.out, "b%d" % i)
        r = ctx.run(["cmake", "-S", ctx.src, "-B", b, "-DCMAKE_BUILD_TYPE=", "-DCMAKE_CXX_FLAGS=" + flags])
        if r["rc"] == 0:
            r = ctx.run(["cmake", "--build", b, "--target", "driftcart"])
        if r["rc"] != 0:
            return r
        got.append(ctx.run([os.path.join(b, "driftcart"), "race", track, "--keys", keys, "--trace", "100"]))
        if got[-1]["rc"] != 0:
            return got[-1]
    r = got[0]
    r["result"] = "builds=3 different=%d\n" % sum(x["out"] != r["out"] for x in got) + r["out"]
    return r


def act_where(ctx, a, b):
    return _run(ctx, "where", a, b)


def act_record(ctx, track, keys, at, tools):
    f = os.path.join(ctx.out, "r.keys")
    r = _run(ctx, "drive", track, "--keys", keys, "--at", at, "--record", f)
    return r if r["rc"] else ctx.run(["python3", os.path.join(tools, "judge.py"), "record", f, keys, at])


def act_log_again(ctx, track, keys, seed, names, wait):
    f = os.path.join(ctx.out, "a.log")
    r = _run(ctx, "race", track, "--keys", keys, "--seed", seed, "--name", names, "--log", f, *(["--wait", wait] if wait else []))
    if r["rc"]:
        return r
    q = _run(ctx, "replay", track, f)
    if q["rc"]:
        return q
    L = q["out"].rstrip("\n").split("\n")
    return _line("same=%s\n%s" % ("yes" if "\n".join(L[:-1]) == r["out"].rstrip("\n") else "no", L[-1]))


def act_replay(ctx, track, log):
    return _run(ctx, "replay", track, log)


def act_cup(ctx, logs, best):
    return _run(ctx, "cup", *(["--best", best] if best else []), *logs.split(","))


def act_net(ctx, track, keys, seed, link, ticks, lead, show):
    more = (["--lead", lead] if lead else []) + {"seen": ["--trace", "45"], "events": ["--events"], "ticks": ["--stats"], "most": ["--stats"]}.get(show, [])
    r = _run(ctx, "net", track, "--keys", keys, "--seed", seed, "--link", link, "--ticks", ticks, *more)
    if r["rc"]:
        return r
    if show in ("ticks", "most"):
        m = re.search(show + r"=(\d+)", r["err"].strip().split("\n")[-1])
        r["result"] = (m.group(1) if m else "no stats") + "\n"
    elif show == "seen":
        r["result"] = "".join(x + "\n" for x in r["out"].split("\n") if x.startswith("frame "))
    elif show == "events":
        r["result"] = "".join(x + "\n" for x in r["out"].split("\n") if x[:1].isdigit())
    return r


def act_ten_minutes(ctx, track, keys, tools):
    link, K = os.path.join(ctx.out, "long.link"), []
    r = ctx.run(["python3", os.path.join(tools, "links.py"), "8", "4", "36000", "5", "3", "0.1", link])
    if r["rc"]:
        return r
    for i, k in enumerate(keys.split(",")):
        f = os.path.join(ctx.out, "%d.keys" % i)
        open(f, "w").write((ctx.read(k).rstrip("\n") + "\n") * 18)
        K.append(f)
    r = _run(ctx, "net", track, "--keys", ",".join(K), "--seed", "8", "--link", link, "--ticks", "36000")
    if r["rc"]:
        return r
    P = [x.split("\n", 1)[1] for x in ("\n" + r["out"]).split("\nplayer ")[1:]]
    r["result"] = "players=%d same=%s\n" % (len(P), "yes" if len({x.strip() for x in P}) == 1 and P[0].startswith("tick 36000 ") else "no")
    return r


def act_bad_net(ctx, players, frames, delay, jitter, loss, seed, tools):
    F = [os.path.join(ctx.out, x) for x in ("a.link", "b.link")]
    for f in F:
        r = _run(ctx, "badnet", "--players", players, "--frames", frames, "--delay", delay, "--jitter", jitter, "--loss", loss, "--seed", seed, "--out", f)
        if r["rc"]:
            return r
    r = ctx.run(["python3", os.path.join(tools, "judge.py"), "net", F[0], players, frames, delay, jitter, loss])
    r["result"] = r["out"].strip() + " again=%s\n" % ("same" if ctx.read(F[0]) == ctx.read(F[1]) else "other")
    return r


def act_bots(ctx, track, levels, most, tools):
    F = []
    for l in levels.split(","):
        F.append(os.path.join(ctx.out, l + ".ghost"))
        r = _run(ctx, "bot", track, "--level", l, "--ghost-out", F[-1])
        if r["rc"]:
            return r
    return ctx.run(["python3", os.path.join(tools, "judge.py"), "bots", track, most] + F)


def act_bot_race(ctx, track, keys, bots, seed, tools):
    F, O = [os.path.join(ctx.out, x) for x in ("a.log", "b.log")], []
    for f in F:
        r = _run(ctx, "race", track, *(["--keys", keys] if keys else []), "--bots", bots, "--seed", seed, "--log", f)
        if r["rc"]:
            return r
        O.append(r["out"])
    o = os.path.join(ctx.out, "o.txt")
    open(o, "w").write(O[0])
    r = ctx.run(["python3", os.path.join(tools, "judge.py"), "race", track, F[0], o])
    r["result"] = r["out"].strip() + " again=%s\n" % ("same" if O[0] == O[1] and ctx.read(F[0]) == ctx.read(F[1]) else "other")
    return r


def act_what_is_written(ctx, track, keys, physics):
    g, l = (os.path.join(ctx.out, x) for x in ("a.ghost", "a.log"))
    more = ["--physics", physics] if physics else []
    for a in (["trial", track, "--keys", keys, "--ghost-out", g], ["race", track, "--keys", keys, "--log", l]):
        r = _run(ctx, *a, *more)
        if r["rc"]:
            return r
    return _line("\n".join(x for f in (g, l) for x in ctx.read(f).split("\n") if x.startswith("physics")))


def act_check(ctx, track):
    return _run(ctx, "check", track)


def act_refused(ctx, command, track, file):
    r = ctx.run([_exe(ctx)] + [x.replace("{track}", track).replace("{file}", file) for x in command.split()])
    E = [x for x in r["err"].split("\n") if x.strip()]
    r["result"] = "rc=%d lines=%d\n%s\n" % (r["rc"], len(E), "\n".join(E))
    if r["rc"] == 2:
        r["rc"] = 0
    return r
