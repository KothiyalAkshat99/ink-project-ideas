# Reference adapter for bao against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import re
import shutil

BUILD = "go build -o bao ."


def _cmd(ctx):
    return [os.path.join(ctx.src, "bao")]


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _tidy(t):
    return "\n".join(x.rstrip() for x in t.rstrip().split("\n")) + "\n"


def smoke(ctx):
    return ctx.run(_cmd(ctx) + ["--help"])


def _bao(ctx, *args, ok=(0,), env=None):
    r = ctx.run(_cmd(ctx) + [str(a) for a in args], env=env or {})
    r["result"] = _tidy(r["out"])
    if r["rc"] in ok:
        r["rc"] = 0
    return r


def act_play(ctx, game, moves):
    return _bao(ctx, "play", *([game] if game else []), "--moves", moves, ok=(0, 1))


def act_play_new(ctx, folder, game, moves):
    return _bao(ctx, "play", os.path.join(folder, game), "--games", folder, "--moves", moves)


def act_bad_game(ctx, game, moves):
    r = ctx.run(_cmd(ctx) + ["play", game, "--moves", moves])
    m = re.search(r"line \d+:", r["err"])
    return {"rc": 0, "out": r["out"], "err": r["err"], "result": "%s\nexit %d\n" % (m.group(0) if m else "no line", r["rc"])}


def act_moves_at(ctx, game, p1, p2, p3):
    out = ""
    for p in (p1, p2, p3):
        r = _bao(ctx, "moves", game, p)
        if r["rc"]:
            return r
        out += " ".join(r["out"].split()) + "\n"
    r["result"] = out
    return r


def act_tell(ctx, game, position, move):
    return _bao(ctx, "tell", game, position, move)


def act_save_and_replay(ctx, games, game, moves, at):
    f = os.path.join(ctx.out, "g.rec")
    r = _bao(ctx, "play", os.path.join(games, game), "--games", games, "--moves", moves, "--save", f, "--south", "Neema", "--north", "Juma")
    if r["rc"]:
        return r
    who = [x for x in ctx.read(f).split("\n") if re.match(r"(south|north) ", x)]
    a, b = _bao(ctx, "replay", f, "--games", games), _bao(ctx, "replay", f, "--games", games, "--at", at)
    if a["rc"] or b["rc"]:
        return a if a["rc"] else b
    a["result"] = "\n".join(who) + "\n" + a["result"] + b["result"]
    return a


def act_think(ctx, game, depth, workers, all, p1, p2):
    out = ""
    for p in (p1, p2):
        if p:
            r = _bao(ctx, "think", game, p, "--depth", depth, *(["--workers", workers] if workers else []), *(["--all"] if all == "yes" else []))
            if r["rc"]:
                return r
            out += r["result"]
    r["result"] = out
    return r


def act_think_many(ctx, folder, games, more, truth, workers, rounds):
    P = sorted((f for f in os.listdir(folder) if f.endswith(".pos")), key=lambda f: int(re.search(r"tie(\d+)", f).group(1)))
    T = [x.split(" ", 2) for x in ctx.read(truth).split("\n") if x]
    bad, n = [], 0
    for f, (g, d, want) in zip(P, T):
        gf = os.path.join(games, g + ".game")
        gf = gf if os.path.exists(gf) else os.path.join(more, g + ".game")
        for i in range(int(rounds)):
            r = _bao(ctx, "think", gf, os.path.join(folder, f), "--depth", d, "--workers", workers, env={"GOMAXPROCS": ("8", "2", "1")[i % 3]})
            if r["rc"]:
                return r
            got = " ".join(r["out"].split())
            if got != want:
                bad.append("%s: %s, not %s" % (f, got, want))
                break
        n += 1
    return {"rc": 0, "out": "", "err": "", "result": "positions=%d wrong=%d\n" % (n, len(bad)) + "".join(x + "\n" for x in bad[:5])}


def act_think_stats(ctx, game, position, depth, workers):
    r = _bao(ctx, "think", game, position, "--depth", depth, "--workers", workers, "--stats")
    m = re.search(r"moves=(\d+)", r["err"])
    r["result"] = (m.group(1) if m else "none") + "\n"
    return r


def act_computer(ctx, game, south, north, depth, level, moves):
    o = []
    for k, v in (("--south", south), ("--north", north), ("--level", level), ("--moves", moves)):
        o += [k, v] if v else []
    return _bao(ctx, "play", game, "--depth", depth, *o, ok=(0,))


def act_table(ctx, game, seeds, positions, show):
    f = os.path.join(ctx.out, "t.tab")
    r = _bao(ctx, "table", game, "--seeds", seeds, "--out", f, "--stats")
    if r["rc"]:
        return r
    if show in ("moves", "looks"):
        m = re.search(show + r"=(\d+)", r["err"])
        r["result"] = (m.group(1) if m else "none") + "\n"
        return r
    if show == "batch":
        return _bao(ctx, "value", game, positions, "--table", f)
    out = ""
    for i, b in enumerate(ctx.read(positions).split("---\n")):
        p = os.path.join(ctx.out, "p.pos")
        open(p, "w").write(b)
        r = _bao(ctx, "value", game, p, "--table", f)
        if r["rc"]:
            return r
        out += r["result"]
    r["result"] = out
    return r


def act_table_refused(ctx, game):
    r = ctx.run(_cmd(ctx) + ["table", game, "--seeds", "3", "--out", os.path.join(ctx.out, "t.tab")])
    return {"rc": 0, "out": r["out"], "err": r["err"], "result": "exit %d\n" % r["rc"]}


def act_cut(ctx, game, moves, tool):
    w = os.path.join(ctx.out, "w")
    os.mkdir(w)
    return ctx.run(["python3", tool, game, moves, w, "--"] + _cmd(ctx))


def act_replay(ctx, record, games):
    return _bao(ctx, "replay", record, "--games", games)


def act_convert(ctx, record, games):
    f = os.path.join(ctx.out, "new.rec")
    r = _bao(ctx, "convert", record, "--games", games, "--out", f, ok=(0, 1))
    r["result"] += "file %s\n" % ("yes" if os.path.exists(f) else "no") + ("".join(x + "\n" for x in ctx.read(f).split("\n") if x.startswith("edition")) if os.path.exists(f) else "")
    return r


def act_go_on(ctx, record, games, game, moves):
    f = os.path.join(ctx.out, "copy.rec")
    shutil.copy(record, f)
    return _bao(ctx, "play", os.path.join(games, game), "--save", f, "--games", games, "--moves", moves)


def act_old_table(ctx, old, new, position):
    f = os.path.join(ctx.out, "t.tab")
    r = _bao(ctx, "table", old, "--seeds", "3", "--out", f)
    if r["rc"]:
        return r
    r = ctx.run(_cmd(ctx) + ["value", new, position, "--table", f])
    return {"rc": 0, "out": r["out"], "err": r["err"], "result": "exit %d\n" % r["rc"]}


def act_review(ctx, record, games, depth, worst, puzzles):
    return _bao(ctx, "review", record, "--games", games, "--depth", depth, *(["--worst", worst] if worst else []), *(["--puzzles", puzzles] if puzzles else []))
