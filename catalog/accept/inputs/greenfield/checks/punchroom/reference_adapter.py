# Reference CLI adapter for punchroom (worked example for the adapter writer; no build exists yet, every name is a guess).
# Test surface: python3 -m punchroom punch|show|read|sort|merge|tab|board|odd|desk|souvenir|run|fits
import os

BUILD = "python3 -m compileall -q punchroom"
PROG = "python3 -m punchroom"


def _judge(ctx, judge, *args):
    return ctx.run(["python3", judge, PROG] + list(args))


def _work(ctx):
    return os.path.join(ctx.out, "w")


def smoke(ctx):
    return ctx.run(PROG.split() + ["--help"])


def act_table(ctx, table, dirs, judge):
    return _judge(ctx, judge, table, _work(ctx), *dirs.split())


def act_mistakes(ctx, table, dirs, judge):
    return _judge(ctx, judge, table, _work(ctx), *dirs.split())


def act_ledger(ctx, seed, cards, judge):
    return _judge(ctx, judge, _work(ctx), seed, cards)


def act_desk(ctx, seed, what, judge):
    return _judge(ctx, judge, _work(ctx), seed, what)


def act_job(ctx, folder, job, results, seeds, jam, judge):
    shops = ["sorter 2, collator 1, tabulator 2, reproducer 1", "sorter 1, collator 1, tabulator 1, reproducer 1", "sorter 4, collator 2, tabulator 3, reproducer 2"]
    return _judge(ctx, judge, _work(ctx), folder, job, results, seeds, jam, *shops)


def act_cards(ctx, names, judge):
    return _judge(ctx, judge, _work(ctx), names)
