# Reference CLI adapter for cardcalc, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: build/kidlat
import os, re, sys, shutil, signal, subprocess, time

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx): return os.path.join(ctx.src, "build", "kidlat")
def _k(ctx, *a, env=None): return ctx.run([_exe(ctx)] + [str(x) for x in a], timeout=300, **({"env": env} if env else {}))
def smoke(ctx): return _k(ctx, "--help")
def _f(ctx, n): return os.path.join(ctx.out, n)
def _lines(f): return [l for l in open(f, encoding="utf-8").read().split("\n") if l]
def _prog(ctx, n): return n if os.path.isabs(n) else os.path.join(ctx.src, n)


def act_each(ctx, rows, cmd, dir=""):
    """rows: one line per run: keys, or `program TAB keys`; a program is a path inside the project, or a name in dir"""
    o = []
    for l in _lines(rows):
        p, k = l.split("\t") if "\t" in l else ("", l); a = [k] + (["--prog", _where(ctx, p, dir)] if p else []); r = _k(ctx, cmd, *a); o.append(r["out"] if cmd != "inside" else next((x[3:] + "\n" for x in r["out"].split("\n") if x.startswith("X  ")), "exit %s\n" % r["rc"]))
    return {"rc": 0, "err": r["err"], "out": "", "result": "".join(o)}


def _where(ctx, p, dir): return os.path.join(dir, os.path.basename(p)) if "check_inputs" in p else os.path.join(ctx.src, p[8:] if p.startswith("samples/") else p)


def act_keyfile(ctx, file): return _k(ctx, "keys", "--file", file, "--all")
def act_refuse(ctx, file, prog): r = _k(ctx, "keys", *(["1", "--prog", file] if prog == "yes" else ["--file", file])); n = re.escape(os.path.basename(file)); r["result"] = " ".join(re.findall(r"(?m)(?:^|[\\/])%s:(\d+):" % n, r["err"])); return r
def act_refuse_key(ctx, keys): r = _k(ctx, "keys", keys); r["result"] = r["err"] + r["out"]; return r
def act_inside(ctx, keys, prog): return _k(ctx, "inside", keys, *(["--prog", prog] if prog else []))
def act_forever(ctx, prog): r = _k(ctx, "keys", "0 A", "--prog", prog); r["result"] = r["err"].strip(); return r


def act_card_write(ctx, steps, programs):
    """steps divided by |: `SIDE program NAME` or `SIDE keys ...`"""
    f = _f(ctx, "n.card")
    for s in steps.split("|"):
        side, what, *rest = s.split(); r = _k(ctx, "card", "write", f, "--side", side, *(["--prog", os.path.join(programs, rest[0] + ".prog")] if what == "program" else ["--keys", " ".join(rest)]))
        if r["rc"]: return r
    r["result"] = open(f, "rb").read().hex(); return r


def act_card_list(ctx, card): a = _k(ctx, "card", "list", card, "--side", 1); b = _k(ctx, "card", "list", card, "--side", 2); b["result"] = a["out"] + b["out"]; return b
def act_card_use(ctx, first, second): a = _k(ctx, "inside", "C", "--card", first); b = _k(ctx, "keys", "B RCL 19", "--card", second, "--card", first, "--all"); b["result"] = a["out"] + b["out"]; return b
def act_card_bad(ctx, card): r = _k(ctx, "keys", "1", "--card", card); r["result"] = (re.search(r"ERROR \d", r["out"] + r["err"]) or ["-"])[0]; return r


def _tape(ctx, keys, prog, trace): t = _f(ctx, "tape.txt"); r = _k(ctx, "keys", keys, "--tape", t, *(["--prog", prog] if prog else []), *(["--trace"] if trace else [])); return (open(t).read() if os.path.exists(t) else "(no tape)\n"), r


def act_tapes(ctx, rows, dir):
    o = ""
    for i, l in enumerate(_lines(rows)): p, tr, k = l.split("\t"); t, r = _tape(ctx, k, "" if p == "-" else _where(ctx, p, dir), tr == "trace"); o += "== %d\n%s" % (i + 1, t)
    return {"rc": 0, "err": r["err"], "out": "", "result": o}


def act_convert(ctx, file, name): f = _f(ctx, name); b = open(file, "rb").read(); r = _k(ctx, "convert", file, "--out", f); r["result"] = r["out"] + open(f, "rb").read().decode() if r["rc"] == 0 and open(file, "rb").read() == b else "-"; return r
def act_convert_again(ctx, file): f = _f(ctx, "there"); open(f, "w").write("mine"); r = _k(ctx, "convert", file, "--out", f); r["result"] = open(f).read(); return r


def _pull(ctx, card, n, side, what): f = _f(ctx, "p%s.card" % n); shutil.copy(card, f); r = _k(ctx, "card", "write", f, "--side", side, *what, "--pull", n); return f, r


