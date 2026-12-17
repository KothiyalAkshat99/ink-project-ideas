# Reference adapter for trucodeck against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os

BUILD = "cargo build --release --offline"


def _exe(ctx):
    return os.path.join(ctx.src, "target", "release", "trucodeck")


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _replay(ctx, path):
    r = ctx.run([_exe(ctx), "replay", path])
    r["result"] = _all(r)
    return r


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_hand(ctx, deals, n, script, rival, show):
    out = os.path.join(ctx.out, "acta.txt")
    cmd = [_exe(ctx), "hand", deals, n, "--script", script, "--acta", out]
    if rival:
        cmd += ["--rival", rival]
    r = ctx.run(cmd)
    if show == "all":
        r["result"] = _all(r)
    elif r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_replay(ctx, file):
    return _replay(ctx, file)


def act_match(ctx, seed, to, opts, rival, script, script2, dichos, show):
    out = os.path.join(ctx.out, "m.truco")
    cmd = [_exe(ctx), "match", "--seed", seed, "--to", to, "--script", script, "--save", out] + opts.split()
    if rival:
        cmd += ["--rival", rival]
    if dichos:
        cmd += ["--dichos", dichos]
    r = ctx.run(cmd)
    if r["rc"] != 0:
        return r
    if show == "dichos":
        r["result"] = "".join(x + "\n" for x in r["out"].splitlines() if " dice: " in x)
        return r
    if script2:
        out2 = os.path.join(ctx.out, "m2.truco")
        r = ctx.run([_exe(ctx), "match", "--resume", out, "--script", script2, "--save", out2])
        if r["rc"] != 0:
            return r
        out = out2
    return _replay(ctx, out)


def act_resume(ctx, file, script):
    out = os.path.join(ctx.out, "m.truco")
    r = ctx.run([_exe(ctx), "match", "--resume", file, "--script", script, "--save", out])
    return r if r["rc"] != 0 else _replay(ctx, out)


def _view(ctx, file, seat, k):
    return ctx.run([_exe(ctx), "view", file, "--seat", seat, "--at", str(k)])


def act_view(ctx, file, seat, at):
    return _view(ctx, file, seat, at)


def act_views(ctx, file, seat, n):
    txt = ""
    for k in range(1, int(n) + 1):
        r = _view(ctx, file, seat, k)
        if r["rc"] != 0:
            return r
        txt += r["out"].rstrip("\n") + "\n\n"
    r["result"] = txt
    return r


def act_view_twins(ctx, a, b, seat, n):
    bad = 0
    for k in range(1, int(n) + 1):
        x, y = _view(ctx, a, seat, k), _view(ctx, b, seat, k)
        bad += x["rc"] != 0 or y["rc"] != 0 or not x["out"].strip() or x["out"] != y["out"]
    return {"rc": 0, "out": "", "err": "", "result": "jugadas=%s distintas=%d\n" % (n, bad)}


def act_machine_twins(ctx, deals, pairs, script, rival):
    same_in = same_play = empty = 0
    for p in range(int(pairs)):
        got = []
        for n in (2 * p + 1, 2 * p + 2):
            d = os.path.join(ctx.out, "ai%d" % n)
            acta = os.path.join(ctx.out, "acta%d.txt" % n)
            cmd = [_exe(ctx), "hand", deals, str(n), "--script", script, "--dump-ai", d, "--acta", acta]
            if rival:
                cmd += ["--rival", rival]
            r = ctx.run(cmd)
            names = sorted(os.listdir(d)) if os.path.isdir(d) else []
            texts = [ctx.read(os.path.join(d, x)) for x in names]
            said = [x for x in (ctx.read(acta) if os.path.isfile(acta) else r["out"]).splitlines() if x.startswith("J2: ")]
            got.append((names, texts, said))
        same_in += got[0][:2] == got[1][:2]
        same_play += got[0][2] == got[1][2]
        empty += not got[0][1]
    return {"rc": 0, "out": "", "err": "", "result": "pares=%s entradas=%d jugadas=%d vacias=%d\n" % (pairs, same_in, same_play, empty)}


def act_screens(ctx, seed, script, tool):
    out = os.path.join(ctx.out, "screens.txt")
    r = ctx.run([_exe(ctx), "match", "--dos", "--seed", seed, "--script", script, "--screens", out, "--save", os.path.join(ctx.out, "m.truco")])
    return r if r["rc"] != 0 else ctx.run(["python3", tool, "pantallas", out])


def act_arena(ctx, a, b, n, seed):
    return ctx.run([_exe(ctx), "arena", a, b, "--matches", n, "--seed", seed])


def act_arena_judged(ctx, a, b, n, seed, meta, tool):
    d = os.path.join(ctx.out, "arena")
    r = ctx.run([_exe(ctx), "arena", a, b, "--matches", n, "--seed", seed, "--to", "15", "--save", d, "--stats"])
    if r["rc"] != 0:
        return r
    j = ctx.run(["python3", tool, "arena", d, a, b, n, seed, "15", meta])
    m = ctx.run(["python3", tool, "mentiras", d, a, "8", "40"])
    j["result"] = j["out"] + m["out"] + "".join(x + "\n" for x in _all(r).splitlines() if x.startswith("stats:"))
    return j


def act_repaso(ctx, file):
    return ctx.run([_exe(ctx), "repaso", file])


def act_revancha(ctx, file, script):
    out = os.path.join(ctx.out, "m.truco")
    r = ctx.run([_exe(ctx), "match", "--revancha", file, "--script", script, "--save", out])
    return r if r["rc"] != 0 else _replay(ctx, out)


def act_campeonato(ctx, file, hasta, dir, final):
    cmd = [_exe(ctx), "campeonato", file]
    if hasta:
        cmd += ["--hasta", hasta]
    if dir:
        d = os.path.join(ctx.out, "fechas")
        ctx.run(["cp", "-r", dir, d])
        cmd += ["--dir", d]
    if final == "yes":
        cmd.append("--final")
    return ctx.run(cmd)
