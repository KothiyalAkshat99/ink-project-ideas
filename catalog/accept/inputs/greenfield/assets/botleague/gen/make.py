#!/usr/bin/env python3
"""Seasons, cups, results lists, check inputs and truth. usage: python3 gen/make.py [OUTDIR]  (default: the asset folder; bots and docs are hand-written
and read from there). Games are really played, with the reference league gen/refleague.py; about a minute."""
import os, random, shutil, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); OUT = sys.argv[1] if len(sys.argv) > 1 else SRC; sys.path.insert(0, HERE)
import refleague as R
TOOL = SRC + "/check_inputs/tools/referee.py"; WORK = OUT + "/.work"; shutil.rmtree(WORK, ignore_errors=True)
shutil.copytree(SRC + "/samples/bots", WORK + "/bots"); shutil.copytree(SRC + "/check_inputs/bots-bad", WORK + "/bots", dirs_exist_ok=True)
def put(p, s): p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
def txt(name, seed, bots, tie="head name", game="siga", limit=10000, extra="", head=""):
    return f"{head}season {name}\ngame {game}\nseed {seed}\npoints 3 1 0\ntiebreak {tie}\nlimit-ms {limit}\n{extra}bots " + " ".join("../../bots/" + b for b in bots) + "\n"
def copy(name, where):
    d = f"{WORK}/seasons/{name}"; os.makedirs(d, exist_ok=True); s = os.path.join(OUT, where); shutil.copytree(s, d, dirs_exist_ok=True); return d
def truth(n, s): put("truth/" + n, s if s.endswith("\n") else s + "\n")
def tool(*a): return subprocess.run([sys.executable, TOOL, *a], capture_output=True, text=True).stdout
def played(name, where, keep, n):
    d = copy(name, where); s = R.Season(d); s.run(4); truth(f"{n}_results.csv", R_(d)); truth(f"{n}_table.csv", s.csv()); truth(f"{n}_digest.txt", tool("digest", d)); assert "all " in tool("games", d), tool("games", d)
    if keep: shutil.copytree(d, os.path.join(OUT, where), dirs_exist_ok=True)
    return d
def R_(d): return open(d + "/results.csv", encoding="utf-8").read()
SIX = "mansaf kunafa shay zaatar falafel mlukhia".split()
# ---- samples
put("samples/seasons/spring-2026/season.txt", txt("spring-2026", 2043, SIX, "head stones name"))
put("samples/seasons/summer-2026/season.txt", txt("summer-2026", 77, SIX + ["nabulsi", "ful"], "head stones name", head="# with nabulsi, the one that learns, and the first first-year\n"))
put("samples/seasons/first-years/season.txt", txt("first-years", 11, "hummus batata labneh sambusa".split(), "head name", "arbaa"))
put("samples/seasons/friday-test/season.txt", txt("friday-test", 13, "mansaf harisa shawarma shay".split(), "head stones name", limit=1000, head="# the one that never ended\n"))
put("samples/seasons/autumn-2025/season.txt", txt("autumn-2025", 2047, "mansaf kunafa zaatar mlukhia falafel ful".split(), "head stones name"))
put("samples/seasons/winter-2027/season.txt", txt("winter-2027", 2701, "mansaf kunafa zaatar mlukhia falafel ful nabulsi".split(), "head beaten name"))
au = played("autumn-2025", "samples/seasons/autumn-2025", True, "s9_autumn"); s = R.Season(au); O = [t["bot"] for t in s.table()]
put("check_inputs/why-autumn.txt", f"{O[1]} {O[0]}\n"); truth("s9_autumn_why.txt", s.why(O[0], O[1]))
for a, b in zip(O, O[1:]): print("autumn", s.why(a, b))
put("samples/cups/open-day-2026/cup.txt", "cup open-day-2026\ngame siga\nseed 515\nlimit-ms 10000\nseeding ../../seasons/spring-2026\nguests ../../bots/ful\n")
# ---- s1
for n, a, b, sd in (("s1_mansaf_kunafa", "mansaf", "kunafa", 7), ("s1_falafel_zaatar", "falafel", "zaatar", 31), ("s1_shay_mlukhia", "shay", "mlukhia", 5)):
    t, r, _ = R.game("siga", R.bot(f"{WORK}/bots/{a}"), R.bot(f"{WORK}/bots/{b}"), sd); truth(n + ".txt", t); print(n, r)
