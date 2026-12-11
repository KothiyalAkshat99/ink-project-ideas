# Reference CLI adapter for npmcapsule (ranked-repository-time-capsule), written by hand against the PLANNED test
# surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES; the
# capsule format (one .tgz with manifest.json at its top) is fixed by the s1 turn-1 intent.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import shutil
import subprocess
import tarfile

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
BIN = ["node", os.path.abspath("dist/cli.js")]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def _sources(mirror, salvage, lfs):
    out = []
    for flag, v in (("--mirror", mirror), ("--salvage", salvage), ("--lfs-store", lfs)):
        if v:
            out += [flag, v]
    return out


def _manifest(capsule):
    with tarfile.open(capsule, "r:gz") as tf:
        m = min((m for m in tf.getmembers() if m.name.rstrip("/").endswith("manifest.json")), key=lambda m: m.name.count("/"))
        return tf.extractfile(m).read().decode("utf-8", "replace")


def _tamper(capsule, suffix, out):
    tmp = os.path.join(out, "x")
    shutil.rmtree(tmp, ignore_errors=True)
    with tarfile.open(capsule, "r:gz") as tf:
        names = tf.getnames()
        tf.extractall(tmp, filter="data")
    victim = next(n for n in names if n.endswith(suffix))
    with open(os.path.join(tmp, victim), "r+b") as f:
        b = bytearray(f.read())
        b[len(b) // 2] ^= 0x20
        f.seek(0)
        f.write(b)
    with tarfile.open(capsule, "w:gz") as tf:
        for n in names:
            tf.add(os.path.join(tmp, n), arcname=n, recursive=False)


def act_capsule_task(ctx, task, bundle=None, tag="v2.3.0", other=None, mirror=None, salvage=None, lfs=None,
                     tamper=None, show=None, capsule=None, options=None):
    if task == "run_tests":
        return ctx.run(["npx", "vitest", "run"])
    if task == "verify_file":
        return ctx.run(BIN + ["verify", capsule])
    repo = os.path.join(ctx.out, "repo")
    shutil.rmtree(repo, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", bundle, repo], check=False)
    src = _sources(mirror, salvage, lfs)
    if task == "publish":
        return ctx.run(BIN + ["publish", repo, "--out", os.path.join(ctx.out, "index")] + src + _opts(options))
    if task in ("collect", "toolchain", "fixtures"):
        return ctx.run(BIN + [task, repo, tag] + src + _opts(options))
    if task == "diff":
        return ctx.run(BIN + ["diff", repo, tag, other] + src + _opts(options))
    cap = os.path.join(ctx.out, f"{tag}.capsule.tgz")
    run = ctx.run(BIN + ["create", repo, tag, "--out", cap] + src + _opts(options))
    if task == "create_manifest":
        if os.path.exists(cap):
            run["result"] = _manifest(cap)
        return run
    if task == "verify":
        if tamper and os.path.exists(cap):
            _tamper(cap, tamper, ctx.out)
        return ctx.run(BIN + ["verify", cap])
    dest = os.path.join(ctx.out, "opened")
    o = ctx.run(BIN + ["open", cap, dest])
    if task == "open_show":
        with open(os.path.join(dest, show), encoding="utf-8", errors="replace") as f:
            o["result"] = f.read()
        return o
    home = os.path.join(ctx.out, "home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "npm_config_update_notifier": "false"}
    ci = ctx.run(["npm", "ci", "--offline"], cwd=dest, env=env)
    if ci.get("rc"):
        ci["result"] = (o.get("all") or "") + "\n" + (ci.get("all") or "")
        return ci
    return ctx.run(["npm", "test"], cwd=dest, env=env)


UNSUPPORTED = {}
