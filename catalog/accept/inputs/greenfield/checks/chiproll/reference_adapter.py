# Reference CLI adapter for chiproll, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: chiproll
import hashlib, os, re, shutil, subprocess, sys

BUILD = "chmod +x chiproll"


def _b(ctx, *a, timeout=300): return ctx.run([os.path.join(ctx.src, "chiproll")] + [str(x) for x in a], timeout=timeout)
def smoke(ctx): return _b(ctx, "--help")
def _f(ctx, n): return os.path.join(ctx.out, n)
def _rd(f): return open(f, "rb").read() if os.path.exists(f) else b""
def _ok(r, t): return {"rc": 0, "err": r["err"] if r else "", "out": "", "result": t}
def _tool(tool, *a): return subprocess.run([sys.executable, "-I", tool] + [str(x) for x in a], capture_output=True, timeout=300).stdout.decode()
def _lines(r): return "exit %s: %s\n" % (r["rc"], " ".join(sorted(set(re.findall(r"(?m):(\d+): ", r["err"])), key=int)))
def _short(t): return "%d lines\n%s\n" % (len(t.splitlines()), hashlib.sha256(t.encode()).hexdigest())
def _rate(rate): return ["--rate", rate] if rate else []


def act_log(ctx, file, rate="", short="no"):
    t = ""
    for x in rate.split() or [""]:
        r = _b(ctx, "log", file, *_rate(x))
        if r["rc"]: return _ok(r, _lines(r))
        t += _short(r["out"]) if short == "yes" else r["out"]
    return _ok(r, t)


def act_logs(ctx, files, rates):
    t = ""
    for f in files.split(";"):
        for x in rates.split(): r = _b(ctx, "log", f, "--rate", x); t += r["out"] if r["rc"] == 0 else _lines(r)
    return _ok(r, t)


