# Reference CLI adapter for chordcoach (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: ./build/chordcoach play|tones|line|write|notes|sheet|parts|check|mark|year|tape|tapes
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
PROG = "./build/chordcoach"


def _judge(ctx, judge, *args):
    return ctx.run(["python3", judge, PROG] + list(args))


def _work(ctx):
    return os.path.join(ctx.out, "w")


def smoke(ctx):
    return ctx.run([PROG, "--help"])


def act_table(ctx, table, dirs, judge):
    return _judge(ctx, judge, table, _work(ctx), *dirs.split())


def act_mistakes(ctx, table, dirs, judge):
    return _judge(ctx, judge, table, _work(ctx), *dirs.split())


def act_listen(ctx, tones, what, args, judge):
    return _judge(ctx, judge, _work(ctx), tones, *(what.split() + args.split()))


def act_lines(ctx, level, time, key, bars, judge):
    return _judge(ctx, judge, _work(ctx), level, time, key, bars)


def act_four(ctx, folder, judge):
    return _judge(ctx, judge, _work(ctx), folder)


def act_year(ctx, start, weeks, seed, limit, after, judge):
    return _judge(ctx, judge, _work(ctx), start, weeks, seed, limit, *after.split())


def act_tapes(ctx, folder, want, judge):
    return _judge(ctx, judge, _work(ctx), folder, *want.split())