put("check_inputs/games/zaatar-mansaf.txt", R.game("siga", R.bot(WORK + "/bots/zaatar"), R.bot(WORK + "/bots/mansaf"), 90)[0])
truth("s1_board_14.txt", R.board(OUT + "/check_inputs/games/zaatar-mansaf.txt", 14)); truth("s1_board_end.txt", R.board(OUT + "/check_inputs/games/zaatar-mansaf.txt"))
# a person who plays the stones of a game that shay once won, then types something silly
t, r, _ = R.game("siga", R.bot(WORK + "/bots/kunafa"), R.bot(WORK + "/bots/shay"), 44); H = [l.split(" ", 1)[1].split(" takes")[0] for l in t.split("\n")[4:-2]][::2]
put("check_inputs/human.txt", "\n".join(H) + "\n"); truth("s1_human.txt", t.replace("first kunafa", "first human"))
put("check_inputs/human-wrong.txt", "\n".join(H[:2] + ["put c3 a1"] + H[2:8] + ["move c3 c5", "hm"] + H[8:]) + "\n")
# ---- s2
put("check_inputs/seasons/march/season.txt", txt("march", 303, "ful zaatar kunafa mansaf shay".split()))
played("march", "check_inputs/seasons/march", False, "s2_march"); d = played("spring-2026", "samples/seasons/spring-2026", False, "s2_spring")
s = R.Season(d); O = [t["bot"] for t in s.table()]
for a, b in zip(O, O[1:]): print("spring", s.why(a, b))
put("check_inputs/seasons/spring-played/season.txt", open(d + "/season.txt").read()); put("check_inputs/seasons/spring-played/results.csv", R_(d))
put("check_inputs/why-head.txt", "zaatar falafel\n"); truth("spring_why_head.txt", s.why("zaatar", "falafel"))
d2 = copy("spring-left", "check_inputs/seasons/spring-played"); R.main(["withdraw", d2, "mansaf"]); truth("s8_withdrawn.csv", R.Season(d2).csv()); print(R.Season(d2).csv())
# crowds: results invented, to get every kind of tie. Ten bots, 90 games
TEN = "mansaf kunafa shay zaatar falafel mlukhia nabulsi harisa shawarma ful".split()
def crowd(name, seed, tie):
    d = f"{WORK}/seasons/{name}"; os.makedirs(d, exist_ok=True); open(d + "/season.txt", "w").write(txt(name, seed, TEN, tie)); s = R.Season(d); rng = random.Random(seed); rows = []
    for l, a, b in s.fixtures():
        x, y = rng.choice([(8, 1), (6, 4), (5, 5), (5, 5), (3, 7), (1, 9), (4, 6), (7, 1)]); rows.append(f"{l},{a},{b},{'1-0' if x > y else '0-1' if y > x else '1/2-1/2'},stones,{x},{y},{rng.randrange(60, 132)}")
    open(d + "/results.csv", "w").write("leg,first,second,result,reason,stones_first,stones_second,turns\n" + "\n".join(rows) + "\n"); return s
def best(name, tie, want):
    for sd in range(1, 4000):
        s = crowd(name, sd, tie); T = s.table(); w = [s.why(x["bot"], y["bot"]) for x, y in zip(T, T[1:])]
        if all(sum(q in x for x in w) >= n for q, n in want): break
    else: raise SystemExit("no crowd for " + name)
    for f in ("season.txt", "results.csv"): put(f"check_inputs/seasons/{name}/{f}", open(f"{WORK}/seasons/{name}/{f}").read())
    truth(f"{name}_table.csv", s.csv()); print(name, sd, w); return s, T, w
