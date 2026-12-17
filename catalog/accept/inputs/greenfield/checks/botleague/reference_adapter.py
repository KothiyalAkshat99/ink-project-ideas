# Reference adapter for botleague, written against the commands the person names in his docs. It was run against the
# reference league (gen/refleague.py); a real build may put its program elsewhere.
import os

BUILD = "go build -o botleague ."


def _exe(ctx):
    return os.path.join(ctx.src, "botleague")


def _tool(ctx, tool, words):
    return ctx.run(["python3", tool] + words)


def _put(ctx, bots, bad="", season="", cup="", cup_season=""):
    # a club folder of its own: bots/, seasons/NAME, cups/NAME
    for d in ("bots", "seasons", "cups"):
        ctx.run(["mkdir", "-p", os.path.join(ctx.out, d)])
    for b in (bots, bad):
        if b:
            ctx.run(["cp", "-r", b + "/.", os.path.join(ctx.out, "bots")])
    if season:
        ctx.run(["cp", "-r", season, os.path.join(ctx.out, "seasons")])
    if cup:
        ctx.run(["cp", "-r", cup, os.path.join(ctx.out, "cups")])
        ctx.run(["cp", "-r", cup_season, os.path.join(ctx.out, "seasons", "spring-2026")])
    return os.path.join(ctx.out, "seasons", os.path.basename(season)) if season else ""


def _show(ctx, r, d, show, tool):
    if show == "all":
        r["result"] = r["out"] + r["err"]
    if show == "all" or r["rc"] != 0:
        return r
    if show == "results":
        r["result"] = ctx.read(os.path.join(d, "results.csv"))
        return r
    if show == "season":
        r["result"] = ctx.read(os.path.join(d, "season.txt"))
        return r
    if show == "table":
        return ctx.run([_exe(ctx), "table", d])
    return _tool(ctx, tool, [show, d])


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_play(ctx, bots, first, second, seed, tool, show):
    _put(ctx, bots)
    g = os.path.join(ctx.out, "game.txt")
    r = ctx.run([_exe(ctx), "play", os.path.join(ctx.out, "bots", first), os.path.join(ctx.out, "bots", second), "--seed", seed, "--out", g])
    if r["rc"] != 0:
        return r
    if show == "referee":
        return _tool(ctx, tool, ["game", g])
    r["result"] = ctx.read(g)
    return r


def act_play_human(ctx, bots, second, seed, lines):
    _put(ctx, bots)
    g = os.path.join(ctx.out, "game.txt")
    r = ctx.run([_exe(ctx), "play", "human", os.path.join(ctx.out, "bots", second), "--seed", seed, "--out", g], stdin=ctx.read(lines))
    if r["rc"] == 0:
        r["result"] = ctx.read(g)
    return r


def act_board(ctx, game, options):
    return ctx.run([_exe(ctx), "board", game] + options.split())


def act_season(ctx, bots, bad, season, options, show, tool):
    d = _put(ctx, bots, bad, season)
    r = ctx.run([_exe(ctx), "run", d] + options.split())
    return _show(ctx, r, d, show, tool)


def act_season_cut(ctx, bots, season, stops, options, show, tool):
    d = _put(ctx, bots, "", season)
    for k in stops.split(","):
        r = ctx.run([_exe(ctx), "run", d] + options.split(), env={"BOTLEAGUE_STOP_AFTER": k})
        if r["rc"] != 75:
            r["result"] = r["err"]
            return r
    r = ctx.run([_exe(ctx), "run", d] + options.split())
    return _show(ctx, r, d, show, tool)


def act_bots_untouched(ctx, bots, season, options, tool):
    d = _put(ctx, bots, "", season)
    r = ctx.run([_exe(ctx), "run", d] + options.split())
    if r["rc"] != 0:
        return r
    return _tool(ctx, tool, ["folders", bots, os.path.join(ctx.out, "bots")])


def act_leftovers(ctx, bots, bad, season, mark, tool):
    d = _put(ctx, bots, bad, season)
    return _tool(ctx, tool, ["leftovers", mark, _exe(ctx), "run", d])


def act_table(ctx, bots, season):
    return ctx.run([_exe(ctx), "table", _put(ctx, bots, "", season)])


def act_why(ctx, bots, season, pair):
    return ctx.run([_exe(ctx), "why", _put(ctx, bots, "", season)] + ctx.read(pair).split())


def act_cup(ctx, bots, cup, seeding):
    _put(ctx, bots, "", "", cup, seeding)
    return ctx.run([_exe(ctx), "cup", os.path.join(ctx.out, "cups", os.path.basename(cup))])


def act_ratings(ctx, files):
    r = ctx.run([_exe(ctx), "ratings"] + files.split())
    if r["rc"] != 0:
        r["result"] = r["out"] + r["err"]
    return r


def act_replace(ctx, bots, season, bot, folder, leg, then_run, show, tool):
    d = _put(ctx, bots, "", season)
    r = ctx.run([_exe(ctx), "run", d])
    if r["rc"] != 0:
        return r
    r = ctx.run([_exe(ctx), "replace", d, bot, "../../bots/" + folder, "--from-leg", leg])
    if show == "all" or r["rc"] != 0:
        r["result"] = r["out"] + r["err"]
        return r
    if then_run == "yes":
        r = ctx.run([_exe(ctx), "run", d])
    if show == "left":
        return ctx.run(["ls", os.path.join(d, "games")], env={"LC_ALL": "C"})
    return _show(ctx, r, d, show, tool)


def act_withdraw(ctx, bots, season, bot):
    d = _put(ctx, bots, "", season)
    r = ctx.run([_exe(ctx), "withdraw", d, bot])
    if r["rc"] != 0:
        return r
    return ctx.run([_exe(ctx), "table", d])


def act_stage(ctx, game, keys):
    dump = os.path.join(ctx.out, "dump.txt")
    r = ctx.run([_exe(ctx), "stage", game, "--keys", keys, "--dump", dump])
    if r["rc"] == 0:
        r["result"] = ctx.read(dump)
    return r
