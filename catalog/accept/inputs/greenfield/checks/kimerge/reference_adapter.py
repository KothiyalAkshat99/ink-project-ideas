# Reference adapter for kimerge against the commands in the person's docs. A worked example: the real one is written
# against the product as built. What is in a board is read by check_inputs/tools/km.py, never by the product.
import os
import re
import shutil

BUILD = "cargo build --release --offline"


def _exe(ctx):
    return os.path.join(ctx.src, "target", "release", "kimerge")


def _run(ctx, *a, **k):
    return ctx.run([_exe(ctx)] + [str(x) for x in a], **k)


def _tool(ctx, tools, name, *a, **k):
    r = ctx.run(["python3", os.path.join(tools, name)] + [str(x) for x in a], **k)
    return r["out"] if r["rc"] == 0 else "tool failed: " + r["err"][-300:]


def _ok(text):
    return {"rc": 0, "out": text, "err": "", "result": text.rstrip("\n") + "\n"}


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _read(p):
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return f.read()


def smoke(ctx):
    return _run(ctx, "show")


def act_show(ctx, file, how):
    r = _run(ctx, "show", file, *([how] if how else []))
    r["result"] = r["out"] if r["rc"] == 0 else _all(r)
    return r


_PARTS = re.compile(r"everything moved |net .* is (now .*|new|gone)$|\S+ is (new: |gone$|now called )|\S+: (value |footprint |moved |turned |\d+ other change)|\S+ pad \S+: net |no changes$")


def act_diff(ctx, old, new, what="all"):
    """what: parts = only the lines about nets and parts"""
    r = _run(ctx, "diff", old, new)
    r["result"] = r["out"] if r["rc"] == 0 else _all(r)
    if r["rc"] == 0 and what == "parts":
        return _ok("\n".join(x for x in r["out"].split("\n") if _PARTS.match(x)))
    return r


def act_take(ctx, frm, parts, into, how, tools):
    o = os.path.join(ctx.out, "taken.kicad_pcb")
    a = ["take", frm, "--parts", parts] + how.split() + ["--into", into, "--out"]
    r = _run(ctx, *a, o)
    if r["rc"]:
        return _ok(f"exit {r['rc']} file={'yes' if os.path.exists(o) else 'no'}\n{r['err']}")
    if "--as" in how:
        o2 = os.path.join(ctx.out, "again.kicad_pcb")
        _run(ctx, *a, o2)
        names = how.split()[how.split().index("--as") + 1]
        s = _tool(ctx, tools, "km.py", "copies", frm, into, o, parts, names)
        return _ok(s + f"again={'same' if _read(o) == _read(o2) else 'other'}\n")
    return _ok(_tool(ctx, tools, "km.py", "kept", into, o, parts) + _tool(ctx, tools, "km.py", "dump", o))


def _place(ctx, name, folder, ext, rules="", swap=False):
    d = os.path.join(ctx.out, name)
    os.makedirs(d)
    for x, y in (("base", "base"), ("ours", "theirs" if swap else "ours"), ("theirs", "ours" if swap else "theirs")):
        shutil.copyfile(os.path.join(folder, f"{x}.{ext}"), os.path.join(d, f"{y}.{ext}"))
    if rules:
        shutil.copyfile(rules, os.path.join(d, "kimerge.rules"))
    return d


def _merge(ctx, d, ext, *more):
    r = _run(ctx, "merge", f"base.{ext}", f"ours.{ext}", f"theirs.{ext}", f"board.{ext}", *more, cwd=d)
    f = os.path.join(d, f"ours.{ext}")
    return r, f


def act_merge(ctx, folder, ext, tools, rules=""):
    d = _place(ctx, "one", folder, ext, rules)
    r, f = _merge(ctx, d, ext)
    c = f + ".conflicts"
    s = f"exit {r['rc']}\n{r['err']}"
    if os.path.exists(c):
        s += _tool(ctx, tools, "km.py", "conflicts", c)
    return _ok(s + _tool(ctx, tools, "km.py", "dump", f))


def act_both_ways(ctx, folder, ext, tools):
    """who merges whom is all the same"""
    (r1, f1), (r2, f2) = (_merge(ctx, _place(ctx, n, folder, ext, "", w), ext) for n, w in (("one", False), ("two", True)))
    if r1["rc"] != r2["rc"]:
        return _ok(f"exit {r1['rc']} and {r2['rc']}")
    if r1["rc"] == 0:
        return _ok("exit 0 " + ("the same bytes" if _read(f1) == _read(f2) else "other bytes"))
    return _ok(f"exit {r1['rc']} " + _tool(ctx, tools, "km.py", "swap", f1 + ".conflicts", f2 + ".conflicts"))


