# Reference CLI adapter for recallrun (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: ./recallrun answer|due|plan|study|day|sync|undo|fit|guess|compare|why|paper|enter
import os

BUILD = "go build -o recallrun ."
PROG = "./recallrun"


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


def act_long_log(ctx, what, judge):
    return _judge(ctx, judge, _work(ctx), what)


def act_devices(ctx, seed, what, judge):
    return _judge(ctx, judge, seed, _work(ctx), what)


def act_memory(ctx, seed, what, judge):
    return _judge(ctx, judge, seed, _work(ctx), what)


def act_plans(ctx, seed, what, decks, judge):
    return _judge(ctx, judge, seed, _work(ctx), what, decks)