s, T, w = best("crowd", "head stones name", (("stones level", 1), ("level (", 2), ("head to head", 4)))
pick = {}
for x, y, l in zip(T, T[1:], w): pick.setdefault("name" if "by name" in l else "stones" if "stones" in l else "head" if "head to head" in l else "points", (y["bot"], x["bot"], l))
for k, (a, b, l) in pick.items(): truth(f"crowd_why_{k}.txt", l); put(f"check_inputs/why-{k}.txt", f"{a} {b}\n")
s, T, w = best("crowd-winter", "head beaten name", (("beaten", 2), ("head to head", 4)))
i = next(i for i, l in enumerate(w) if "beaten" in l and "level (" in l); truth("crowd-winter_why.txt", w[i]); put("check_inputs/why-beaten.txt", f"{T[i]['bot']} {T[i + 1]['bot']}\n")
# ---- s3
put("check_inputs/seasons/hurt-a/season.txt", txt("hurt-a", 5, "mansaf sleeper flood grumble quitter cheater".split(), limit=5000)); put("check_inputs/seasons/hurt-b/season.txt", txt("hurt-b", 6, "falafel mute orphan crasher nothere chatter".split(), limit=5000, extra="start-ms 5000\n"))
put("check_inputs/seasons/hurt-c/season.txt", txt("hurt-c", 8, "kunafa orphan deaf".split(), limit=5000)); put("check_inputs/seasons/friday/season.txt", txt("friday", 13, "mansaf harisa shawarma shay".split(), limit=4000))
for n in "hurt-a hurt-b hurt-c friday".split(): d = played(n, "check_inputs/seasons/" + n, False, "s3_" + n); print(n, sorted(set(l.split(",")[4] for l in R_(d).split("\n")[1:] if l)))
# ---- s4
d = f"{WORK}/cups/open-day-2026"; os.makedirs(d); shutil.copy(OUT + "/samples/cups/open-day-2026/cup.txt", d); truth("s4_open_day.txt", R.cup(d)); print(R.cup(d))
def cups(name, seed, guests, season="spring-2026", kind="siga"):
    put(f"check_inputs/cups/{name}/cup.txt", f"cup {name}\ngame {kind}\nseed {seed}\nlimit-ms 10000\nseeding ../../seasons/{season}\n" + (f"guests {' '.join('../../bots/' + g for g in guests)}\n" if guests else "")); d = f"{WORK}/cups/{name}"; os.makedirs(d, exist_ok=True); shutil.copy(f"{OUT}/check_inputs/cups/{name}/cup.txt", d); return R.cup(d)
for sd in range(1, 60):
    t = cups("nine", sd, "ful nabulsi zaatar".split()[:2] + ["shawarma"]); 
    if any(x in t for x in ("2.5 - 1.5", "3.5 - 2.5")) and not t.startswith("round 1\n1 mansaf - bye\n4 zaatar 2.0"): break
truth("s4_nine.txt", t); print("cup nine", sd, t)
# ---- s5
put("check_inputs/seasons/may/season.txt", txt("may", 505, SIX + ["nabulsi", "ful"])); played("may", "check_inputs/seasons/may", False, "s5_may")
# ---- s6
put("check_inputs/seasons/first-years-b/season.txt", txt("first-years-b", 12, "sambusa labneh hummus batata".split(), game="arbaa")); played("first-years-b", "check_inputs/seasons/first-years-b", False, "s6_first-years-b"); d = played("first-years", "samples/seasons/first-years", False, "s6_first-years")
g = sorted(os.listdir(d + "/games"))[4]; put("check_inputs/games/arbaa.txt", open(f"{d}/games/{g}").read()); truth("s6_board_9.txt", R.board(OUT + "/check_inputs/games/arbaa.txt", 9)); truth("s6_board_end.txt", R.board(OUT + "/check_inputs/games/arbaa.txt"))
put("check_inputs/seasons/wrong-game/season.txt", txt("wrong-game", 1, "hummus shay".split(), game="arbaa"))
# ---- s7: three old seasons of the open league, rounds as they came in
rng = random.Random(1996); N = "mansaf kunafa shay zaatar falafel mlukhia ful harisa shawarma labneh hummus sambusa batata maqluba musakhan galayet makdous warbat awameh qatayef knafeh-2 shishbarak".split(); skill = {n: rng.gauss(0, 170) for n in N}
for name, rounds, bots in (("autumn-2024", 9, N[:16]), ("spring-2025", 11, N[2:20]), ("autumn-2025-open", 11, N)):
    rows = []
    for r in range(1, rounds + 1):
        b = [x for x in bots if rng.random() < .93]; rng.shuffle(b); P = list(zip(b[::2], b[1::2]))
        if rng.random() < .5: P.append(tuple(rng.sample(bots, 2)))   # a game they had to catch up on
        for x, y in P: e = 1 / (1 + 10 ** ((skill[y] - skill[x]) / 400)); u = rng.random(); rows.append((r, x, y, "1-0" if u < e - .06 else "1/2-1/2" if u < e + .06 else "0-1"))
    late = rows[:]; rng.shuffle(rows) if name != "autumn-2024" else None; rng.shuffle(late); h = "round,first,second,result\n"
    put(f"samples/history/{name}.csv", h + "".join(",".join(map(str, r)) + "\n" for r in rows)); put(f"check_inputs/history/{name}.csv", h + "".join(",".join(map(str, r)) + "\n" for r in late))
