# Reference CLI adapter for foleybox, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: build/foley
import os, re, sys, shutil

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx): return os.path.join(ctx.src, "build", "foley")
def _f(ctx, *a): return ctx.run([_exe(ctx)] + [str(x) for x in a], timeout=600)
def smoke(ctx): return _f(ctx, "--help")
def _t(ctx, tool, *a): return ctx.run([sys.executable, "-I", tool] + [str(x) for x in a], timeout=600)["out"].strip()
def _p(ctx, n): return os.path.join(ctx.out, n)
def _bytes(p): return open(p, "rb").read() if os.path.exists(p) else b"no file " + p.encode()


def _patch(ctx, name, text):
    """text: lines divided by `;`"""
    p = _p(ctx, name + ".foley"); open(p, "w").write("".join(l.strip() + "\n" for l in text.split(";"))); return p


def _render(ctx, name, text, seed=0, tag=""):
    o = _p(ctx, name + tag + ".wav"); r = _f(ctx, "render", _patch(ctx, name, text), "--out", o, "--seed", seed); return o, r


def act_sound(ctx, patch, tool, ask):
    o, r = _render(ctx, "a", patch)
    if r["rc"] == 0: r["result"] = _t(ctx, tool, *[o if x == "@" else x for x in ask.split()])
    return r


def act_pair(ctx, first, second, seeds, tool, ask):
    s = seeds.split(); a, r = _render(ctx, "a", first, s[0]); b, q = _render(ctx, "b", second, s[1])
    if r["rc"] == 0 == q["rc"]: r["result"] = _t(ctx, tool, *[{"@1": a, "@2": b}.get(x, x) for x in ask.split()])
    return r


def act_three(ctx, one, two, three, tool): P = [_render(ctx, n, t) for n, t in zip("abc", (one, two, three))]; r = P[-1][1]; r["result"] = _t(ctx, tool, "curve", *[p[0] for p in P]); return r


def act_mistakes(ctx, file):
    o = []
    for i, l in enumerate(open(file).read().splitlines()):
        w, r = _render(ctx, "bad", l); m = re.search(r"bad\.foley:(\d+):", r["err"]); o.append("%s%s" % (m[1] if m and r["rc"] == 2 else "exit %s" % r["rc"], "+file" if os.path.exists(w) else ""))
    r["rc"] = 0; r["result"] = " ".join(o); return r


def act_spread(ctx, plain, varied, what, percent, tool):
    P = [_render(ctx, "plain", plain)[0]]; v = _patch(ctx, "v", varied)
    for s in range(1, 41): o = _p(ctx, "v%d.wav" % s); r = _f(ctx, "render", v, "--out", o, "--seed", s); P.append(o)
    r["result"] = _t(ctx, tool, "spread", what, percent, *P); return r


def act_orders(ctx, patches, seed):
    """every patch alone, all in one command, all backwards: the same files"""
    F = sorted(os.path.join(patches, f) for f in os.listdir(patches)); one = {}
    for f in F: n = os.path.basename(f)[:-6]; r = _f(ctx, "render", f, "--out", _p(ctx, n + ".wav"), "--seed", seed); one[n] = _bytes(_p(ctx, n + ".wav"))
    bad = []
    for k, L in enumerate((F, F[::-1], F[5:9])):
        d = _p(ctx, "d%d" % k); r = _f(ctx, "render", *L, "--out-dir", d, "--seed", seed); bad += [n for n in os.listdir(d) if _bytes(os.path.join(d, n)) != one[n[:-4]]] + ["missing"] * (len(os.listdir(d)) != len(L))
    r["result"] = "all the same" if not bad else "others: " + " ".join(bad); return r


def act_play(ctx, script, patches, tool, stats):
    d = _p(ctx, "single"); os.makedirs(d)
    for p, s in sorted({(w[1], w[2]) for w in map(str.split, open(script))}): _f(ctx, "render", os.path.join(patches, p + ".foley"), "--out", os.path.join(d, p + "_" + s + ".wav"), "--seed", s)
    o = _p(ctx, "mix.wav"); r = _f(ctx, "play", script, "--patches", patches, "--out", o, *(["--stats"] if stats == "yes" else [])); st = _p(ctx, "stats.txt"); open(st, "w").write(r["err"] if stats == "yes" else "stats: voices=%d stolen=0 dropped=0 work=1" % _most(script, d))
    if r["rc"] == 0: r["result"] = _t(ctx, tool, "mix", script, d, o, st)
    return r


