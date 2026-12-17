# Reference adapter for saltmarsh against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx):
    return os.path.join(ctx.src, "build", "saltmarsh")


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_play(ctx, map, maps, seed, keys, tasks, rahui, show):
    scr, sav = os.path.join(ctx.out, "screen.txt"), os.path.join(ctx.out, "a.save")
    cmd = [_exe(ctx), "play", map, "--maps", maps, "--seed", seed, "--keys", keys, "--screen", scr]
    if tasks:
        cmd += ["--tasks", tasks]
    if rahui:
        cmd += ["--rahui", rahui]
    if show == "fish":
        cmd += ["--save", sav]
    r = ctx.run(cmd)
    if r["rc"] != 0:
        return r
    if show == "events":
        r["result"] = "".join(x + "\n" for x in r["out"].splitlines() if x.startswith("task "))
        return r
    if show == "fish":
        r["result"] = "".join(x + "\n" for x in ctx.read(sav).splitlines() if x.startswith("pātiki-caught"))
        return r
    L = ctx.read(scr).split("\n") + [""] * 22
    if show == "screen":
        L = L[:21]
    elif show == "water":
        L = L[:20] + [" | ".join(L[20].split(" | ")[:3])]
    else:
        L = L[20:22]
    r["result"] = "\n".join(L) + "\n"
    return r


def _census(ctx, save, maps):
    r = ctx.run([_exe(ctx), "census", save, "--maps", maps])
    r["result"] = _all(r)
    return r


def act_census(ctx, save, maps):
    return _census(ctx, save, maps)


def act_cut(ctx, map, maps, seed, a, b):
    s1, s2, scr = (os.path.join(ctx.out, x) for x in ("1.save", "2.save", "scr"))
    r = ctx.run([_exe(ctx), "play", map, "--maps", maps, "--seed", seed, "--keys", a, "--save", s1, "--screen", scr])
    if r["rc"] != 0:
        return r
    r = ctx.run([_exe(ctx), "play", "--load", s1, "--maps", maps, "--keys", b, "--save", s2, "--screen", scr])
    return r if r["rc"] != 0 else _census(ctx, s2, maps)


def act_go_on(ctx, save, maps, keys):
    s2, scr = (os.path.join(ctx.out, x) for x in ("2.save", "scr"))
    r = ctx.run([_exe(ctx), "play", "--load", save, "--maps", maps, "--keys", keys, "--save", s2, "--screen", scr])
    return r if r["rc"] != 0 else _census(ctx, s2, maps)


def act_away(ctx, save, maps, days):
    s2 = os.path.join(ctx.out, "2.save")
    r = ctx.run([_exe(ctx), "away", save, "--maps", maps, "--days", days, "--out", s2])
    if r["rc"] != 0:
        return r
    c = _census(ctx, s2, maps)
    c["result"] = r["out"] + c["result"]
    return c


def act_diary(ctx, save, maps, days):
    r = ctx.run([_exe(ctx), "away", save, "--maps", maps, "--days", days, "--diary", "--out", os.path.join(ctx.out, "2.save")])
    r["result"] = "".join(x + "\n" for x in r["out"].splitlines() if x.startswith("day "))
    return r


def act_away_turns(ctx, save, maps, turns, show):
    s2 = os.path.join(ctx.out, "2.save")
    r = ctx.run([_exe(ctx), "away", save, "--maps", maps, "--turns", turns, "--out", s2, "--stats"])
    if r["rc"] != 0:
        return r
    if show == "stats":
        r["result"] = "".join(x + "\n" for x in _all(r).splitlines() if x.startswith("stats:"))
        return r
    return _census(ctx, s2, maps)


def act_broken_kept(ctx, save, maps, keys):
    x = os.path.join(ctx.out, "x.save")
    ctx.run(["cp", save, x])
    r = ctx.run([_exe(ctx), "play", "--load", x, "--maps", maps, "--keys", keys, "--save", x, "--screen", os.path.join(ctx.out, "scr")])
    kept = os.path.isfile(x) and ctx.read(x) == ctx.read(save)
    return {"rc": 0, "out": _all(r), "err": "", "result": "rc=%d kept=%s\n" % (r["rc"], "yes" if kept else "no")}


