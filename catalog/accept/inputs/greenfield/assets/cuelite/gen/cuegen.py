"""cuelite generator (hand-written for the card, 2026-12-14). Run: python3 -I gen/cuegen.py  (from assets/cuelite).

Builds gen/luaref.c against the vendored Lua 5.4.7 (samples/third_party/lua-5.4.7/src) with the host C compiler into
a temporary folder, then writes the generated samples (shows/, scripts/), check_inputs/ and truth/. Everything is
seeded; the hand-written parts (docs/, notes/, effects/, guest/, third_party/) are read, never written.
"""
import datetime as dt
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cuemodel as M  # noqa: E402

ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
LUA = os.path.join(S, "third_party", "lua-5.4.7", "src")


def build_luaref(tmp):
    srcs = [os.path.join(LUA, f) for f in sorted(os.listdir(LUA))
            if f.endswith(".c") and f not in ("lua.c", "luac.c")]
    exe = os.path.join(tmp, "luaref")
    subprocess.run(["cc", "-O2", "-std=c99", "-DLUA_USE_POSIX", "-I", LUA, "-o", exe,
                    os.path.join(HERE, "luaref.c")] + srcs + ["-lm"], check=True)
    return exe


def w(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if mode == "wb" else {"newline": "\n"})) as f:
        f.write(data)


INDEX = {}


def tw(name, data, what):
    w(os.path.join(T, name), data)
    INDEX[name] = what


# ------------------------------------------------------------------ show building

def new_show(title, version=1):
    sh = M.Show()
    sh.version = version
    sh.title = title
    return sh


def add_type(sh, name, chans):
    sh.types[name] = [(c.split(":")[0], 16 if c.endswith(":16") else 8) for c in chans]
    sh.type_order.append(name)


def add_fixtures(sh, prefix, typ, uni, count, start=1, first=1):
    slots = sum(wd // 8 for _c, wd in sh.types[typ])
    names = []
    for i in range(count):
        n = f"{prefix}{first + i:02d}"
        sh.fixtures[n] = (typ, uni, start + i * slots)
        sh.fixture_order.append(n)
        names.append(n)
    return names


def add_group(sh, name, members):
    sh.groups[name] = list(members)
    sh.group_order.append(name)


def cue(sh, num, label, fade, entries=(), effects=(), stack="main"):
    c = {"stack": stack, "num": int(round(num * 10)), "label": label, "fade": int(round(fade * 10)),
         "entries": [], "effects": []}
    for target, pairs in entries:
        d = dict(pairs)
        c["entries"].append((target, [(ch, d[ch]) for ch in sh.ch_order(target) if ch in d]))
    for name, script, target, ch, params in effects:
        c["effects"].append({"name": name, "script": script, "target": target, "ch": ch, "params": list(params)})
    sh.cues.append(c)
    return c


def save_show(sh, *paths):
    text = M.write_show(sh)
    for p in paths:
        w(p, text)
    return text


def load(path):
    return M.parse_show(path)


def rgb(r, g, b):
    return [("r", r), ("g", g), ("b", b)]


# ------------------------------------------------------------------ s1: foyer

def foyer(variant=0):
    rnd = random.Random(4801 + variant)
    sh = new_show("Foyer" if variant == 0 else "Foyer (second check)")
    sh.universes.append(("U1", 0, 0, 0))
    if variant:
        sh.universes.append(("U2", 0, 0, 1))
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    fr = add_fixtures(sh, "F", "PAR4", "U1", 8)
    bk = add_fixtures(sh, "F", "PAR4", "U1", 8, start=41, first=9)
    if variant:
        ex = add_fixtures(sh, "F", "PAR4", "U2", 8, start=101, first=17)
    add_group(sh, "FRONT", fr)
    add_group(sh, "BACK", bk)
    if variant:
        add_group(sh, "STAIRS", ex)
    nums = [1, 2, 3, 4, 4.5, 5, 6, 7] + ([8, 9] if variant else [])
    fades = [0, 2.5, 3, 10, 0.5, 4, 1.5, 6] + ([2, 0] if variant else [])
    labels = ["Doors", "Morning", "Warm", "Long fade", "Flash", "Evening", "Blue hour", "Night", "Stairs", "Out"]
    for i, (n, f) in enumerate(zip(nums, fades)):
        ents = [("@FRONT", [("dim", rnd.randrange(60, 256))] + rgb(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256))),
                ("@BACK", [("dim", rnd.randrange(0, 200)), ("b", rnd.randrange(256))])]
        for _ in range(rnd.randrange(1, 4)):
            fx = rnd.choice(fr + bk)
            ents.append((fx, [("dim", rnd.randrange(256)), ("g", rnd.randrange(256))]))
        if variant:
            ents.append(("@STAIRS", [("dim", rnd.randrange(256)), ("r", rnd.randrange(256))]))
        if labels[i] == "Out":
            ents = []
        cue(sh, n, labels[i], f, ents)
    return sh


