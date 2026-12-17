# Reference adapter for magpie, written against the commands the person names in her docs. It was run against the
# reference (gen/refmagpie.py); a real build may put its program elsewhere.
import os

BUILD = "go build -o magpie ."


def _exe(ctx):
    return os.path.join(ctx.src, "magpie")


def _store(ctx, name="store"):
    return os.path.join(ctx.out, "a", name)


def _index(ctx, notes, name="store"):
    ctx.run(["mkdir", "-p", os.path.join(ctx.out, "a")])
    return ctx.run([_exe(ctx), "index", notes, "--store", _store(ctx, name)])


def _find(ctx, query, options="", name="store"):
    return ctx.run([_exe(ctx), "find", "--store", _store(ctx, name), query] + options.split())


def _tool(ctx, tool, words):
    return ctx.run(["python3", tool] + words)


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_find(ctx, notes, query, options):
    r = _index(ctx, notes)
    return r if r["rc"] != 0 else _find(ctx, query, options)


def act_index_says(ctx, notes, then):
    r = _index(ctx, notes)
    if then and r["rc"] == 0:
        r = _index(ctx, then)
    r["result"] = r["err"]
    return r


def act_find_after(ctx, notes, then, query, options):
    r = _index(ctx, notes)
    if r["rc"] == 0:
        r = _index(ctx, then)
    return r if r["rc"] != 0 else _find(ctx, query, options)


def act_recent(ctx, notes, queries):
    r = _index(ctx, notes)
    if r["rc"] != 0:
        return r
    for q in queries.split(" | "):
        _find(ctx, q)
    r = ctx.run([_exe(ctx), "recent", "--store", _store(ctx)])
    if r["rc"] != 0:
        r["result"] = r["out"] + r["err"]
    return r


def act_stopped(ctx, notes, then, tool):
    ctx.run(["mkdir", "-p", os.path.join(ctx.out, "w")])
    return _tool(ctx, tool, ["sweep", _exe(ctx), notes, then, os.path.join(ctx.out, "w")])


def act_not_bigger(ctx, notes, then, tool):
    r = _index(ctx, notes)
    if r["rc"] == 0:
        r = _index(ctx, then)
    return r if r["rc"] != 0 else _tool(ctx, tool, ["fresh", _exe(ctx), then, _store(ctx), _store(ctx, "fresh")])


def act_browse(ctx, notes, keys):
    r = _index(ctx, notes)
    if r["rc"] != 0:
        return r
    dump = os.path.join(ctx.out, "dump.txt")
    r = ctx.run([_exe(ctx), "browse", "--store", _store(ctx), "--keys", keys, "--dump", dump])
    if r["rc"] == 0:
        r["result"] = ctx.read(dump)
    return r


def _forget(ctx, notes, source, verb="forget"):
    return ctx.run([_exe(ctx), verb, "--store", _store(ctx), "--source", source])


def act_forget(ctx, notes, source, then, show, query, tool):
    r = _index(ctx, notes)
    if r["rc"] == 0:
        _find(ctx, query)
        r = _forget(ctx, notes, source)
    if show == "says" or r["rc"] != 0:
        return r
    for step in then.split():
        r = _index(ctx, notes) if step == "index" else _forget(ctx, notes, source, "remember")
        if r["rc"] != 0:
            return r
    if show == "traces":
        return _tool(ctx, tool, ["traces", _store(ctx), notes, source])
    return _find(ctx, query, "--limit 100")


def act_forget_stopped(ctx, notes, source, tool):
    ctx.run(["mkdir", "-p", os.path.join(ctx.out, "w")])
    return _tool(ctx, tool, ["forget-sweep", _exe(ctx), notes, source, os.path.join(ctx.out, "w")])


def act_like(ctx, notes, note, options):
    r = _index(ctx, notes)
    return r if r["rc"] != 0 else ctx.run([_exe(ctx), "like", "--store", _store(ctx), note] + options.split())


def _archive(ctx, maker, count, seed):
    r = ctx.run(["python3", maker, os.path.join(ctx.out, "pieces"), count, seed])
    return r if r["rc"] != 0 else _index(ctx, os.path.join(ctx.out, "pieces"), "big")


def act_archive_find(ctx, maker, count, seed, query):
    r = _archive(ctx, maker, count, seed)
    return r if r["rc"] != 0 else _find(ctx, query, "", "big")


def act_archive_reads(ctx, maker, count, seed, query, most, tool):
    r = _archive(ctx, maker, count, seed)
    return r if r["rc"] != 0 else _tool(ctx, tool, ["reads", _exe(ctx), _store(ctx, "big"), query, most])


def act_several(ctx, notes_a, notes_b, names, query, options, forget):
    n = names.split()
    r = _index(ctx, notes_a, n[0])
    if notes_b and r["rc"] == 0:
        r = _index(ctx, notes_b, n[1])
    if forget and r["rc"] == 0:
        r = ctx.run([_exe(ctx), "forget", "--store", _store(ctx, n[0]), "--source", forget])
    if r["rc"] != 0:
        return r
    return ctx.run([_exe(ctx), "find"] + [w for x in n for w in ("--store", _store(ctx, x))] + [query] + options.split())
