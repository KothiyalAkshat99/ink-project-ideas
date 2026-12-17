# Reference CLI adapter for sozdik (worked example for the adapter writer; no build exists yet, every path is a guess).
# Test surface: sozdik analyse|make|check|table|suggest|words|write|build|rhyme|chain ; --roots --rules --words --stats
import os

BUILD = "cargo build --release --offline"


def _exe(ctx):
    return os.path.join(ctx.src, "target", "release", "sozdik")


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _opts(roots, rules):
    return (["--roots", roots] if roots else []) + (["--rules", rules] if rules else [])


def _refused(r):
    if r["rc"] != 0:
        r["result"] = _all(r)
    return r


def _stats(r):
    r["result"] = "".join(ln + "\n" for ln in _all(r).splitlines() if ln.startswith("stats:"))
    return r


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_analyse(ctx, words, roots, rules, roots2, rules2):
    return _refused(ctx.run([_exe(ctx), "analyse"] + words.split() + _opts(roots, rules) + _opts(roots2, rules2)))


def act_make(ctx, root, tags):
    return _refused(ctx.run([_exe(ctx), "make", root] + tags.split()))


def act_check(ctx, file, words, loose):
    cmd = [_exe(ctx), "check", file]
    if words:
        cmd += ["--words", words]
    if loose == "yes":
        cmd.append("--loose")
    return _refused(ctx.run(cmd))


def act_table(ctx, root):
    return _refused(ctx.run([_exe(ctx), "table", root]))


def act_suggest(ctx, words):
    return ctx.run([_exe(ctx), "suggest"] + words.split())


def act_suggest_big(ctx, words, maker, count, show):
    big = os.path.join(ctx.out, "big.txt")
    ctx.run(["python3", maker, count, big])
    r = ctx.run([_exe(ctx), "suggest"] + words.split() + ["--roots", big, "--stats"])
    return _stats(r) if show == "compared" else r


def act_words(ctx, file, show):
    new = os.path.join(ctx.out, "new.txt")
    r = ctx.run([_exe(ctx), "words", file, "--out", new])
    if show == "list" and r["rc"] == 0:
        r["result"] = ctx.read(new)
    return r


def act_write(ctx, words, script):
    return ctx.run([_exe(ctx), "write"] + words.split() + ["--to", script])


def act_build(ctx, roots, rules, roots_before, rules_before, show):
    cache, out = os.path.join(ctx.out, "cache"), os.path.join(ctx.out, "list.txt")
    if roots_before:
        r = ctx.run([_exe(ctx), "build", "--roots", roots_before, "--rules", rules_before, "--out", out, "--cache", cache])
        if r["rc"] != 0:
            return r
    cmd = [_exe(ctx), "build", "--roots", roots, "--rules", rules, "--out", out, "--cache", cache, "--stats"]
    if show == "changes":
        cmd.append("--changes")
    r = ctx.run(cmd)
    if r["rc"] != 0 or show == "changes":
        return r
    if show == "made":
        return _stats(r)
    if show == "list":
        r["result"] = ctx.read(out)
        return r
    return ctx.run("sha256sum < " + out + " | cut -c1-64")


def act_chain(ctx, keys, roots, seed, judge, show):
    r = ctx.run([_exe(ctx), "chain", "--seed", seed, "--keys", keys, "--roots", roots])
    if show == "game" or r["rc"] != 0:
        return r
    t = os.path.join(ctx.out, "game.txt")
    with open(t, "w", encoding="utf-8") as f:
        f.write(r.get("out") or "")
    return ctx.run(["python3", judge, roots, keys, t])


def act_rhyme(ctx, root):
    return ctx.run([_exe(ctx), "rhyme", root])