def _most(script, d):
    E = [(int(w[0]) * 32, (os.path.getsize(os.path.join(d, w[1] + "_" + w[2] + ".wav")) - 44) // 2) for w in map(str.split, open(script))]; return max(sum(t <= x < t + n for t, n in E) for x, _ in E)


def act_long_play(ctx, script, patches): return _f(ctx, "play", script, "--patches", patches, "--out", _p(ctx, "long.wav"))
def act_allocations(ctx, short, long, patches, tool): r = {"rc": 0, "err": "", "out": ""}; r["result"] = _t(ctx, tool, "allocs", _exe(ctx), short, long, "--patches", patches); return r


def act_bank(ctx, patches, names, limit, extra):
    """names: patches of the folder to take (or all); extra: one more patch, `name=text`, or ''"""
    d = _p(ctx, "set"); os.makedirs(d)
    for f in os.listdir(patches):
        if names == "all" or f[:-6] in names.split(): shutil.copy(os.path.join(patches, f), d)
    if extra: n, t = extra.split("=", 1); p = _patch(ctx, n, t); shutil.move(p, d)
    o = _p(ctx, "b.fbk"); r = _f(ctx, "bank", d, "--out", o, *(["--limit", limit] if limit else [])); r["result"] = r["out"].strip() + "\n" + _bytes(o).hex() if os.path.exists(o) else "no file"; return r


def act_bank_list(ctx, bank): return _f(ctx, "bank", "--list", bank)


def act_bank_play(ctx, script, bank, patches):
    """bank '' : one is made from the patches, the patches of the folder"""
    if not bank: bank = _p(ctx, "b.fbk"); _f(ctx, "bank", patches, "--out", bank)
    r = _f(ctx, "play", script, "--bank", bank, "--out", _p(ctx, "b.wav"))
    if r["rc"] == 0: _f(ctx, "play", script, "--patches", patches, "--out", _p(ctx, "p.wav")); r["result"] = "the same" if _bytes(_p(ctx, "b.wav")) == _bytes(_p(ctx, "p.wav")) else "other samples"
    return r


def act_no_echo(ctx, patch, tool):
    a, r = _render(ctx, "with", patch); b, _ = _render(ctx, "without", ";".join(l for l in patch.split(";") if not l.strip().startswith("echo"))); m = re.search(r"with\.foley:(\d+): echo is not made any more", r["err"]); r["result"] = "%s, line %s" % (_t(ctx, tool, "same", a, b) if r["rc"] == 0 else "-", m[1] if m else "-"); return r


def act_old(ctx, patches): return _f(ctx, "old", patches)


def act_match(ctx, target, evals, limit, library, tool, seeds="0"):
    """once for each seed; every patch must keep to the rules, and the middle distance counts"""
    evals, limit = int(evals), float(limit); D = []; L = []; bad = ""
    for n in seeds.split():
        o = _p(ctx, "m%s.foley" % n); r = _f(ctx, "match", target, "--evals", evals, "--seed", n, "--out", o)
        if r["rc"]: return r
        m = re.search(r"evals=(\d+)", r["err"]); w = _p(ctx, "m%s.wav" % n); _f(ctx, "render", o, "--out", w); D.append(float(_t(ctx, tool, "dist", target, w)))
        if not m or int(m[1]) > evals: bad = "evals %s with seed %s; " % (m and m[1], n)
        if len(re.findall(r"(?m)^\s*layer", open(o).read())) > 4: bad += "more than four layers; "
    for f in sorted(os.listdir(library)) if library else []: _f(ctx, "render", os.path.join(library, f), "--out", _p(ctx, "l.wav")); L.append(float(_t(ctx, tool, "dist", target, _p(ctx, "l.wav"))))
    d = sorted(D)[len(D) // 2]; r["result"] = "ok" if not bad and d <= limit and all(d < .8 * x for x in L) else "%sdistance %.2f (allowed %.2f, nearest patch %.2f)" % (bad, d, limit, min(L + [99])); return r


def act_match_again(ctx, target):
    L = []
    for n in "ab": r = _f(ctx, "match", target, "--evals", 200, "--seed", 5, "--out", _p(ctx, n + ".foley")); L.append(re.sub(r"(?m)^\s*patch.*", "", open(_p(ctx, n + ".foley")).read()))
    r["result"] = "the same" if L[0] == L[1] else "another patch"; return r


def act_distance(ctx, patch, target, tool):
    a, _ = _render(ctx, "a", patch); r = _f(ctx, "distance", a, target); w = float(_t(ctx, tool, "dist", a, target)); g = float(r["out"]) if re.fullmatch(r"\d+\.\d{3}\s*", r["out"]) else -1; r["result"] = "ok" if abs(g - w) <= .011 else "%s and not %.3f" % (r["out"].strip(), w); return r


def act_levels(ctx, patches, seed, over, tool):
    d = _p(ctx, "w"); _f(ctx, "render", *[os.path.join(patches, f) for f in sorted(os.listdir(patches))], "--out-dir", d, "--seed", seed); r = _f(ctx, "levels", patches, "--seed", seed, *(["--over", over] if over else [])); c = _p(ctx, "l.csv"); open(c, "w").write(r["out"]); r["result"] = _t(ctx, tool, "levels", c, d, *([over] if over else [])); return r


def act_upgrade(ctx, patches, extra, seeds):
    """every patch and the extra ones (name=text, divided by |): upgraded, then both rendered"""
    F = {f[:-6]: os.path.join(patches, f) for f in os.listdir(patches)}; bad = []
    for e in extra.split("|") if extra else []: n, t = e.split("=", 1); F[n] = _patch(ctx, n, t)
    for n, f in sorted(F.items()):
        o = _p(ctx, n + "_new.foley"); r = _f(ctx, "upgrade", f, "--out", o); k = [l.split("#")[0].split() for l in open(o)]; k = [x for x in k if x]
        if k[0] != ["format", "2"] or any(x[0] == "echo" for x in k): bad.append(n + " is not format 2"); continue
        for s in seeds.split():
            _f(ctx, "render", f, "--out", _p(ctx, "x.wav"), "--seed", s); _f(ctx, "render", o, "--out", _p(ctx, "y.wav"), "--seed", s)
            if _bytes(_p(ctx, "x.wav")) != _bytes(_p(ctx, "y.wav")): bad.append(n + " sounds different"); break
    r["result"] = "%d patches, all the same" % len(F) if not bad else "; ".join(bad[:4]); return r


def act_mixed_bank(ctx, patches, new, script):
    d = _p(ctx, "set"); shutil.copytree(patches, d); n, t = new.split("=", 1); shutil.move(_patch(ctx, n, t), d); s = _p(ctx, "s.txt"); open(s, "w").write(open(script).read() + "99999 %s 4 5 90\n" % n); r = act_bank_play(ctx, s, "", d); r["result"] = r.get("result", "-") + ", " + _bytes(_p(ctx, "b.fbk"))[:4].decode("latin1"); return r


def act_scene(ctx, scene, seed, tool, show, patches):
    s, q, u = _p(ctx, "s.txt"), _p(ctx, "q.txt"), _p(ctx, "u.txt"); r = _f(ctx, "scene", scene, "--seed", seed, "--script", s)
    if r["rc"]:
        m = re.search(r"\.scene:(\d+):", r["err"]); r["result"] = "line " + (m[1] if m else "-"); return r
    if show == "script": r["result"] = _t(ctx, tool, "script", scene, s)
    elif show == "seeds": _f(ctx, "scene", scene, "--seed", seed, "--script", q); _f(ctx, "scene", scene, "--seed", int(seed) + 1, "--script", u); r["result"] = "again %s, another night %s" % (_bytes(s) == _bytes(q), _bytes(s) != _bytes(u))
    else:
        a, b, c = (_p(ctx, x) for x in ("a.wav", "b.wav", "c.wav")); _f(ctx, "play", s, "--patches", patches, "--out", a); r = _f(ctx, "scene", scene, "--seed", seed, "--patches", patches, "--out", b)
        if show == "plays": r["result"] = _t(ctx, tool, "same", a, b)
        else: r = _f(ctx, "scene", scene, "--seed", seed, "--patches", patches, "--out", c, "--loop"); r["result"] = _t(ctx, tool, "fold", a, c, re.search(r"(?m)^length (\d+)", open(scene).read())[1])
    return r
