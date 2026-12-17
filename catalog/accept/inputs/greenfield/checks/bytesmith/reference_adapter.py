# Reference CLI adapter for bytesmith, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: build/bytesmith
import hashlib, os, re, shutil, subprocess, sys

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx): return os.path.join(ctx.src, "build", "bytesmith")
def _b(ctx, *a): return ctx.run([_exe(ctx)] + [str(x) for x in a], timeout=120)
def smoke(ctx): return _b(ctx, "--help")
def _f(ctx, n): return os.path.join(ctx.out, n)
def _rd(f): return open(f, "rb").read() if os.path.exists(f) else b""
def _ok(r, t): return {"rc": 0, "err": r["err"] if r else "", "out": "", "result": t}
def _tool(tool, *a, inp=None): return subprocess.run([sys.executable, tool] + [str(x) for x in a], input=inp, capture_output=True, timeout=300).stdout.decode()


def _lines(r):
    """exit code and the places named on stderr, each once"""
    s = set(re.findall(r"(?m)([\w.]+:\d+): ", r["err"])); return "exit %s: %s\n" % (r["rc"], " ".join(sorted(s, key=lambda x: (x.split(":")[0], int(x.split(":")[1])))))


def _objects(ctx, dir, names):
    """assembles copies with -c and removes the copies: the link must not need them"""
    d = _f(ctx, "src"); shutil.copytree(dir, d); o = []
    for n in names.split():
        o.append(_f(ctx, n + ".o")); r = _b(ctx, "asm", os.path.join(d, n), "-c", "-o", o[-1])
        if r["rc"]: return None, r
    shutil.rmtree(d); return o, r


def act_asm(ctx, file): o = _f(ctx, "a.m8"); r = _b(ctx, "asm", file, "-o", o); return _ok(r, _rd(o).hex() if r["rc"] == 0 else _lines(r))
def act_asm_run(ctx, file, tool, keys): o = _f(ctx, "a.m8"); r = _b(ctx, "asm", file, "-o", o); return _ok(r, _tool(tool, "run", o, keys) if r["rc"] == 0 else _lines(r))
def act_wrong(ctx, file, object): o = _f(ctx, "a.m8"); r = _b(ctx, "asm", file, *(["-c"] if object == "yes" else []), "-o", o); return _ok(r, _lines(r) + ("" if not os.path.exists(o) or r["rc"] == 0 else "and a file was written\n"))


def act_link(ctx, dir, names, show, tool=None):
    """show: hex | screen | lines | both (the two files a name is in)"""
    o, r = _objects(ctx, dir, names); m = _f(ctx, "l.m8")
    if o: r = _b(ctx, "link", *o, "-o", m)
    if show == "lines": return _ok(r, _lines(r))
    if show == "named": return _ok(r, "exit %s%s" % (r["rc"], "".join(" " + n for n in names.split() if n in r["err"])))
    if r["rc"]: return _ok(r, _lines(r))
    return _ok(r, _rd(m).hex() if show == "hex" else _tool(tool, "run", m))


def act_names(ctx, dir, names): o, r = _objects(ctx, dir, names); return _b(ctx, "names", *o) if o else _ok(r, _lines(r))


def act_size(ctx, file): o = _f(ctx, "a.m8"); r = _b(ctx, "asm", file, "-o", o); b = _rd(o); return _ok(r, "%d bytes\n%s\n" % (len(b), hashlib.sha256(b).hexdigest()) if r["rc"] == 0 else _lines(r))
def act_looks(ctx, file): r = _b(ctx, "asm", file, "-o", _f(ctx, "a.m8"), "--stats"); n = len(re.findall(r"(?mi)^\s+b(?:eq|ne|cc|cs|pl|mi|vc|vs)\s", open(file).read())); m = re.search(r"looks (\d+)", r["out"]); return _ok(r, "ok" if m and int(m[1]) <= 20 * n else "looks %s for %d branches" % (m and m[1], n))


def act_old(ctx, dir, names, more, show, tool):
    """sources from several folders, put into one"""
    d = _f(ctx, "in"); shutil.copytree(dir, d)
    for m in filter(None, more.split(";")): shutil.copy(m, d)
    o, r = _objects(ctx, d, names)
    if not o: return _ok(r, _lines(r))
    m = _f(ctx, "l.m8"); r = _b(ctx, "link", *o, "-o", m); return _ok(r, (_rd(m).hex() if show == "hex" else _tool(tool, "run", m)) if r["rc"] == 0 else _lines(r))


def act_convert(ctx, file, remark):
    n = _f(ctx, "new.s"); r = _b(ctx, "convert", file, "-o", n)
    if r["rc"]: return _ok(r, _lines(r))
    try: t = open(n, "rb").read().decode("utf-8")
    except UnicodeDecodeError: return _ok(r, "not UTF-8")
    if "\r" in t or "\x1a" in t: return _ok(r, "CR or $1A is left")
    if remark not in t: return _ok(r, "the remark is gone: " + remark)
    a = _f(ctx, "a.o"); b = _f(ctx, "b.m8"); r = _b(ctx, "asm", n, "-o", b); return _ok(r, _rd(b).hex() if r["rc"] == 0 else _lines(r))