F = [f"{OUT}/samples/history/{n}.csv" for n in ("autumn-2024", "spring-2025", "autumn-2025-open")]; truth("s7_one.csv", R.ratings(F[:1])); truth("s7_three.csv", R.ratings(F)); truth("s7_spring.csv", R.ratings(F[1:2])); print(R.ratings(F)[:300])
b = open(F[0]).read().split("\n"); b[7] = ",".join(b[7].split(",")[:3]) + ",2-0"; put("check_inputs/history/typo.csv", "\n".join(b))
# ---- s8
put("check_inputs/seasons/july/season.txt", txt("july", 708, "mansaf zaatar kunafa ful falafel".split())); d = played("july", "check_inputs/seasons/july", False, "s8_july_before"); R.main(["replace", d, "zaatar", "../../bots/zaatar-2", "--from-leg", "2"]); truth("s8_july_left.txt", "\n".join(sorted(os.listdir(d + "/games"))))
R.Season(d).run(2); truth("s8_july_results.csv", R_(d)); truth("s8_july_table.csv", R.Season(d).csv()); truth("s8_july_digest.txt", tool("digest", d)); truth("s8_july_season.txt", open(d + "/season.txt").read())
# ---- s9
put("check_inputs/seasons/new-with-stones/season.txt", txt("new-with-stones", 9, "mansaf kunafa shay".split(), "head stones name")); put("check_inputs/seasons/both-words/season.txt", txt("both-words", 9, "mansaf kunafa shay".split(), "head stones beaten name"))
put("check_inputs/seasons/half-played/season.txt", txt("half-played", 91, "mansaf kunafa zaatar ful".split(), "head stones name")); d = played("half-played", "check_inputs/seasons/half-played", False, "s9_half")
for g in sorted(os.listdir(d + "/games"))[:5]: put("check_inputs/seasons/half-played/games/" + g, open(f"{d}/games/{g}").read())
played("winter-2027", "samples/seasons/winter-2027", False, "s9_winter")
# ---- s10
src = open(OUT + "/check_inputs/games/zaatar-mansaf.txt").read(); n = len(src.split("\n")) - 6; keys = "right right left down down down up end right up home left banana down right end q right".split()
put("samples/stage/keys.txt", "\n".join("right right right home end q".split()) + "\n"); put("check_inputs/keys.txt", "\n".join(keys) + "\n")
R.stage(OUT + "/check_inputs/games/zaatar-mansaf.txt", OUT + "/check_inputs/keys.txt", WORK + "/dump"); truth("s10_stage.txt", open(WORK + "/dump").read())
d = WORK + "/seasons/spring-2026/games"; pas = [f for f in sorted(os.listdir(d)) if " pass\n" in open(f"{d}/{f}").read()][0]; put("samples/stage/final.txt", open(f"{d}/{pas}").read()); T = open(f"{d}/{pas}").read().split("\n")[4:]; i = next(i for i, l in enumerate(T) if l.endswith(" pass"))
put("check_inputs/keys-pass.txt", "\n".join(["right"] * (i + 2)) + "\n"); R.stage(OUT + "/samples/stage/final.txt", OUT + "/check_inputs/keys-pass.txt", WORK + "/dump"); R.stage(OUT + "/samples/stage/final.txt", OUT + "/samples/stage/keys.txt", WORK + "/dump"); truth("s10_stage_sample.txt", open(WORK + "/dump").read())
R.stage(OUT + "/check_inputs/games/arbaa.txt", OUT + "/check_inputs/keys.txt", WORK + "/dump"); truth("s10_stage_arbaa.txt", open(WORK + "/dump").read())
shutil.rmtree(WORK)
