# Reference CLI adapter for pebblevm, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: target/release/pebble
import os, re, sys, shutil

BUILD = "cargo build --release --offline"


def _p(ctx, *a): return ctx.run([os.path.join(ctx.src, "target", "release", "pebble")] + [str(x) for x in a], timeout=300)
def smoke(ctx): return _p(ctx, "--help")
def _f(ctx, n): return os.path.join(ctx.out, n)
def _read(f): return open(f, encoding="utf-8").read() if os.path.exists(f) else "(no file)\n"


def act_run(ctx, game, frames, show, keys=""):
    """show: words out of state, vars, stats, screen; a fault (exit 3) is a result too"""
    w = show.split(); s = _f(ctx, "screen.txt"); r = _p(ctx, "run", game, *(["--frames", frames] if frames else []), *(["--keys", keys] if keys else []), *["--" + x for x in w if x != "screen"], *(["--screen", s] if "screen" in w else []))
    if r["rc"] in (0, 3): r["result"] = r["out"] + (_read(s) if "screen" in w else ""); r["rc"] = 0
    return r


def act_refuse(ctx, game, keys="", file=""):
    r = _p(ctx, "run", game, "--frames", 5, *(["--keys", keys] if keys else [])); n = os.path.basename(file or keys or game); r["result"] = " ".join(re.findall(r"(?m)(?:^|[\\/])%s:(\d+):" % re.escape(n), r["err"])); return r


def act_fault(ctx, game): r = _p(ctx, "run", game, "--frames", 50); m = re.search(r"fault: division by zero at (0x[0-9a-f]{4})", r["err"]); r["result"] = m[1] if m else "-"; return r


def act_pack(ctx, game, title):
    o = _f(ctx, "g.cart"); r = _p(ctx, "pack", game, "--title", title, "--out", o)
    if r["rc"] == 0: r["result"] = open(o, "rb").read().hex()
    return r


def act_profile(ctx, game, frames, keys=""): return _p(ctx, "profile", game, "--frames", frames, *(["--keys", keys] if keys else []))
def act_debug(ctx, game, script, keys=""): return _p(ctx, "debug", game, "--script", script, *(["--keys", keys] if keys else []))


def act_replayed(ctx, game, script, keys=""):
    r = _p(ctx, "debug", game, "--script", script, "--stats", *(["--keys", keys] if keys else [])); m = re.search(r"(?m)^replayed (\d+)$", r["out"]); r["result"] = "ok" if m and int(m[1]) <= 400000 else "replayed %s" % (m and m[1]); return r


def act_budget(ctx, game, limit):
    r = _p(ctx, "run", game, "--stats"); m = re.search(r"(?m)^cycles (\d+)", r["out"]); r["result"] = "ok" if m and int(m[1]) <= int(limit) else "%s cycles, %s allowed" % (m and m[1], limit); return r


def act_plain(ctx, game):
    a = _p(ctx, "run", game, "--vars"); r = _p(ctx, "run", game, "--vars", "--plain"); c = [int(re.search(r"cycles (\d+)", _p(ctx, "run", game, "--stats", *x)["out"])[1]) for x in ([], ["--plain"])]; r["result"] = "same variables %s, plain costs more %s" % (a["out"] == r["out"], c[1] > c[0]); return r


def act_cost(ctx, game):
    """the lines listed, and whether cycles and percents add up with --stats"""
    r = _p(ctx, "cost", game); t = int(re.search(r"cycles (\d+)", _p(ctx, "run", game, "--stats")["out"])[1]); R = [re.fullmatch(r"( *\d+)  ( *\d+\.\d)%  (?:(\d+): (.*)|other)", l) for l in r["out"].splitlines()]; src = open(game, encoding="utf-8").read().split("\n"); bad = []
    if not all(R): bad.append("a line of another form: " + next(l for l, m in zip(r["out"].splitlines(), R) if not m)); R = [m for m in R if m]
    if sum(int(m[1]) for m in R) != t: bad.append("the sum is not %d" % t)
    if any(abs(int(m[1]) * 100 / t - float(m[2])) > .0501 for m in R): bad.append("percent")
    if any(m[3] and src[int(m[3]) - 1].split("#")[0].strip() != m[4] for m in R): bad.append("another text")
    if not R or R[-1][3]: bad.append("no `other` at the end")
    r["result"] = "; ".join(bad) if bad else " ".join(m[3] for m in R if m[3]); return r


def act_habits(ctx, game, frames): return _p(ctx, "habits", game, "--frames", frames)
def act_contest(ctx, folder, table): return _p(ctx, "contest", folder, *(["--table"] if table == "yes" else []))
def act_help(ctx, script, game): r = _p(ctx, "debug", game, "--script", script); r["result"] = " ".join(sorted({w for w in ("step", "run", "regs", "mem", "back", "goto", "set") if re.search(r"(?m)^\s*%s\b" % w, r["out"])})); return r
