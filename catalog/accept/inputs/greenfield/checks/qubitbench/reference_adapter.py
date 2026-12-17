# Reference adapter for qubitbench, written against the commands the person names in their docs. It was run against the
# reference (gen/refqubit.cpp); a real build may be started in another way.
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _exe(ctx):
    return os.path.join(ctx.src, "build", "qubitbench")


def _w(ctx, *folders):
    w = os.path.join(ctx.out, "w")
    ctx.run(["mkdir", "-p", w])
    for f in folders:
        ctx.run(["cp", "-r", f + "/.", w])
    return w


def _both(r):
    r["result"] = r["out"] + r["err"]
    return r


def smoke(ctx):
    return ctx.run([_exe(ctx), "--help"])


def act_run(ctx, file, more):
    return ctx.run([_exe(ctx), "run", file] + more.split())


def act_expect(ctx, file, terms):
    return ctx.run([_exe(ctx), "expect", file, terms, "--threads", "2"])


def act_look(ctx, folder, more, tool, words):
    return ctx.run(["python3", tool, _exe(ctx)] + words.split(), cwd=_w(ctx, folder, more))


def act_small(ctx, file):
    return ctx.run([_exe(ctx), "small", file, "1/1000"])


def act_parts(ctx, file):
    return ctx.run([_exe(ctx), "parts", file])


def act_dropped(ctx, file, rules):
    w = _w(ctx)
    cmd = [_exe(ctx), "simplify", file, "--rules", rules, "--drop", "1/1000", "--out", os.path.join(w, "short.qc")]
    return _both(ctx.run(["sh", "-c", 'w="$1"; shift; "$@"; r=$?; ls "$w"; exit $r', "sh", w] + cmd))


def act_words(ctx, folder, more, words):
    return _both(ctx.run([_exe(ctx)] + words.split(), cwd=_w(ctx, folder, more)))