def act_wrong(ctx, file): r = _b(ctx, "log", file); return _ok(r, _lines(r))
def act_end(ctx, file, rate): r = _b(ctx, "log", file, *_rate(rate)); return _ok(r, "\n".join(r["out"].splitlines()[-1:]) + "\n" if r["rc"] == 0 else _lines(r))
def act_noted(ctx, file, what): r = _b(ctx, what, file, *(["-o", _f(ctx, "x")] if what != "time" else [])); return _ok(r, _lines(r))
def act_wav(ctx, file, what, tool, voice=""): o = _f(ctx, "a.wav"); r = _b(ctx, "wav", file, "-o", o, *(["--voice", voice] if voice else [])); return _ok(r, _tool(tool, "wav", o, what) if r["rc"] == 0 else _lines(r))
def act_wav_length(ctx, file, rate): o = _f(ctx, "a.wav"); r = _b(ctx, "wav", file, "-o", o, *_rate(rate)); b = _rd(o); i = b.find(b"data"); return _ok(r, "%d samples\n" % (int.from_bytes(b[i + 4:i + 8], "little") // int.from_bytes(b[32:34] or b"\1\0", "little")) if r["rc"] == 0 else _lines(r))


def act_times(ctx, songs):
    t = ""
    for s in songs.split(";"): f, _, x = s.partition("@"); r = _b(ctx, "time", f, *_rate(x)); t += r["out"] if r["rc"] == 0 else _lines(r)
    return _ok(r, t)


def _edit(ctx, song, keys):
    d = _f(ctx, "e"); os.makedirs(d, exist_ok=True); f = os.path.join(d, "song.roll"); shutil.copy(song, f); return d, _b(ctx, "edit", f, "--keys", keys, timeout=500)


def act_edit(ctx, song, keys, files, form="text"):
    """form: text, hash (one line for each file), short (one digest of the text)"""
    d, r = _edit(ctx, song, keys)
    if r["rc"]: return _ok(r, "exit %s: %s" % (r["rc"], r["err"][-300:]))
    P = [(n, _rd(os.path.join(d, n)).decode("utf-8", "replace") if os.path.exists(os.path.join(d, n)) else "not there\n") for n in files.split()]
    if form == "hash": return _ok(r, "".join("%s %s\n" % (n, hashlib.sha256(t.encode()).hexdigest()[:16]) for n, t in P))
    t = "".join("== %s\n%s" % p for p in P); return _ok(r, _short(t) if form == "short" else t)


def act_edit_log(ctx, song, keys, file):
    """the song before, and what the tracker saved, must give the same logs, and saving twice changes nothing"""
    a = [_b(ctx, "log", song, "--rate", x)["out"] for x in ("50", "60")]; d, r = _edit(ctx, song, keys); n = os.path.join(d, file); one = _rd(n)
    if [_b(ctx, "log", n, "--rate", x)["out"] for x in ("50", "60")] != a or len(a[0]) < 40: return _ok(r, "the saved song sounds different")
    s = _f(ctx, "s.keys"); open(s, "w").write(":save\n"); r = _b(ctx, "edit", n, "--keys", s); return _ok(r, "ok" if _rd(n) == one else "written twice, it changes")


def act_import(ctx, file, rates):
    o = _f(ctx, "i.roll"); r = _b(ctx, "import", file, "-o", o)
    if r["rc"]: return _ok(r, _lines(r) + ("a song was written\n" if os.path.exists(o) else ""))
    return act_log(ctx, o, rates)


def act_import_notes(ctx, files): return _ok(None, "".join("%s:%s\n" % (os.path.basename(f), n) for f in files.split(";") for n in dict.fromkeys(re.findall(r":(\d+): skipped", _b(ctx, "import", f, "-o", _f(ctx, "i.roll"))["err"]))))
def act_midi(ctx, file, tool): o = _f(ctx, "a.mid"); r = _b(ctx, "midi", file, "-o", o); return _ok(r, _tool(tool, "midi", o) if r["rc"] == 0 else _lines(r))


def act_pack(ctx, file, rate, limit, want, tool):
    o = _f(ctx, "a.bin"); r = _b(ctx, "pack", file, "--rate", rate, "-o", o)
    if r["rc"]: return _ok(r, _lines(r))
    t = _tool(tool, "pack", o, limit, want); m = re.search(r"packed (\d+)", r["out"]); return _ok(r, t if m and int(m[1]) == len(_rd(o)) else "it says: " + r["out"])


def act_pack_limit(ctx, file, limit): o = _f(ctx, "a.bin"); r = _b(ctx, "pack", file, "-o", o, "--limit", limit); return _ok(r, "exit %s, %s" % (r["rc"], "a file" if os.path.exists(o) else "no file"))
def act_unpack(ctx, files): return _ok(None, "".join((lambda r: r["out"] if r["rc"] == 0 else "exit %s\n" % r["rc"])(_b(ctx, "unpack", f)) for f in files.split(";")))


def act_upgrade(ctx, files):
    """for each song: which of the four lines the new one has, or what is wrong with it"""
    t = ""; r = None
    for f in files.split(";"):
        o = _f(ctx, "up.roll"); r = _b(ctx, "upgrade", f, "-o", o); s = _rd(o).decode("utf-8", "replace")
        same = r["rc"] == 0 and all((lambda a, b: a == b and len(a) > 40)(_b(ctx, "log", f, "--rate", x)["out"], _b(ctx, "log", o, "--rate", x)["out"]) for x in ("50", "60"))
        L = [l.strip() for l in s.split("\norder")[0].splitlines()]; t += "%s: %s\n" % (os.path.basename(f), " ".join(l for l in L if l.split(" ")[0] in ("pitch", "loudness", "vibrato", "start")) if same and L[:1] == ["chiproll 2"] else "another song")
    return _ok(r, t)


def act_roll(ctx, file, tool): o = _f(ctx, "r.png"); r = _b(ctx, "roll", file, "-o", o); return _ok(r, _tool(tool, "png", o, file) if r["rc"] == 0 else _lines(r))
def act_set(ctx, file, songs):
    """the set and its songs in one folder"""
    d = _f(ctx, "set"); os.makedirs(d); [shutil.copy(x, d) for x in [file] + songs.split(";")]; t = ""
    for x in ("60", "50"): r = _b(ctx, "set", os.path.join(d, os.path.basename(file)), "--rate", x); t += _short(r["out"]) if r["rc"] == 0 else _lines(r)
    return _ok(r, t)