def act_banks(ctx, file, n, live, dead, tool): o = _f(ctx, "a.m8b"); r = _b(ctx, "asm", file, "-o", o); return _ok(r, _tool(tool, "banks", o, n, live, dead) if r["rc"] == 0 else _lines(r))
def act_link_banks(ctx, dir, names, n, live, dead, tool): o, r = _objects(ctx, dir, names); m = _f(ctx, "l.m8b"); r = _b(ctx, "link", *o, "-o", m) if o else r; return _ok(r, _tool(tool, "banks", m, n, live, dead) if r["rc"] == 0 else _lines(r))
def act_dead(ctx, dir, names): o, r = _objects(ctx, dir, names); r = _b(ctx, "link", *o, "-o", _f(ctx, "l"), "--dead"); r["result"] = "".join(re.sub(r"^.*[\\/]", "", l) + "\n" for l in r["out"].splitlines()); return r
def act_exit(ctx, file): o = _f(ctx, "a"); r = _b(ctx, "asm", file, "-o", o); return _ok(r, "exit %s%s\n" % (r["rc"], " and a file was written" if os.path.exists(o) else ""))
def act_note(ctx, file): r = _b(ctx, "asm", file, "-o", _f(ctx, "a")); return _ok(r, _lines(r))
def act_tails(ctx, files): r = _b(ctx, "tails", *files.split(";")); r["result"] = "".join(re.sub(r"^.*[\\/]", "", l) + "\n" for l in r["out"].splitlines()); return r


def _game(ctx, game, n): d = _f(ctx, n); shutil.copytree(game, d); return d
def _edit(d, f, a, b, count=1):
    p = os.path.join(d, "src", f); t = open(p, encoding="utf-8").read(); assert a in t, (f, a); open(p, "w", encoding="utf-8", newline="").write(t.replace(a, b, count))
def _older(d, f, t): os.utime(os.path.join(d, "src", f), ns=(t, t))
def _stat(d, f): return os.stat(os.path.join(d, "src", f)).st_mtime_ns


