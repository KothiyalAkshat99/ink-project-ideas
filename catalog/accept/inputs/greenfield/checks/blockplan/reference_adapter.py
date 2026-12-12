# Reference CLI adapter for blockplan, hand-written 2026-12-12 against the idea file's "Test surface"
# (`java -jar target/blockplan.jar report|import|grid|whatif|metrics|plan|suggest`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS. Output files go to ctx.out.
import os
import shutil

BUILD = "mvn -o -q -DskipTests package"
JAR = "target/blockplan.jar"
BASE = ["java", "-jar", JAR]


def smoke(ctx):
    return ctx.run(BASE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _ws(ctx):
    return ["--workspace", os.path.join(ctx.out, "ws")]


def _data(templates=None, cases=None, releases=None, frm=None, to=None):
    a = []
    for t in templates or []:
        a += ["--template", t]
    for c in cases or []:
        a += ["--cases", c]
    for r in releases or []:
        a += ["--releases", r]
    if frm:
        a += ["--from", frm, "--to", to]
    return a


def _report(ctx, kind, templates, cases, releases=None, frm=None, to=None, extra=()):
    r = ctx.run(BASE + ["report", kind, "--csv"] + _ws(ctx) + _data(templates, cases, releases, frm, to) + list(extra),
                timeout=300)
    r["result"] = r.get("out") or ""
    return r


def act_block_utilisation(ctx, templates, cases, releases=None, **kw):
    return _report(ctx, "blocks", templates, cases, releases, kw.get("from"), kw.get("to"),
                   ["--columns", "block,service,occurrences,allocated_min,used_min,utilisation_pct"])


def act_service_utilisation(ctx, templates, cases, releases=None, effective=None, **kw):
    extra = ["--columns", "service,allocated_min,used_min,utilisation_pct"]
    for e in effective or []:
        extra += ["--effective", e]
    return _report(ctx, "services", templates, cases, releases, kw.get("from"), kw.get("to"), extra)


def act_release_summary(ctx, templates, cases, releases, **kw):
    return _report(ctx, "services", templates, cases, releases, kw.get("from"), kw.get("to"),
                   ["--columns", "service,early_released_min,late_released_min,picked_up_min"])


def act_surgeon_blocks(ctx, templates, cases, **kw):
    return _report(ctx, "surgeons", templates, cases, None, kw.get("from"), kw.get("to"))


def act_check_import(ctx, cases):
    return _both(ctx.run(BASE + ["import", "--check"] + _ws(ctx) + _data(cases=cases)))


def act_grid_screen(ctx, templates, cases, releases=None, **kw):
    dump = os.path.join(ctx.out, "screen.txt")
    r = ctx.run(BASE + ["grid", "--dump", dump] + _ws(ctx) + _data(templates, cases, releases, kw.get("from"), kw.get("to")))
    r["result"] = ctx.read(dump) if os.path.exists(dump) else ""
    return r


def act_grid_edit(ctx, template, edits):
    copy = os.path.join(ctx.out, os.path.basename(template))
    shutil.copy(template, copy)
    script = os.path.join(ctx.out, "keys.txt")
    with open(script, "w") as f:
        f.write("\n".join("set " + e for e in edits) + "\nsave\nquit\n")
    r = ctx.run(BASE + ["grid", "--template", copy, "--script", script])
    r["result"] = ctx.read(copy) + "\n" + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_whatif(ctx, templates, cases, releases, waiting_list, moves):
    a = BASE + ["whatif", "--csv", "--waiting-list", waiting_list] + _ws(ctx) + _data(templates, cases, releases)
    for m in moves:
        a += ["--move", m]
    r = ctx.run(a)
    r["result"] = r.get("out") or ""
    return r


def act_whatif_compare(ctx, templates, cases, releases, waiting_list, a, b):
    base = BASE + ["whatif", "--waiting-list", waiting_list] + _ws(ctx) + _data(templates, cases, releases)
    for name, moves in (("A", a), ("B", b)):
        args = list(base) + ["--save", name]
        for m in moves:
            args += ["--move", m]
        s = ctx.run(args)
        if s["rc"] != 0:
            return _both(s)
    return _both(ctx.run(BASE + ["whatif", "--compare", "A", "B"] + _ws(ctx)))


def act_audit_week(ctx, templates, cases, releases, **kw):
    return _report(ctx, "audit", templates, cases, releases, kw.get("from"), kw.get("to"))


def act_data_quality(ctx, templates, cases, **kw):
    return _both(ctx.run(BASE + ["report", "quality"] + _ws(ctx) + _data(templates, cases, None, kw.get("from"), kw.get("to"))))


def act_adjusted_utilisation(ctx, templates, cases, releases, allowances, **kw):
    return _report(ctx, "services", templates, cases, releases, kw.get("from"), kw.get("to"),
                   ["--allowances", allowances, "--columns", "service,raw_util_pct,adjusted_util_pct"])


def act_metric_definitions(ctx):
    return _both(ctx.run(BASE + ["metrics", "--definitions"]))


def act_plan_diff(ctx, base, new):
    ws = _ws(ctx)
    for name, files in (("A", base), ("B", new)):
        args = BASE + ["plan", "import", name] + ws
        for f in files:
            args += ["--template", f]
        r = ctx.run(args)
        if r["rc"] != 0:
            return _both(r)
    r = ctx.run(BASE + ["plan", "diff", "A", "B", "--csv"] + ws)
    r["result"] = r.get("out") or ""
    return r


def act_edit_approved(ctx, template):
    ws = _ws(ctx)
    ctx.run(BASE + ["plan", "import", "Q2", "--template", template] + ws)
    ctx.run(BASE + ["plan", "approve", "Q2", "--effective", "2026-04-13"] + ws)
    return _both(ctx.run(BASE + ["plan", "set", "Q2", "Mon TH5 AM", "URO"] + ws))


def act_plan_show(ctx, template):
    ws = _ws(ctx)
    i = ctx.run(BASE + ["plan", "import", "Q1", "--template", template] + ws)
    s = ctx.run(BASE + ["plan", "show", "Q1"] + ws)
    s["result"] = (s.get("out") or "") + "\n" + (i.get("out") or "") + (i.get("err") or "")
    if i["rc"] != 0:
        s["rc"] = i["rc"]
    return s


def act_suggest(ctx, templates, constraints, forecast):
    a = BASE + ["suggest", "--constraints", constraints, "--forecast", forecast, "--csv"]
    for t in templates:
        a += ["--template", t]
    return _both(ctx.run(a, timeout=600))