def act_pulls(ctx, card, prog, show):
    o = ""
    for n in range(27):
        f, w = _pull(ctx, card, n, 1, ["--prog", prog])
        if w["rc"] != 5: return {"rc": 0, "err": w["err"], "out": "", "result": "--pull %d: exit %s" % (n, w["rc"])}
        if show == "look": o += _k(ctx, "card", "look", f)["out"]; continue
        r = _k(ctx, "keys", "50000 A", "--card", f); l = _k(ctx, "card", "list", f, "--side", 1); s = (re.search(r"pulled: [^\n]*|ERROR 3", r["err"] + r["out"]) or ["-"])[0]; o += "%d: exit %s, %s, %d steps\n" % (n, r["rc"], s, len(l["out"].splitlines()))
    return {"rc": 0, "err": "", "out": "", "result": o}


def act_pulled_registers(ctx, card):
    o = ""
    for n in (0, 1, 2, 13, 20, 21, 24, 25): f, _ = _pull(ctx, card, n, 2, ["--keys", "1 STO 00 2 STO 07 3 STO 08 4 STO 11 5 STO 12 6 STO 19"]); r = _k(ctx, "keys", "RCL 00 RCL 07 RCL 11 RCL 12 RCL 19", "--card", f, "--all"); o += "%d: %s\n" % (n, r["out"].replace("\n", " ").replace("\t", "=") if r["rc"] == 0 else "ERROR 3")
    return {"rc": 0, "err": "", "out": "", "result": o}


def act_mixed(ctx, card, prog): return _k(ctx, "inside", "8 A 5 B", "--prog", prog, "--card", card)
def act_look(ctx, card): a = _k(ctx, "card", "look", card); b = _k(ctx, "card", "list", card, "--side", 1); b["result"] = a["out"] + b["out"]; return b


def act_killed(ctx, card, prog, times):
    """writes with --motor and kills the program after so many ms; the file must be one of the states --pull makes, or between the 4 and the 9 bytes of one"""
    old = open(card, "rb").read(); full = _f(ctx, "full.card"); shutil.copy(card, full); _k(ctx, "card", "write", full, "--side", 1, "--prog", prog); ok = {old, open(full, "rb").read()}
    for n in range(27): ok.add(open(_pull(ctx, card, n, 1, ["--prog", prog])[0], "rb").read())
    for n in range(1, 27): ok.add(_whole(ctx, card, full, n))
    bad = []; part = 0
    for t in times.split():
        f = _f(ctx, "k%s.card" % t); shutil.copy(card, f); p = subprocess.Popen([_exe(ctx), "card", "write", f, "--side", "1", "--prog", prog, "--motor"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); time.sleep(int(t) / 1000)
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait(); b = open(f, "rb").read(); part += b not in (old, open(full, "rb").read())
        if b not in ok: bad.append("after %s ms the card is in no state of the manual (%d bytes)" % (t, len(b)))
    return {"rc": 0, "err": "", "out": "", "result": "; ".join(bad) or ("ok" if part >= 2 else "never interrupted: --motor does not take its time")}


def _whole(ctx, card, full, n):
    """the state after exactly n complete writings, put together from the old and the finished card"""
    a, b = bytearray(open(card, "rb").read()), open(full, "rb").read(); h = bytearray(b[:9]); h[4] = 255; h[8] = (sum(h[:8]) + h[5]) % 256; a[:9] = h
    if n > 1: a[9:9 * n] = b[9:9 * n]
    return bytes(a)


def act_check(ctx, folder):
    r = ctx.run([_exe(ctx), "check"] + [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith(".prog")], timeout=120); r["result"] = "".join(re.sub(r"^.*[\\/]", "", re.sub(r"(:\d+: \w+).*", r"\1", l)) + "\n" for l in r["out"].splitlines()); return r


def act_same(ctx, folder):
    o = ""
    for n in ("one", "same", "crossed", "joined", "short", "letter"): r = _k(ctx, "same", os.path.join(folder, "one.prog"), os.path.join(folder, n + ".prog")); o += "%s: %s" % (n, r["out"])
    return {"rc": 0, "err": r["err"], "out": "", "result": o}


def act_steps(ctx, prog, script): return _k(ctx, "steps", "--prog", prog, "--script", script)
def act_steps_again(ctx, prog, script): r = _k(ctx, "steps", "--prog", prog, "--script", script, "--stats"); m = re.search(r"(?m)^again (\d+)$", r["out"]); r["result"] = "ok" if m and int(m[1]) <= 20000 else "again %s" % (m and m[1]); return r


def act_shorten(ctx, prog, limit, uses=None):
    """how many steps, and the same displays, tape and registers for every use"""
    f = _f(ctx, "new.prog"); r = _k(ctx, "shorten", prog, "--out", f)
    if r["rc"]: return r
    n = len([l for l in open(f) if l.split("#")[0].strip()]); o = ""
    if uses:
        for u in _lines(uses): t, a = _tape(ctx, u, f, False); a = _k(ctx, "keys", u, "--prog", f, "--all"); o += "== %s\n%s-- tape\n%s-- inside\n%s" % (u, a["out"], t, _k(ctx, "inside", u, "--prog", f)["out"])
        r["result"] = o
    else: r["result"] = "ok" if n <= int(limit) and re.search(r"now %d\b" % n, r["out"]) else "%d steps, %s allowed; it says %s" % (n, limit, r["out"].strip())
    return r