def _answer(f, takes):
    W, i, out = {"o": "ours", "t": "theirs", "b": "base", "-": ""}, 0, []
    with open(f + ".conflicts", encoding="utf-8") as h:
        for ln in h.read().split("\n"):
            if ln.split(" ")[0] == "take":
                w = W[takes[i % len(takes)]]
                ln = ("take " + w).rstrip()
                i += 1
            out.append(ln)
    with open(f + ".conflicts", "w", encoding="utf-8") as h:
        h.write("\n".join(out))


def act_settle(ctx, folder, ext, takes, tools):
    """merge, answer, settle; and the same the other way round with the other answers"""
    out = []
    for n, w, tk in (("one", False, takes), ("two", True, takes.translate(str.maketrans("ot", "to")))):
        r, f = _merge(ctx, _place(ctx, n, folder, ext, "", w), ext)
        _answer(f, tk)
        r = _run(ctx, "settle", os.path.basename(f), cwd=os.path.dirname(f))
        if r["rc"] or os.path.exists(f + ".conflicts"):
            return _ok(f"settle: exit {r['rc']} {r['err']}")
        out.append(_tool(ctx, tools, "km.py", "dump", f))
    return _ok(out[0] + ("" if out[0] == out[1] else "the other way round it is another board\n"))


def act_settle_open(ctx, folder, ext, takes):
    """not everything answered"""
    r, f = _merge(ctx, _place(ctx, "one", folder, ext), ext)
    _answer(f, takes)
    was = _read(f), _read(f + ".conflicts")
    r = _run(ctx, "settle", os.path.basename(f), cwd=os.path.dirname(f))
    return _ok(f"exit {r['rc']} as before={'yes' if (_read(f), _read(f + '.conflicts')) == was else 'no'}\n{r['err']}")


def act_git(ctx, folder, ext, tools):
    """a real git repository with kimerge as its merge driver"""
    return _ok(_tool(ctx, tools, "gitmerge.py", _exe(ctx), *(os.path.join(folder, f"{x}.{ext}") for x in ("base", "ours", "theirs")), f"sunbox.{ext}"))


def act_recheck(ctx, base, ours, theirs, merged):
    r = _run(ctx, "recheck", base, ours, theirs, merged)
    return _ok(f"exit {r['rc']}\n{_all(r)}")


def act_pending(ctx, folder):
    r = _run(ctx, "pending", folder)
    return _ok(f"exit {r['rc']}\n{_all(r)}")


def act_back(ctx, file, tools):
    o = os.path.join(ctx.out, "back." + file.split(".")[-1])
    r = _run(ctx, "back", file, "--out", o)
    if r["rc"]:
        return _ok(f"exit {r['rc']} file={'yes' if os.path.exists(o) else 'no'}\n{r['err']}")
    return _ok(_tool(ctx, tools, "km.py", "dump", o))


def act_compared(ctx, tools, seed, n):
    """a big board made on the spot, --stats"""
    d = os.path.join(ctx.out, "big")
    _tool(ctx, tools, "big.py", d, seed, n)
    r, f = _merge(ctx, d, "kicad_pcb", "--stats")
    last = (r["err"].strip().split("\n") or [""])[-1]
    return _ok(last.partition("compared=")[2].strip() or "no number")


def act_again(ctx, folder, other, takes, tools, forget=""):
    """settle a merge, then get the same questions again: in the same folder, once the same way round and once the other one; `other`: a later commit"""
    e = "kicad_pcb"
    d = _place(ctx, "one", folder, e)
    r, f = _merge(ctx, d, e)
    _answer(f, takes)
    _run(ctx, "settle", os.path.basename(f), cwd=d)
    first = _tool(ctx, tools, "km.py", "dump", f)
    out = []
    if forget:
        r = _run(ctx, "forget", *forget.split(), cwd=d)
        out.append(f"forget exit {r['rc']}")
    for n, fo, sw in (("again", folder, False), ("other way round", folder, True)) + ((("next commit", other, False),) if other else ()):
        shutil.rmtree(os.path.join(ctx.out, "two"), ignore_errors=True)
        d2 = _place(ctx, "two", fo, e, "", sw)
        shutil.copyfile(os.path.join(d, "kimerge.settled"), os.path.join(d2, "kimerge.settled"))
        r, f2 = _merge(ctx, d2, e)
        s = f"{n}: exit {r['rc']}\n{r['err']}"
        if fo == folder and r["rc"] == 0:
            s += "the same board\n" if _tool(ctx, tools, "km.py", "dump", f2) == first else "another board\n"
        out.append(s)
    return _ok("\n".join(out))


