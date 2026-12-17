# Reference adapter for gitcourier against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os

BUILD = "go build -o bin/ ./cmd/..."


def _bin(ctx):
    return os.path.join(ctx.src, "bin", "gitcourier")


def smoke(ctx):
    r = ctx.run([_bin(ctx), "look", ctx.out])
    return r


def act_play(ctx, script, tool, given):
    r = ctx.run(["python3", "-I", tool, _bin(ctx), os.path.join(ctx.out, "isles"), script, given])
    r["result"] = r["out"]
    return r


def act_plan(ctx, file, start, at="", by="", known=""):
    cmd = [_bin(ctx), "plan", file, "--from", start]
    if at:
        cmd += ["--at", at]
    if by:
        cmd += ["--by", by]
    if known:
        cmd += ["--known"]
    r = ctx.run(cmd)
    r["result"] = "\n".join(x.rstrip() for x in r["out"].rstrip("\n").split("\n")) + "\n"
    return r