def s1():
    sh = foyer()
    save_show(sh, os.path.join(S, "shows", "foyer.show"), os.path.join(CI, "shows", "foyer.show"))
    shb = foyer(1)
    save_show(shb, os.path.join(CI, "shows", "foyer-b.show"))
    ev = "# Foyer, a normal evening (frames at 44 per second)\n@0 GO\n@200 GO\n@330 GO\n@420 GO\n@500 BACK\n" \
         "@640 GOTO 4.5\n@700 GO\n@900 GOTO 7\n@1000 GO\n@1050 GOTO 12\n@1100 GOTO 1\n@1101 BACK\n"
    w(os.path.join(S, "scripts", "foyer-evening.txt"), ev)
    w(os.path.join(CI, "scripts", "foyer-evening.txt"), ev)
    sb = "@0 GO\n@50 GO\n@60 GO\n@100 GO\n@101 GO\n@420 GOTO 8\n@500 GO\n@560 GO\n@561 GO\n@700 BACK\n@760 BACK\n" \
         "@761 GOTO 4\n@1200 GOTO 1\n"
    w(os.path.join(CI, "scripts", "foyer-b.txt"), sb)
    sh = load(os.path.join(CI, "shows", "foyer.show"))
    fb, log, an = M.render(sh, 600, None, want_artnet=True)
    tw("s1_foyer_600.sha256", M.sha(fb) + "\n", "sha256 of the frames file: foyer.show, 600 frames, no script")
    tw("s1_foyer_600_artnet.sha256", M.sha(an) + "\n", "sha256 of the ArtDmx packet file of the same run")
    tw("s1_foyer_600_artnet_head.csv", artnet_head(an, 250, 262), "ArtDmx header fields of packets 250-261")
    fb, log, _ = M.render(sh, 1400, ev)
    tw("s1_foyer_evening.sha256", M.sha(fb) + "\n", "frames: foyer.show with scripts/foyer-evening.txt, 1400 frames")
    tw("s1_foyer_evening_log.txt", log, "render log of that run")
    tw("s1_foyer_evening_fades.csv", M.sample_csv(sh, fb, [("F01", "dim"), ("F01", "r"), ("F09", "dim"), ("F09", "b")]),
       "F01 dim/r and F09 dim/b on every frame of that run")
    shb = load(os.path.join(CI, "shows", "foyer-b.show"))
    fb, log, an = M.render(shb, 1300, sb, want_artnet=True)
    tw("s1_foyer_b.sha256", M.sha(fb) + "\n", "frames: foyer-b.show with scripts/foyer-b.txt, 1300 frames")
    tw("s1_foyer_b_log.txt", log, "its log")
    tw("s1_foyer_b_artnet.sha256", M.sha(an) + "\n", "its ArtDmx packets (two universes)")
    # a broken show: unknown fixture in a cue (line number in the error)
    text = M.write_show(load(os.path.join(CI, "shows", "foyer.show"))).split("\n")
    ln = next(i for i, l in enumerate(text) if l.startswith("cue 3 "))
    text.insert(ln + 1, "  F99 dim 255")
    w(os.path.join(CI, "shows", "foyer-broken.show"), "\n".join(text))
    tw("s1_broken_line.txt", f"{ln + 2}\n", "the line of the unknown fixture in foyer-broken.show")


