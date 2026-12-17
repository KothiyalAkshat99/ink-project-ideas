# Reference CLI adapter for signscore (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: build/signscore read|figure|near|level|index|clean|motion|pairs|upgrade|phrase ; data/ is found in the working directory
import os
import shutil

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _sc(ctx, *args):
    return ctx.run(["build/signscore"] + list(args))


def _refused(r):
    if r["rc"] != 0:
        r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _partly(r):
    if r["rc"] in (0, 1):
        r["result"] = r.get("out") or ""
        r["rc"] = 0
    return r


def _marks(r, path):
    r["result"] = (r.get("err") or "").replace(path, "FILE.sig")
    return r


def _copy(ctx, file):
    f = os.path.join(ctx.out, "signs.sig")
    shutil.copyfile(file, f)
    return f


def _more(said, r):
    return said + (r.get("out") or "")


def _total(r, n):
    r["result"] = "compared " + str(n) + "\n"
    return r


def _asked(r, said):
    r["result"] = said
    return r


def smoke(ctx):
    return _sc(ctx, "--help")


def act_read(ctx, file, name, zurda):
    return _sc(ctx, "read", file, *([name] if name else []), *(["--zurda"] if zurda == "yes" else []))


def act_read_rest(ctx, file):
    return _partly(_sc(ctx, "read", file))


def act_mistakes(ctx, file):
    return _marks(_sc(ctx, "read", file), file)


def act_figure(ctx, file, name, at, zurda, judge, wanted):
    out = os.path.join(ctx.out, "figure.svg")
    r = _sc(ctx, "figure", file, name, "--at", at, "--out", out, *(["--zurda"] if zurda == "yes" else []))
    if r["rc"] != 0:
        return _refused(r)
    return ctx.run(["python3", judge, wanted, out])


def act_near(ctx, file, name, like, count):
    return _sc(ctx, "near", file, name, *(["--like", like] if like else []), *(["--count", count] if count else []))


def act_near_many(ctx, file, names, index, show):
    f = _copy(ctx, file)
    if index != "no":
        r = _sc(ctx, "index", f)
        if r["rc"] != 0:
            return r
    if index == "old":
        with open(f, "a", encoding="utf-8") as h:
            h.write("\nZZZ\n  D  B/a/i@es\n")
    said, n = "", 0
    r = {"rc": 0, "out": "", "err": ""}
    for name in ctx.read(names).split():
        r = _sc(ctx, "near", f, name, *(["--stats"] if show == "compared" else []))
        if r["rc"] != 0:
            return r
        said = _more(said + "== " + name + "\n", r)
        for ln in (r.get("err") or "").splitlines():
            n += int(ln.split()[1]) if ln.startswith("compared ") else 0
    return _total(r, n) if show == "compared" else _asked(r, said)


def act_level(ctx, file):
    return _refused(_sc(ctx, "level", file))


def act_rewrite(ctx, command, file, show):
    new = os.path.join(ctx.out, "new.sig")
    r = _sc(ctx, command, file, "--out", new)
    if r["rc"] != 0 or show == "said":
        return _refused(r)
    if show == "read":
        return _sc(ctx, "read", new)
    r["result"] = ctx.read(new)
    return r


def act_motion(ctx, file, names, judge, keys):
    out = os.path.join(ctx.out, "motion.tsv")
    r = _sc(ctx, "motion", file, *names.split(), "--out", out)
    if r["rc"] != 0:
        return _refused(r)
    return ctx.run(["python3", judge, keys, out])


def act_pairs(ctx, file):
    return _sc(ctx, "pairs", file)


def act_phrase(ctx, signs, story, show):
    r = _sc(ctx, "phrase", signs, story)
    return _marks(r, story) if show == "mistakes" else r
