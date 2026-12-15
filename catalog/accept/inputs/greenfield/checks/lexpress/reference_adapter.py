# Reference CLI adapter for lexpress, hand-written 2026-12-14 against the idea file's "Test surface"
# (`lexpress build FEED... --out DIR [--plugins LIST] [--layout] [--plain] [--cache DIR] [--stats]`,
# `lexpress compare OLD NEW`). No build exists yet: a worked example for the check_adapter LLM; every flag and the
# SDK package name are GUESSES.
BUILD = "cargo build --release --offline -p lexpress"
BIN = "target/release/lexpress"


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def _build(ctx, feeds, extra=None, plugins=None, out=None):
    cmd = [BIN, "build"] + list(feeds) + ["--out", out or ctx.out]
    if plugins:
        cmd += ["--plugins", plugins]
    return ctx.run(cmd + (extra or []), timeout=900)


def act_book_file(ctx, feed, law_id, path, plugins=None):
    r = _build(ctx, [feed], plugins=plugins)
    r["result"] = ctx.read(ctx.out + "/" + law_id + "/" + path)
    return r


def act_book_listing(ctx, feed):
    r = _build(ctx, [feed])
    r["result"] = "\n".join(ctx.files())
    return r


def act_layout(ctx, feed, law_id, plugins=None):
    r = _build(ctx, [feed], ["--layout"], plugins)
    r["result"] = ctx.read(ctx.out + "/" + law_id + ".layout")
    return r


def act_plain(ctx, feed, law_id):
    r = _build(ctx, [feed], ["--plain"])
    r["result"] = ctx.read(ctx.out + "/" + law_id + ".txt")
    return r


def act_build_log(ctx, feeds, plugins=None):
    r = _build(ctx, feeds if isinstance(feeds, list) else [feeds], plugins=plugins)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_batch(ctx, dir):
    r = ctx.run(BIN + " build " + dir + "/*.xml --out " + ctx.out, timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_batch_book_file(ctx, dir, law_id, path):
    r = ctx.run(BIN + " build " + dir + "/*.xml --out " + ctx.out, timeout=900)
    r["result"] = ctx.read(ctx.out + "/" + law_id + "/" + path)
    return r


def _rebuild(ctx, dir_before, dir_after, plugins):
    cache = ctx.out + "/cache"
    ctx.run(BIN + " build " + dir_before + "/*.xml --out " + ctx.out + "/first --plugins " + plugins + " --cache " + cache,
            timeout=1800)
    return ctx.run(BIN + " build " + dir_after + "/*.xml --out " + ctx.out + "/second --plugins " + plugins + " --cache "
                   + cache + " --stats", timeout=1800)


def act_rebuild(ctx, dir_before, dir_after, plugins):
    r = _rebuild(ctx, dir_before, dir_after, plugins)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_rebuild_book_file(ctx, dir_before, dir_after, plugins, law_id, path):
    r = _rebuild(ctx, dir_before, dir_after, plugins)
    r["result"] = ctx.read(ctx.out + "/second/" + law_id + "/" + path)
    return r


def act_compare(ctx, old, new):
    r = ctx.run([BIN, "compare", old, new])
    r["result"] = r.get("out") or ""
    return r


def act_build_plugin_example(ctx):
    r = ctx.run(["cargo", "build", "--release", "--offline", "-p", "lexpress-plugin-sdk", "--example", "upper",
                 "--target", "wasm32-unknown-unknown"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