def act_kill_everywhere(ctx, map, maps, seed, keys, autosave):
    allkeys = "".join(ctx.read(keys).split())
    scr = os.path.join(ctx.out, "scr")

    def play(d, env=None):
        os.makedirs(d, exist_ok=True)
        return ctx.run([_exe(ctx), "play", map, "--maps", maps, "--seed", seed, "--keys", keys, "--autosave", autosave, "--save",
                        os.path.join(d, "a.save"), "--screen", scr, "--stats"], env=env)
    r = play(os.path.join(ctx.out, "ok"))
    if r["rc"] != 0:
        return r
    want = _census(ctx, os.path.join(ctx.out, "ok", "a.save"), maps)["result"]
    m = re.search(r"file_ops=(\d+)", _all(r))
    ops = int(m.group(1)) if m else 0
    need = len(allkeys) // int(autosave)
    died = lost = broken = different = 0
    for k in range(1, ops + 1):
        d = os.path.join(ctx.out, "k%d" % k)
        r = play(d, {"SALTMARSH_KILL_AT": str(k)})
        died += r["rc"] == 75
        said = [int(x) for x in re.findall(r"^saved turn (\d+)", r["out"], re.M)]
        sav, rest = os.path.join(d, "a.save"), os.path.join(d, "rest.txt")
        if not os.path.isfile(sav):
            lost += bool(said)
            continue
        open(rest, "w").write("")
        r = ctx.run([_exe(ctx), "play", "--load", sav, "--maps", maps, "--keys", rest, "--screen", scr])
        m = re.search(r"^loaded turn (\d+)", r["out"], re.M)
        if r["rc"] != 0 or not m:
            broken += 1
            continue
        t = int(m.group(1))
        lost += bool(said) and t < said[-1]
        open(rest, "w").write(allkeys[t:] + "\n")
        r = ctx.run([_exe(ctx), "play", "--load", sav, "--maps", maps, "--keys", rest, "--autosave", autosave, "--save", sav, "--screen", scr])
        different += r["rc"] != 0 or _census(ctx, sav, maps)["result"] != want
    res = "steps=%s died=%s lost=%d broken=%d different=%d\n" % ("ok" if ops >= need else "too few", "ok" if died == ops and ops else "%d of %d" % (died, ops), lost, broken, different)
    return {"rc": 0, "out": "", "err": "", "result": res}


def act_saves(ctx, dir, maps):
    return ctx.run([_exe(ctx), "saves", dir, "--maps", maps])


def act_replay(ctx, log, maps, trace):
    r = ctx.run([_exe(ctx), "replay", log, "--maps", maps, "--trace", trace])
    r["result"] = _all(r)
    return r


def act_builds(ctx, log, maps, trace):
    got = []
    for i, flags in enumerate(("-O0 -funsigned-char", "-O3 -ffast-math -march=native", "-O2 -fsanitize=address,undefined")):
        b = os.path.join(ctx.out, "b%d" % i)
        r = ctx.run(["cmake", "-S", ctx.src, "-B", b, "-DCMAKE_BUILD_TYPE=", "-DCMAKE_CXX_FLAGS=" + flags])
        if r["rc"] == 0:
            r = ctx.run(["cmake", "--build", b, "--target", "saltmarsh"])
        if r["rc"] != 0:
            return r
        got.append(ctx.run([os.path.join(b, "saltmarsh"), "replay", log, "--maps", maps, "--trace", trace]))
        if got[-1]["rc"] != 0:
            return got[-1]
    r = got[0]
    r["result"] = "builds=3 different=%d\n" % sum(x["out"] != r["out"] for x in got) + r["out"]
    return r


def act_record(ctx, map, maps, seed, keys):
    f = os.path.join(ctx.out, "run.log")
    r = ctx.run([_exe(ctx), "play", map, "--maps", maps, "--seed", seed, "--keys", keys, "--record", f, "--screen", os.path.join(ctx.out, "scr")])
    if r["rc"] == 0:
        r["result"] = ctx.read(f)
    return r


def act_new_marshes(ctx, **a):
    files = []
    for s in range(int(a["from"]), int(a["from"]) + int(a["n"])):
        f = os.path.join(ctx.out, "n%d.map" % s)
        r = ctx.run([_exe(ctx), "new", "--seed", str(s), "--size", a["size"], "--out", f])
        if r["rc"] != 0:
            return r
        files.append(f)
    return ctx.run(["python3", a["tool"]] + files)


def act_new_twice(ctx, seed, size):
    a, b, k, scr = (os.path.join(ctx.out, x) for x in ("a.map", "b.map", "k.txt", "scr"))
    for f in (a, b):
        r = ctx.run([_exe(ctx), "new", "--seed", seed, "--size", size, "--out", f])
        if r["rc"] != 0:
            return r
    open(k, "w").write("...\n")
    r = ctx.run([_exe(ctx), "play", "a", "--maps", ctx.out, "--seed", "1", "--keys", k, "--screen", scr])
    if r["rc"] == 0:
        an = any(x.startswith("animals ") for x in ctx.read(a).splitlines())
        r["result"] = "same=%s animals=%s\n%s\n" % ("yes" if ctx.read(a) == ctx.read(b) else "no", "yes" if an else "no", ctx.read(scr).split("\n")[20])
    return r