def act_cat(ctx, a, b, tools):
    """Seun's and Halima's answers put together with cat"""
    e, parts = "kicad_pcb", b""
    for n, fo, tk in (("a", a, "o"), ("b", b, "t")):
        d = _place(ctx, n, fo, e)
        r, f = _merge(ctx, d, e)
        _answer(f, tk)
        _run(ctx, "settle", os.path.basename(f), cwd=d)
        parts += _read(os.path.join(d, "kimerge.settled")) or b""
    out = []
    for n, fo in (("c", a), ("d", b)):
        d = _place(ctx, n, fo, e)
        with open(os.path.join(d, "kimerge.settled"), "wb") as h:
            h.write(parts)
        r, f = _merge(ctx, d, e)
        out.append(f"exit {r['rc']} {sum('again' in x for x in r['err'].split(chr(10)))} again")
    return _ok("\n".join(out))


def act_broken(ctx, folder, good, tools):
    """every broken file as BASE, OURS and THEIRS, and for show and diff"""
    L, n = [], 0
    for name in sorted(os.listdir(folder)):
        for which in ("base", "ours", "theirs"):
            n += 1
            d = os.path.join(ctx.out, f"t{n}")
            os.makedirs(d)
            for x in ("base", "ours", "theirs"):
                shutil.copyfile(os.path.join(folder, name) if x == which else os.path.join(good, x + ".kicad_pcb"), os.path.join(d, x + ".kicad_pcb"))
            was = _read(os.path.join(d, "ours.kicad_pcb"))
            r, f = _merge(ctx, d, "kicad_pcb")
            if r["rc"] != 2 or _read(f) != was or sorted(os.listdir(d)) != ["base.kicad_pcb", "ours.kicad_pcb", "theirs.kicad_pcb"] or len(r["err"].strip().split("\n")) != 1 or f"{which}.kicad_pcb: " not in r["err"] and name != "sheet.kicad_pcb":
                L.append(f"{name} as {which}: exit {r['rc']} {r['err'][:80]!r}")
            shutil.rmtree(d, ignore_errors=True)
        if name != "sheet.kicad_pcb":
            p = os.path.join(folder, name)
            for r in (_run(ctx, "show", p), _run(ctx, "diff", os.path.join(good, "base.kicad_pcb"), p)):
                if r["rc"] != 2 or r["out"]:
                    L.append(f"{name}: show or diff, exit {r['rc']}")
    return _ok("\n".join(L[:6]) or "all refused, nothing written")


def act_refused(ctx, command, file, more=""):
    r = _run(ctx, command, *([more] if more else []), file)
    return _ok(f"exit {r['rc']} lines={len(r['err'].strip().split(chr(10)))} out={'yes' if r['out'] else 'no'}\n{r['err']}")


def act_fuzz(ctx, folder, tools, seed, n):
    return _ok(_tool(ctx, tools, "fuzz.py", _exe(ctx), *(os.path.join(folder, x + ".kicad_pcb") for x in ("base", "ours", "theirs")), seed, n))


def act_light(ctx, what, folder, tools):
    f = [os.path.join(folder, "board.kicad_pcb")] if what == "settle" else [os.path.join(folder, x + ".kicad_pcb") for x in ("base", "ours", "theirs")]
    return _ok(_tool(ctx, tools, "light.py", _exe(ctx), what, *f))


def act_check(ctx, files):
    """the folder names off"""
    r = _run(ctx, "check", *files.split(" "))
    s = r["out"]
    for p in files.split(" "):
        s = s.replace(p, os.path.basename(p))
    return _ok(f"exit {r['rc']}\n{s}")


def act_screen(ctx, folder, keys, tools, end=False, small="yes"):
    d = os.path.join(ctx.out, "s")
    shutil.copytree(folder, d)
    r = _run(ctx, "settle", "sunbox.kicad_pcb", "--screen", "--keys", keys, "--dump", "dump", cwd=d)
    if not end:
        s = (_read(os.path.join(d, "dump")) or _all(r).encode()).decode("utf-8", "replace")
        if small != "yes":                              # without the small map in rows 18 to 22
            s = "\n".join("" if 17 <= i % 25 <= 21 else x for i, x in enumerate(s.split("\n")))
        return _ok(s)
    f = os.path.join(d, "sunbox.kicad_pcb")
    c = f + ".conflicts"
    return _ok((_tool(ctx, tools, "km.py", "conflicts", c) if os.path.exists(c) else "settled\n") + _tool(ctx, tools, "km.py", "dump", f))