def _change(d, what):
    if what == "nothing": return
    if what == "letter": _edit(d, "room05.s", "* СТЪЛБАТА", "* СТЪЛБИТЕ")
    elif what == "room": _edit(d, "room05.s", "go_N:   ldx #6", "go_N:   ldx #6\n        inc score")
    elif what == "bell": _edit(d, "bell.s", "'#'", "'*'")
    elif what == "bell_and_rooms": _edit(d, "bell.s", "'#'", "'*'"); _edit(d, "room05.s", "* СТЪЛБАТА", "* СТЪЛБИТЕ"); _edit(d, "room14.s", "* ", "# ")
    elif what == "defs": _edit(d, "defs.s", "score   = $12", "score   = $0212")
    elif what == "main": _edit(d, "main.s", "start:  lda #0", "start:  lda #0\n        nop\n        nop")
    elif what == "title": open(os.path.join(d, "src", "title.bin"), "ab").write(b"!")
    elif what == "dates":
        for i, f in enumerate(sorted(os.listdir(os.path.join(d, "src")))): _older(d, f, 10 ** 18 + i * 10 ** 12 * (-1) ** i)
    elif what == "secret": t = _stat(d, "room05.s"); _edit(d, "room05.s", "ldx #6", "ldx #7"); _older(d, "room05.s", t)
    elif what == "secret_include": t = _stat(d, "bell.s"); _edit(d, "bell.s", "'#'", "'*'"); _older(d, "bell.s", t)
    elif what == "unused_room": _edit(d, "main.s", "room17, room18\ntitle", "room01, room01\ntitle")
    elif what == "order": p = os.path.join(d, "game.proj"); t = open(p, encoding="utf-8").read().replace("source src/items.s\n", "") + "source src/items.s\n"; open(p, "w", encoding="utf-8").write(t)
    elif what == "forget": shutil.rmtree(os.path.join(d, ".smith"))
    elif what == "damage":
        for r, _, fs in os.walk(os.path.join(d, ".smith")):
            for i, f in enumerate(sorted(fs)):
                p = os.path.join(r, f); b = _rd(p); open(p, "wb").write(b[:len(b) // 2] if i % 3 == 0 else b"" if i % 3 == 1 else b[:len(b) // 2] + b"\x00\xff" + b[len(b) // 2 + 2:])
    elif what == "mistake": _edit(d, "room05.s", "        print name", "        prinz name")
    elif what == "no_mistake": _edit(d, "room05.s", "        prinz name", "        print name")
    else: raise ValueError(what)


def act_rebuild(ctx, game, steps):
    """steps: `what:assembled:pieces`, - for anything. After each the result must be that of a fresh copy"""
    g = _game(ctx, game, "g"); r = _b(ctx, "build", os.path.join(g, "game.proj")); out = os.path.join(g, "game.m8b")
    if r["rc"] or not _rd(out): return _ok(r, "the first build: " + _lines(r))
    for i, s in enumerate(steps.split()):
        what, n, pc = s.split(":"); before = _rd(out); _change(g, what); r = _b(ctx, "build", os.path.join(g, "game.proj"), "--stats"); f = _f(ctx, "f%d" % i); shutil.copytree(g, f, ignore=shutil.ignore_patterns(".smith", "game.m8b")); q = _b(ctx, "build", os.path.join(f, "game.proj"))
        if what == "mistake":
            if r["rc"] != 2 or _rd(out) != before: return _ok(r, "%s: exit %s, the program is %s" % (what, r["rc"], "the same" if _rd(out) == before else "another one"))
            continue
        if r["rc"]: return _ok(r, "%s: %s" % (what, _lines(r)))
        if _rd(out) != _rd(os.path.join(f, "game.m8b")): return _ok(r, what + ": other bytes than a fresh copy")
        m = re.search(r"assembled (\d+) of \d+, pieces written (\d+) of \d+", r["out"])
        if not m or (n != "-" and int(m[1]) > int(n)) or (pc != "-" and int(m[2]) > int(pc)): return _ok(r, "%s: %s" % (what, m[0] if m else "no --stats"))
    return _ok(r, "ok")


def act_play(ctx, game, keys, tool): g = _game(ctx, game, "g"); r = _b(ctx, "build", os.path.join(g, "game.proj")); return _ok(r, _tool(tool, "run", os.path.join(g, "game.m8b"), keys) if r["rc"] == 0 else _lines(r))
def act_stranger(ctx, game): g = _game(ctx, game, "g"); _b(ctx, "build", os.path.join(g, "game.proj")); h = _game(ctx, game, "h"); _change(h, "room"); _change(h, "bell"); k = _f(ctx, "k"); shutil.copytree(h, k); shutil.copytree(os.path.join(g, ".smith"), os.path.join(h, ".smith")); r = _b(ctx, "build", os.path.join(h, "game.proj")); _b(ctx, "build", os.path.join(k, "game.proj")); return _ok(r, "ok" if _rd(os.path.join(h, "game.m8b")) == _rd(os.path.join(k, "game.m8b")) != b"" else "what another folder remembered was believed")
def act_why(ctx, game): g = _game(ctx, game, "g"); _b(ctx, "build", os.path.join(g, "game.proj")); _change(g, "bell_and_rooms"); return _b(ctx, "build", os.path.join(g, "game.proj"), "--why")
def act_map(ctx, game, proj, lines, tool): g = _game(ctx, game, "g"); b = _b(ctx, "build", os.path.join(g, proj)); r = _b(ctx, "map", os.path.join(g, proj)); r["result"] = _tool(tool, "map", os.path.join(g, proj.replace(".proj", ".m8b")), lines, inp=r["out"].encode()) if b["rc"] == 0 else _lines(b); return r


def act_where(ctx, game, proj):
    """asks for an address in the middle of every seventh line of the map, and for one where nobody is"""
    g = _game(ctx, game, "g"); p = os.path.join(g, proj); _b(ctx, "build", p); L = [l for l in _b(ctx, "map", p)["out"].splitlines() if not l.startswith("total")]; bad = [] if len(L) > 10 else ["no map"]
    for l in L[::7] + L[-1:]:
        a, f = l.split()[:2]; x, y = (int(v, 16) for v in f.split("-")); r = _b(ctx, "where", p, ("" if a == "main" else a[4:] + ":") + "%04X" % ((x + y + 1) // 2))
        if r["out"].strip() != l: bad.append("%s: %s" % (l, r["out"].strip()))
    r = _b(ctx, "where", p, "0200"); bad += [] if (r["rc"], r["out"].strip()) == (1, "nobody is there") else ["0200: " + r["out"]]; return _ok(r, "; ".join(bad[:4]) or "ok")


def act_squeeze(ctx, file, limit, keys, tool):
    o = _f(ctx, "small.m8"); r = _b(ctx, "squeeze", file, "-o", o)
    if r["rc"]: return _ok(r, _lines(r))
    t = _tool(tool, "squeeze", file, o, limit, keys); return _ok(r, t if "%d bytes, now %d" % (len(_rd(file)), len(_rd(o))) in r["out"] else "it says " + r["out"])


def act_tape(ctx, file, tool): o = _f(ctx, "t.wav"); r = _b(ctx, "tape", file, "-o", o); return _ok(r, _tool(tool, "tape", o, file) if r["rc"] == 0 else _lines(r))
