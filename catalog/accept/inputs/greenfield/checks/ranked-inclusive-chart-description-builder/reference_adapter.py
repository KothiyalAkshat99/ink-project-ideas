# Reference CLI adapter for chartsay, hand-written 2026-12-11 against the idea file's "Test surface"
# (`chartsay inspect|draft|check|pair|stale|render|package|long|archive`). No build exists yet: a worked example for
# the check_adapter LLM; every flag is a GUESS. Node 22, TypeScript compiled by `npm run build` into dist/.
import os

BUILD = "npm run build --if-present"
EXE = ["node", "dist/cli.js"]
ENV = {"npm_config_offline": "true"}


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _data(data):
    return ["--data", data] if data else []


def act_inspect_chart(ctx, spec, data=None):
    return _both(ctx.run(EXE + ["inspect", spec] + _data(data), env=ENV))


def act_inspect_data(ctx, file):
    return _both(ctx.run(EXE + ["inspect-data", file], env=ENV))


def act_draft_description(ctx, spec, data=None, question=None, lang=None):
    a = EXE + ["draft", spec] + _data(data)
    a += (["--question", question] if question else []) + (["--lang", lang] if lang else [])
    return _both(ctx.run(a, env=ENV))


def act_check_text(ctx, spec, text, data=None, lang=None):
    a = EXE + ["check", spec, "--alt", text] + _data(data) + (["--lang", lang] if lang else [])
    return _both(ctx.run(a, env=ENV))


def act_check_pair(ctx, spec, en, cy):
    return _both(ctx.run(EXE + ["pair", spec, "--en", en, "--cy", cy], env=ENV))


def act_list_stale(ctx, index, data, desk):
    return _both(ctx.run(EXE + ["stale", index, "--data", data, "--charts", os.path.join(desk, "charts"),
                                "--only-stale"], env=ENV))


def act_render_svg(ctx, spec, desc=None, lang=None):
    out = os.path.join(ctx.out, "chart.svg")
    a = EXE + ["render", spec, "-o", out] + (["--desc", desc] if desc else []) + (["--lang", lang] if lang else [])
    r = ctx.run(a, env=ENV)
    if not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_build_package(ctx, desk, show="files"):
    out = os.path.join(ctx.out, "package")
    r = ctx.run(EXE + ["package", "--status", os.path.join(desk, "descriptions", "status.csv"), "-o", out], env=ENV,
                timeout=300)
    if show == "report":
        return _both(r)
    lines = [f for f in ctx.files() if f.startswith("package/")]
    man = os.path.join(out, "manifest.csv")
    if os.path.exists(man):
        lines = lines + [ctx.read(man)]
    r["result"] = "\n".join(lines)
    return r


def act_long_description(ctx, spec):
    out = os.path.join(ctx.out, "long.md")
    r = ctx.run(EXE + ["long", spec, "-o", out], env=ENV)
    if not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_check_archive(ctx, folder):
    out = os.path.join(ctx.out, "summary.csv")
    r = ctx.run(EXE + ["archive", folder, "--summary", out], env=ENV, timeout=300)
    r = _both(r)
    if os.path.exists(out):
        r["result"] += ctx.read(out)
    return r


def act_facts_sidecar(ctx, spec):
    return _both(ctx.run(EXE + ["draft", spec, "--sidecar"], env=ENV))


def act_run_tests(ctx):
    return _both(ctx.run(["npm", "test", "--silent"], env=ENV, timeout=600))