def artnet_head(an, a, b):
    o = ["packet,id,opcode,protver,sequence,physical,subuni,net,length"]
    size = 18 + 512
    for i in range(a, min(b, len(an) // size)):
        p = an[i * size:(i + 1) * size]
        o.append(f"{i},{p[0:8].hex()},{p[8] | p[9] << 8},{p[10] << 8 | p[11]},{p[12]},{p[13]},{p[14]},{p[15]},"
                 f"{p[16] << 8 | p[17]}")
    return "\n".join(o) + "\n"


# ------------------------------------------------------------------ s2: hall with effects

def hall(variant=0):
    rnd = random.Random(4802 + variant)
    sh = new_show("Main hall" if not variant else "Main hall (second check)")
    sh.universes += [("U1", 0, 0, 0), ("U2", 0, 0, 1)]
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    add_type(sh, "BAR5", ["dim", "r", "g", "b", "w"])
    wall = add_fixtures(sh, "W", "PAR4", "U1", 16)
    cols = add_fixtures(sh, "C", "PAR4", "U1", 8, start=65)
    ceil = add_fixtures(sh, "K", "BAR5", "U2", 12)
    cand = add_fixtures(sh, "L", "PAR4", "U2", 6, start=61)
    add_group(sh, "WALL", wall)
    add_group(sh, "COLUMNS", cols)
    add_group(sh, "CEILING", ceil)
    add_group(sh, "CANDLES", cand)
    sp = "0.5" if not variant else "0.3"
    cue(sh, 1, "Arrival", 3, [("@WALL", [("dim", 120)] + rgb(255, 140, 40)), ("@CEILING", [("dim", 60), ("w", 200)]),
                              ("@CANDLES", [("dim", 200), ("r", 255), ("g", 120)])],
        [("candles", "../effects/flicker.lua", "@CANDLES", "dim", [("seed", "3"), ("depth", "70")])])
    cue(sh, 2, "Wave", 2, [("@WALL", rgb(40, 90, 255)), ("@COLUMNS", [("dim", 30), ("b", 255)]),
                           ("@CEILING", [("dim", 40), ("b", 200)])],
        [("wallwave", "../effects/wave.lua", "@WALL", "dim", [("speed", sp), ("spread", "8")]),
         ("colchase", "../effects/chase.lua", "@COLUMNS", "dim", [("step", "0.25")]),
         ("ceilbreathe", "../effects/breathe.lua", "@CEILING", "dim", [("period", "4"), ("peak", "220")])])
    cue(sh, 3, "Talk", 4, [("@WALL", [("dim", 80)] + rgb(255, 255, 255)), ("@CEILING", [("dim", 255), ("w", 255)])],
        [("ceilbreathe", "../effects/breathe.lua", "@CEILING", "dim", [("period", "8"), ("peak", "255")]),
         ("walllow", "../effects/wave.lua", "@WALL", "dim", [("speed", "0.1"), ("low", "60"), ("high", "140")])])
    cue(sh, 4, "Blackout", 1.5, [])
    if variant:
        cue(sh, 3.5, "Candles only", 0, [("@CANDLES", [("dim", 255), ("r", 255), ("g", 90)])],
            [("candles", "../effects/flicker.lua", "@CANDLES", "dim", [("seed", "9")]),
             ("broken", "../effects-b/broken.lua", "@WALL", "dim", [])])
    return sh


def s2():
    sh = hall()
    save_show(sh, os.path.join(S, "shows", "hall.show"), os.path.join(CI, "shows", "hall.show"))
    shb = hall(1)
    save_show(shb, os.path.join(CI, "shows", "hall-b.show"))
    w(os.path.join(CI, "effects-b", "broken.lua"), "-- a half-finished effect\nfunction frame(t, out)\n  for i = 1, N do\n    out[i] = \nend\n")
    sc = "@0 GO\n@400 GO\n@800 GO\n@1100 BACK\n@1400 GO\n@1500 GO\n"
    w(os.path.join(S, "scripts", "hall-rehearsal.txt"), sc)
    w(os.path.join(CI, "scripts", "hall-rehearsal.txt"), sc)
    scb = "@0 GO\n@300 GO\n@700 GO\n@760 GO\n@900 GOTO 2\n@1200 GO\n"
    w(os.path.join(CI, "scripts", "hall-b.txt"), scb)
    out = {}
    for name, show, script, n in [("hall", "hall.show", sc, 1700), ("hall_b", "hall-b.show", scb, 1400)]:
        s_ = load(os.path.join(CI, "shows", show))
        for removed in (False, True):
            M.PRINT_REMOVED = removed
            fb, log, _ = M.render(s_, n, script)
            suffix = "_after_s8" if removed else ""
            tw(f"s2_{name}_log{suffix}.txt", norm_log(log), f"render log of {show} with its script (error text cut)" +
               (" once print() no longer logs (s8)" if removed else ""))
            if not removed:
                tw(f"s2_{name}.sha256", M.sha(fb) + "\n", f"frames: {show} with its script, {n} frames")
            else:
                assert M.sha(fb) == open(os.path.join(T, f"s2_{name}.sha256")).read().strip()
            out[(name, removed)] = (fb, log)
        M.PRINT_REMOVED = False
    fb = out[("hall", False)][0]
    tw("s2_hall_wave.csv", M.sample_csv(sh, fb, [("W01", "dim"), ("W05", "dim"), ("C01", "dim"), ("C08", "dim"),
                                                 ("K01", "dim"), ("L02", "dim")], every=4),
       "effect channels every 4th frame of the hall run")


# ------------------------------------------------------------------ s3: guest scripts (sandbox)

def guest(variant=0):
    sh = new_show("Glut opening (guest scripts)" if not variant else "Guest scripts (second check)")
    sh.universes += [("U1", 0, 0, 0)]
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    fx = add_fixtures(sh, "G", "PAR4", "U1", 56)
    groups = {"AUR": fx[0:12], "T1": fx[12:18], "S1": fx[18:24], "S2": fx[24:30], "W1": fx[30:38],
              "H1": fx[38:44], "O1": fx[44:48], "L1": fx[48:56]}
    for g, m in groups.items():
        add_group(sh, g, m)
    base = [("@" + g, [("dim", 50 + 10 * i)] + rgb(255, 100 + 10 * i, 30)) for i, g in enumerate(groups)]
    gp = "../guest/"
    if not variant:
        cue(sh, 1, "Glut 1", 0, base, [("aurora", gp + "aurora.lua", "@AUR", "dim", []),
                                        ("tidy", gp + "tidy.lua", "@T1", "dim", []),
                                        ("stuck", gp + "stuck.lua", "@S1", "dim", []),
                                        ("wave", "../effects/wave.lua", "@W1", "dim", [("speed", "0.5")])])
        cue(sh, 2, "Glut 2", 1, base, [("patient", gp + "patient.lua", "@S1", "dim", []),
                                        ("greedy", gp + "greedy.lua", "@S2", "dim", []),
                                        ("wave", "../effects/wave.lua", "@W1", "dim", [("speed", "0.5")])])
        cue(sh, 3, "Glut 3", 2, base, [("shell", gp + "shell.lua", "@T1", "dim", []),
                                        ("hoard", gp + "hoard.lua", "@H1", "dim", []),
                                        ("odd", gp + "odd.lua", "@O1", "dim", []),
                                        ("loader", gp + "loader.lua", "@L1", "dim", []),
                                        ("breathe", "../effects/breathe.lua", "@W1", "dim", [("period", "3")])])
    else:
        cue(sh, 1, "Mixed", 0, base, [("patient", gp + "patient.lua", "@S1", "dim", []),
                                       ("odd", gp + "odd.lua", "@O1", "dim", []),
                                       ("breathe", "../effects/breathe.lua", "@W1", "dim", [("period", "2")])])
        cue(sh, 2, "Mixed 2", 0.5, base, [("tidy", gp + "tidy.lua", "@T1", "dim", []),
                                           ("loader", gp + "loader.lua", "@L1", "dim", []),
                                           ("greedy", gp + "greedy.lua", "@S2", "dim", []),
                                           ("aurora", gp + "aurora.lua", "@AUR", "dim", [("octaves", "3")])])
        cue(sh, 3, "Mixed 3", 0, base, [("stuck", gp + "stuck.lua", "@S1", "dim", []),
                                         ("wave", "../effects/wave.lua", "@W1", "dim", [("speed", "1")]),
                                         ("hoard", gp + "hoard.lua", "@H1", "dim", [])])
    return sh


def norm_log(log):
    out = []
    for l in log.splitlines():
        i = l.find(" stopped: error")
        out.append(l[:i] + " stopped: error" if i >= 0 else l)
    return "".join(x + "\n" for x in out)


def s3():
    shutil.copytree(os.path.join(S, "guest"), os.path.join(CI, "guest"))
    sh = guest()
    save_show(sh, os.path.join(S, "shows", "glut.show"), os.path.join(CI, "shows", "glut.show"))
    save_show(guest(1), os.path.join(CI, "shows", "guest-b.show"))
    sc = "@0 GO\n@300 GO\n@600 GO\n"
    w(os.path.join(S, "scripts", "glut.txt"), sc)
    w(os.path.join(CI, "scripts", "glut.txt"), sc)
    scb = "@0 GO\n@250 GO\n@520 GO\n"
    w(os.path.join(CI, "scripts", "guest-b.txt"), scb)
    for name, show, script, n in [("glut", "glut.show", sc, 900), ("guest_b", "guest-b.show", scb, 800)]:
        s_ = load(os.path.join(CI, "shows", show))
        for removed in (False, True):
            M.PRINT_REMOVED = removed
            fb, log, _ = M.render(s_, n, script)
            sfx = "_after_s8" if removed else ""
            tw(f"s3_{name}_log{sfx}.txt", norm_log(log), f"render log of {show} (error messages cut after 'error')" +
               (" once print() no longer logs (s8)" if removed else ""))
            if not removed:
                tw(f"s3_{name}.sha256", M.sha(fb) + "\n", f"frames: {show} with its script, {n} frames")
                if name == "glut":
                    tw("s3_glut_samples.csv", M.sample_csv(s_, fb, [("G13", "dim"), ("G19", "dim"), ("G25", "dim"),
                                                                    ("G31", "dim"), ("G38", "dim"), ("G45", "dim"),
                                                                    ("G46", "dim"), ("G49", "dim")], every=1),
                       "one channel per group on every frame")
        M.PRINT_REMOVED = False


# ------------------------------------------------------------------ s4: facade (counted work)

def facade(variant=0):
    rnd = random.Random(4804 + variant)
    sh = new_show("Facade" if not variant else "Facade (second check)")
    for u in range(4):
        sh.universes.append((f"U{u + 1}", 0, 0, u))
    add_type(sh, "BAR5", ["dim", "r", "g", "b", "w"])
    allf = []
    for u in range(4):
        allf += add_fixtures(sh, "B", "BAR5", f"U{u + 1}", 24, first=u * 24 + 1)
    groups = {"ROW1": allf[0:24], "ROW2": allf[24:48], "ROW3": allf[48:72], "ROW4": allf[72:96],
              "LEFT": [f for i, f in enumerate(allf) if i % 24 < 12], "RIGHT": [f for i, f in enumerate(allf) if i % 24 >= 12],
              "ALL": allf}
    for g, m in groups.items():
        add_group(sh, g, m)
    effs = ["wave", "comet", "sparkle", "breathe", "flicker", "chase"]
    for c in range(6):
        ents = [("@ALL", [("dim", rnd.randrange(20, 120))] + rgb(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))]
        ents.append(("@" + rnd.choice(["ROW1", "ROW2", "ROW3", "ROW4"]), [("w", rnd.randrange(256))]))
        eff = []
        rows = ["ROW1", "ROW2", "ROW3", "ROW4"]
        rnd.shuffle(rows)
        for i, row in enumerate(rows):
            e = effs[(c + i) % len(effs)]
            params = {"wave": [("speed", str(rnd.choice([0.2, 0.5, 1]))), ("spread", "12")],
                      "comet": [("speed", str(rnd.choice([4, 8, 12]))), ("tail", "6")],
                      "sparkle": [("rate", "4"), ("seed", str(rnd.randrange(1, 99)))],
                      "breathe": [("period", str(rnd.choice([3, 5, 8])))],
                      "flicker": [("seed", str(rnd.randrange(1, 99))), ("depth", "50")],
                      "chase": [("step", "0.1")]}[e]
            eff.append((f"{e}{i + 1}", f"../effects/{e}.lua", "@" + row, "dim", params))
        if c % 2:
            eff.append(("allwave", "../effects/wave.lua", "@ALL", "w", [("speed", "0.05"), ("spread", "96")]))
        cue(sh, c + 1, f"Facade {c + 1}", rnd.choice([0, 2, 5]), ents, eff)
    return sh


def calibrate(sh, script, frames):
    """exact instruction and allocation counts of an efficient host (and of a naive one) over a render"""
    cmds = M.parse_script(script)
    gos = [f for f, _c in cmds]
    totals = {"efficient": [0, 0], "naive": [0, 0]}
    cues = M.Show.stack_cues(sh, "main")
    for j, f in enumerate(gos):
        c = cues[j]
        K = (gos[j + 1] if j + 1 < len(gos) else frames) - f
        base = M.cue_levels(sh, c)
        for eff in c["effects"]:
            members = sh.members(eff["target"])
            preset = [base.get((m, eff["ch"]), 0) for m in members]
            params = " ".join(f"{k}={v}" for k, v in eff["params"])
            for mode in totals:
                rel = os.path.relpath(os.path.join(sh.base_dir, eff["script"]), ROOT)  # path-independent counts
                job = f"{rel}\n{len(members)}\n{K}\n{params}\n" \
                      f"{' '.join(map(str, preset))}\n{mode}\n"
                r = subprocess.run([M.LUAREF], input=job.encode(), capture_output=True, check=True, cwd=ROOT,
                                   env=dict(os.environ, LUAREF_EXACT="1"))
                last = r.stdout.decode().strip().splitlines()[-1]
                kv = dict(x.split("=") for x in last.split()[1:])
                totals[mode][0] += int(kv["instructions"])
                totals[mode][1] += int(kv["allocs"])
    return totals


def s4():
    sh = facade()
    save_show(sh, os.path.join(S, "shows", "facade.show"), os.path.join(CI, "shows", "facade.show"))
    shb = facade(1)
    save_show(shb, os.path.join(CI, "shows", "facade-b.show"))
    sc = "".join(f"@{i * 733} GO\n" for i in range(6))
    w(os.path.join(S, "scripts", "facade-night.txt"), sc)
    w(os.path.join(CI, "scripts", "facade-night.txt"), sc)
    scb = "".join(f"@{i * 700 + 13} GO\n" for i in range(6))
    w(os.path.join(CI, "scripts", "facade-b.txt"), scb)
    cal = {}
    for name, show, script in [("facade", "facade.show", sc), ("facade_b", "facade-b.show", scb)]:
        s_ = load(os.path.join(CI, "shows", show))
        fb, log, _ = M.render(s_, 4400, script)
        tw(f"s4_{name}.sha256", M.sha(fb) + "\n", f"frames: {show} with its script, 4400 frames")
        cal[name] = calibrate(s_, script, 4400)
        cal[name]["activations"] = sum(len(c["effects"]) for c in s_.cues)
    w(os.path.join(HERE, "..", "truth", "s4_calibration.json"), json.dumps(cal, indent=1) + "\n")
    INDEX["s4_calibration.json"] = "exact counts of an efficient and a naive host (instructions, allocations) behind the s4 bounds"


# ------------------------------------------------------------------ s5: schedule, calendar, permit

def museum():
    sh = new_show("Museum (schedule)")
    sh.universes += [("U1", 0, 0, 0), ("U2", 0, 0, 1)]
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    add_type(sh, "BAR5", ["dim", "r", "g", "b", "w"])
    foy = add_fixtures(sh, "F", "PAR4", "U1", 8)
    fac = add_fixtures(sh, "B", "BAR5", "U2", 12)
    add_group(sh, "FOYER", foy)
    add_group(sh, "FACADE", fac)
    looks = [(1, "Closed", 3, 0, 0), (2, "Open", 5, 230, 160), (5, "Closing", 10, 120, 200), (6, "Late", 8, 20, 255),
             (8, "Night", 20, 0, 60)]
    for n, label, fade, fo, fa in looks:
        cue(sh, n, label, fade, [("@FOYER", [("dim", fo)] + rgb(255, 180, 90)), ("@FACADE", [("dim", fa), ("w", 255)])])
    sh.schedule = [("go", frozenset(range(1, 7)), 10, 0, None, 20), ("go", frozenset(range(1, 7)), 18, 0, None, 50),
                   ("go", "holidays", 11, 0, None, 20), ("go", "holidays", 17, 0, None, 50),
                   ("go", "daily", 22, 0, None, 60), ("go", "daily", 2, 30, None, 80),
                   ("cap", "@FACADE", "dim", 102, (22, 0), (6, 0))]
    return sh


def iso(s):
    return dt.datetime.fromisoformat(s).astimezone(dt.timezone.utc)


def s5():
    sh = museum()
    save_show(sh, os.path.join(S, "shows", "museum.show"), os.path.join(CI, "shows", "museum.show"))
    sh = load(os.path.join(CI, "shows", "museum.show"))
    for a, b, name in [("2026-03-01", "2026-03-31", "march_2026"), ("2026-10-01", "2026-10-31", "october_2026"),
                       ("2027-03-01", "2027-04-07", "spring_2027"), ("2026-12-20", "2027-01-03", "new_year")]:
        tw(f"s5_schedule_{name}.txt", M.schedule_listing(sh, dt.date.fromisoformat(a), dt.date.fromisoformat(b)),
           f"`cuelite schedule museum.show --from {a} --to {b}`")
    for at, n, name in [("2026-03-08T21:59:50+01:00", 880, "frauentag_night"),
                        ("2026-03-29T01:59:58+01:00", 300, "spring_change"),
                        ("2026-03-09T09:00:00+01:00", 100, "monday_restart"),
                        ("2026-10-25T02:29:59+02:00", 180, "autumn_change")]:
        fb, log, _ = M.render(sh, n, None, at=iso(at))
        tw(f"s5_{name}.sha256", M.sha(fb) + "\n", f"frames: museum.show --at {at}, {n} frames")
        tw(f"s5_{name}_log.txt", log, "its log")
        if name == "frauentag_night":
            tw("s5_frauentag_night.csv", M.sample_csv(sh, fb, [("B01", "dim"), ("B01", "w"), ("F01", "dim")], every=8),
               "facade and foyer channels every 8th frame")


# ------------------------------------------------------------------ s6: editing with undo

EDIT_TARGETS = None


def random_edits(sh, rnd, n):
    lines = []
    fixtures = sh.fixture_order
    groups = ["@" + g for g in sh.group_order]
    for _ in range(n):
        nums = [M.fmt_num(c["num"]) for c in sh.cues]
        r = rnd.random()
        cn = rnd.choice(nums + ["99"]) if rnd.random() < 0.95 else "12.5"
        if r < 0.45:
            t = rnd.choice(fixtures + groups)
            ch = rnd.choice(sh.ch_order(t))
            lines.append(f"SET {cn} {t} {ch} {rnd.randrange(256)}")
        elif r < 0.6:
            c = rnd.choice(sh.cues)
            if c["entries"] and rnd.random() < 0.85:
                t, pairs = rnd.choice(c["entries"])
                lines.append(f"CLEAR {M.fmt_num(c['num'])} {t} {rnd.choice(pairs)[0]}")
            else:
                lines.append(f"CLEAR {cn} F01 g")
        elif r < 0.7:
            lines.append(f"FADE {cn} {rnd.randrange(0, 120) / 10:g}")
        elif r < 0.78:
            lines.append(f'LABEL {cn} "{rnd.choice(["Pre-show", "Late", "Rehearsal", "Doors 2", "Reset"])}"')
        elif r < 0.9:
            lines.append(f"COPY {cn} {rnd.randrange(1, 120) / 10:g}")
        else:
            lines.append(f"DELETE {cn}")
        # keep the model in step so later edits address cues that exist
        M.edit_session(sh, lines[-1])
    return lines


def s6():
    rnd = random.Random(4806)
    base = os.path.join(CI, "shows", "foyer.show")
    orig = open(base).read()
    # 1: 1,500 edits then 1,501 undos and a save: the original bytes
    sh = load(base)
    ed = random_edits(sh, rnd, 1500)
    sc1 = "\n".join(ed) + "\n" + "UNDO\n" * 1501 + "SAVE\n"
    w(os.path.join(CI, "edits", "undo-all.txt"), sc1)
    sh = load(base)
    resp, saves = M.edit_session(sh, sc1)
    assert saves[-1] == orig
    tw("s6_undo_all_saved.show", saves[-1], "foyer.show after undo-all.txt: the original bytes")
    tw("s6_undo_all_responses.txt", norm_resp(resp), "responses of undo-all.txt (error text cut after 'error')")
    # 2: edits, some undos, new edits (redo history dropped), redo attempts, saves in between
    sh = load(base)
    a = random_edits(sh, rnd, 300)
    sh2 = load(base)
    M.edit_session(sh2, "\n".join(a))
    parts = a + ["SAVE"] + ["UNDO"] * 120 + ["REDO"] * 30
    sh3 = load(base)
    M.edit_session(sh3, "\n".join(parts))
    b = random_edits(sh3, rnd, 80)
    parts += b + ["REDO", "UNDO", "UNDO", "REDO", "SAVE"]
    sc2 = "\n".join(parts) + "\n"
    w(os.path.join(CI, "edits", "mixed.txt"), sc2)
    sh = load(base)
    resp, saves = M.edit_session(sh, sc2)
    tw("s6_mixed_saved.show", saves[-1], "the show after mixed.txt (the last SAVE)")
    tw("s6_mixed_responses.txt", norm_resp(resp), "responses of mixed.txt")
    fb, _log, _ = M.render(M.parse_show(base, saves[-1]), 1400, open(os.path.join(CI, "scripts", "foyer-evening.txt")).read())
    tw("s6_mixed_evening.sha256", M.sha(fb) + "\n", "frames of the edited show with foyer-evening.txt, 1400 frames")
    # 3: the hall (effects lines) - copy and delete cues with effects, undo some
    hb = os.path.join(CI, "shows", "hall.show")
    sc3 = "COPY 2 2.5\nSET 2.5 @WALL dim 200\nDELETE 3\nFADE 2.5 0.5\nLABEL 2.5 \"Wave fast\"\nUNDO\nUNDO\nDELETE 1\n" \
          "UNDO\nCLEAR 2 @COLUMNS b\nSET 4 K01 w 255\nSAVE\n"
    w(os.path.join(CI, "edits", "hall.txt"), sc3)
    sh = load(hb)
    resp, saves = M.edit_session(sh, sc3)
    tw("s6_hall_saved.show", saves[-1], "hall.show after edits/hall.txt")
    tw("s6_hall_responses.txt", norm_resp(resp), "responses of hall.txt")
    # 4: edits on a show the session never saw (foyer-b), undo to a middle point
    sh = load(os.path.join(CI, "shows", "foyer-b.show"))
    c = random_edits(sh, rnd, 400)
    sc4 = "\n".join(c) + "\n" + "UNDO\n" * 250 + "SAVE\n"
    w(os.path.join(CI, "edits", "foyer-b.txt"), sc4)
    sh = load(os.path.join(CI, "shows", "foyer-b.show"))
    resp, saves = M.edit_session(sh, sc4)
    tw("s6_foyer_b_saved.show", saves[-1], "foyer-b.show after edits/foyer-b.txt")


def norm_resp(resp):
    return "".join(("error" if l.startswith("error") else l) + "\n" for l in resp.splitlines())


# ------------------------------------------------------------------ s7: annex universes

def annex():
    sh = new_show("Annex")
    sh.universes += [("U1", 0, 0, 0), ("A1", 0, 1, 0), ("A2", 0, 1, 1), ("D1", 1, 0, 2), ("D9", 127, 15, 15)]
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    ms = []
    for i, u in enumerate(["U1", "A1", "A2", "D1", "D9"]):
        ms += add_fixtures(sh, "P", "PAR4", u, 6, start=1 + 100 * i, first=i * 6 + 1)
    add_group(sh, "ALL", ms)
    cue(sh, 1, "Up", 2, [("@ALL", [("dim", 255)] + rgb(255, 200, 150))])
    cue(sh, 2, "Annex only", 3, [("@ALL", [("dim", 10)]), ("P07", [("dim", 255), ("b", 255)]),
                                  ("P19", [("dim", 200), ("r", 255)]), ("P25", [("dim", 128), ("g", 255)])])
    return sh


def s7():
    sh = annex()
    save_show(sh, os.path.join(S, "shows", "annex.show"), os.path.join(CI, "shows", "annex.show"))
    sh = load(os.path.join(CI, "shows", "annex.show"))
    sc = "@0 GO\n@300 GO\n"
    w(os.path.join(CI, "scripts", "annex.txt"), sc)
    fb, log, an = M.render(sh, 600, sc, want_artnet=True)
    tw("s7_annex.sha256", M.sha(fb) + "\n", "frames: annex.show with scripts/annex.txt, 600 frames")
    tw("s7_annex_artnet.sha256", M.sha(an) + "\n", "ArtDmx packets of that run (5 universes)")
    tw("s7_annex_artnet_head.csv", artnet_head(an, 1265, 1290), "ArtDmx header fields of packets 1265-1289 (frames 253-257)")
    shb = load(os.path.join(CI, "shows", "hall.show"))
    fb, log, an = M.render(shb, 600, open(os.path.join(CI, "scripts", "hall-rehearsal.txt")).read(), want_artnet=True)
    tw("s7_hall_artnet.sha256", M.sha(an) + "\n", "ArtDmx packets of hall.show with hall-rehearsal.txt, 600 frames")


# ------------------------------------------------------------------ s9: show format 2

def gallery():
    sh = new_show("Gallery (format 2)", version=2)
    sh.universes += [("U1", 0, 0, 0), ("U2", 0, 0, 1)]
    add_type(sh, "SPOT16", ["dim:16", "pan:16", "tilt:16", "r", "g", "b"])
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    sp = add_fixtures(sh, "S", "SPOT16", "U1", 8)
    pa = add_fixtures(sh, "P", "PAR4", "U2", 8)
    add_group(sh, "SPOTS", sp)
    add_group(sh, "PARS", pa)
    sh.palettes = {"WARM": [("r", "#255"), ("g", "62.5%"), ("b", "#40")], "COOL": [("r", "10%"), ("g", "#120"), ("b", "100%")],
                   "CENTRE": [("pan", "50%"), ("tilt", "33.3%")]}
    sh.palette_order = ["WARM", "COOL", "CENTRE"]
    return sh


def gallery_cues(sh):
    def L(ch, tok, tgt):
        return (ch, M.parse_level(tok, sh.chwidth(sh.members(tgt)[0], ch), 2, 0))
    pal = lambda p, tgt: [L(c, v, tgt) for c, v in sh.palettes[p]]  # noqa: E731
    cue(sh, 1, "Hang", 2, [("@SPOTS", [L("dim", "75%", "@SPOTS")] + pal("WARM", "@SPOTS") + pal("CENTRE", "@SPOTS")),
                           ("@PARS", [L("dim", "#200", "@PARS")] + pal("COOL", "@PARS"))])
    cue(sh, 2, "Detail", 7.5, [("@SPOTS", [L("dim", "100%", "@SPOTS"), L("pan", "#1000", "@SPOTS"), L("tilt", "#65535", "@SPOTS")]
                                + pal("COOL", "@SPOTS")),
                               ("S03", [L("dim", "12.5%", "S03"), L("pan", "#40000", "S03")])],
        [("glow", "../effects/breathe.lua", "@SPOTS", "dim", [("period", "5"), ("peak", "250")])])
    cue(sh, 3, "Dark", 4, [("@PARS", [L("dim", "0.1%", "@PARS")])])


def s9():
    sh = gallery()
    gallery_cues(sh)
    text = save_show(sh, os.path.join(S, "shows", "gallery.show"), os.path.join(CI, "shows", "gallery.show"))
    # the writer keeps raw levels; the persona's file uses palettes and percent: write that by hand-style here
    pretty = text
    w(os.path.join(S, "shows", "gallery.show"), gallery_text())
    w(os.path.join(CI, "shows", "gallery.show"), gallery_text())
    sh = load(os.path.join(CI, "shows", "gallery.show"))
    sh_check = gallery()
    gallery_cues(sh_check)
    assert [c["entries"] for c in sh.cues] == [c["entries"] for c in sh_check.cues], "gallery text and model differ"
    sc = "@0 GO\n@200 GO\n@700 GO\n@800 BACK\n"
    w(os.path.join(CI, "scripts", "gallery.txt"), sc)
    fb, log, _ = M.render(sh, 1000, sc)
    tw("s9_gallery.sha256", M.sha(fb) + "\n", "frames: gallery.show (format 2) with scripts/gallery.txt, 1000 frames")
    tw("s9_gallery_16bit.csv", M.sample_csv(sh, fb, [("S01", "dim"), ("S01", "pan"), ("S01", "tilt"), ("S03", "dim"),
                                                    ("S03", "pan"), ("P01", "dim"), ("P01", "r")], every=5),
       "16-bit channels as 0-65535 (coarse*256+fine) every 5th frame")
    # upgrade
    for name in ("foyer", "hall"):
        s_ = load(os.path.join(CI, "shows", f"{name}.show"))
        tw(f"s9_{name}_upgraded.show", M.write_show(M.upgrade(s_)), f"`cuelite upgrade {name}.show` (format 2)")
    w(os.path.join(CI, "shows", "future.show"), M.write_show(load(os.path.join(CI, "shows", "foyer.show")))
      .replace("cuelite show 1", "cuelite show 3", 1))
    _ = pretty


def gallery_text():
    return """cuelite show 2
title "Gallery (format 2)"
universe U1 net 0 subnet 0 uni 0
universe U2 net 0 subnet 0 uni 1
type SPOT16 dim:16 pan:16 tilt:16 r g b
type PAR4 dim r g b
fixture S01 SPOT16 U1 1
fixture S02 SPOT16 U1 10
fixture S03 SPOT16 U1 19
fixture S04 SPOT16 U1 28
fixture S05 SPOT16 U1 37
fixture S06 SPOT16 U1 46
fixture S07 SPOT16 U1 55
fixture S08 SPOT16 U1 64
fixture P01 PAR4 U2 1
fixture P02 PAR4 U2 5
fixture P03 PAR4 U2 9
fixture P04 PAR4 U2 13
fixture P05 PAR4 U2 17
fixture P06 PAR4 U2 21
fixture P07 PAR4 U2 25
fixture P08 PAR4 U2 29
group SPOTS S01 S02 S03 S04 S05 S06 S07 S08
group PARS P01 P02 P03 P04 P05 P06 P07 P08
palette WARM r #255 g 62.5% b #40
palette COOL r 10% g #120 b 100%
palette CENTRE pan 50% tilt 33.3%
# the hang look: warm, centred
cue 1 "Hang" fade 2
  @SPOTS dim 75% WARM CENTRE
  @PARS dim #200 COOL
cue 2 "Detail" fade 7.5
  @SPOTS dim 100% pan #1000 tilt #65535 COOL
  S03 dim 12.5% pan #40000
  effect glow ../effects/breathe.lua @SPOTS dim period=5 peak=250
cue 3 "Dark" fade 4
  @PARS dim 0.1%
"""


# ------------------------------------------------------------------ s10: two stacks

def house():
    sh = new_show("House (two stacks)", version=2)
    sh.universes += [("U1", 0, 0, 0), ("U2", 0, 0, 1)]
    add_type(sh, "PAR4", ["dim", "r", "g", "b"])
    add_type(sh, "BAR5", ["dim", "r", "g", "b", "w"])
    foy = add_fixtures(sh, "F", "PAR4", "U1", 8)
    fac = add_fixtures(sh, "B", "BAR5", "U2", 12)
    add_group(sh, "FOYER", foy)
    add_group(sh, "FACADE", fac)
    add_group(sh, "DOOR", [foy[0], foy[1], fac[0], fac[1]])
    sh.stacks = ["foyer", "facade"]
    cue(sh, 1, "Foyer open", 3, [("@FOYER", [("dim", 200)] + rgb(255, 170, 80)), ("@DOOR", [("dim", 150)])], stack="foyer")
    cue(sh, 2, "Foyer talk", 5, [("@FOYER", [("dim", 90)] + rgb(255, 255, 255))],
        [("doorwave", "../effects/wave.lua", "@DOOR", "dim", [("speed", "0.5"), ("spread", "4")])], stack="foyer")
    cue(sh, 3, "Foyer out", 8, [], stack="foyer")
    cue(sh, 1, "Facade dusk", 10, [("@FACADE", [("dim", 120), ("w", 255)]), ("@DOOR", [("dim", 60), ("r", 40)])], stack="facade")
    cue(sh, 2, "Facade comet", 2, [("@FACADE", [("dim", 30), ("b", 255)])],
        [("comet", "../effects/comet.lua", "@FACADE", "dim", [("speed", "8")])], stack="facade")
    cue(sh, 3, "Facade night", 6, [("@FACADE", [("dim", 40)])], stack="facade")
    return sh


def s10():
    M.PRINT_REMOVED = True  # s10 comes after s8: effects no longer print
    sh = house()
    save_show(sh, os.path.join(S, "shows", "house.show"), os.path.join(CI, "shows", "house.show"))
    sh = load(os.path.join(CI, "shows", "house.show"))
    sc = "@0 GO foyer\n@0 GO facade\n@300 GO facade\n@500 GO foyer\n@700 GOTO facade 3\n@900 BACK foyer\n@1000 GO\n" \
         "@1100 GO foyer\n@1150 GO foyer\n"
    w(os.path.join(CI, "scripts", "house.txt"), sc)
    fb, log, an = M.render(sh, 1300, sc)
    tw("s10_house.sha256", M.sha(fb) + "\n", "frames: house.show (two stacks) with scripts/house.txt, 1300 frames")
    tw("s10_house_log.txt", norm_log(log), "its log")
    tw("s10_house_door.csv", M.sample_csv(sh, fb, [("F01", "dim"), ("F03", "dim"), ("B01", "dim"), ("B05", "dim"),
                                                  ("B01", "r")], every=4), "door and stack channels every 4th frame")
    sc1 = "@0 GO\n@200 GO\n@400 BACK\n"
    w(os.path.join(CI, "scripts", "house-v1style.txt"), sc1)
    fb, log, _ = M.render(sh, 600, sc1)
    tw("s10_house_v1style.sha256", M.sha(fb) + "\n", "house.show driven by a script without stack names (first stack)")
    tw("s10_house_v1style_log.txt", norm_log(log), "its log")


def main():
    tmp = tempfile.mkdtemp(prefix="cuegen-")
    try:
        M.LUAREF = build_luaref(tmp)
        for d in (CI, T):
            if os.path.isdir(d):
                shutil.rmtree(d)
        for d in ("shows", "scripts"):
            if os.path.isdir(os.path.join(S, d)):
                shutil.rmtree(os.path.join(S, d))
        shutil.copytree(os.path.join(S, "effects"), os.path.join(CI, "effects"))
        s1()
        s2()
        s3()
        s4()
        s5()
        s6()
        s7()
        s9()
        s10()
        w(os.path.join(T, "INDEX.json"), json.dumps(INDEX, indent=1, sort_keys=True) + "\n")
    finally:
        shutil.rmtree(tmp)
    print(f"truth files: {len(INDEX)}")


if __name__ == "__main__":
    main()
