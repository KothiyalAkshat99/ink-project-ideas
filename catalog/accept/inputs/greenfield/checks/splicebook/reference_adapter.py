# Reference CLI adapter for splicebook, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: this is a worked example for the check_adapter LLM and every flag is a GUESS
# (`splicebook --store DIR import|check|where|show|legacy|edit|checkout|checkin|apply|trace|budget|copy|changeset|merge|
#  copies|migrate-copy|trace-all|export`). Every action uses a fresh store inside ctx.out.
# The closure editor (Bubble Tea, s3) is driven headless with `edit CLOSURE --keys FILE --dump-screen` (scripted keys,
# no TTY); the key names below are guesses the LLM replaces with the README's.
import hashlib
import json
import os
import re

BUILD = "go build -mod=vendor -o splicebook ."
EXE = "./splicebook"
ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}
_n = [0]


def _store(ctx, folders):
    _n[0] += 1
    st = os.path.join(ctx.out, "store%d" % _n[0])
    r = ctx.run([EXE, "--store", st, "init"], env=ENV)
    for f in folders:
        r = ctx.run([EXE, "--store", st, "import", f], env=ENV)
    return st, r


def _sb(ctx, st, *a, **kw):
    return ctx.run([EXE, "--store", st] + list(a), env=ENV, **kw)


def _txt(r):
    return (r.get("out") or "") + (r.get("err") or "")


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def act_load_and_check(ctx, folders):
    st, imp = _store(ctx, folders)
    r = _sb(ctx, st, "check")
    r["result"] = _txt(imp) + _txt(r)
    return r


def act_locate_fibre(ctx, folders, closure, cable, fibre, legacy=None, edits=None):
    st, _ = _store(ctx, folders)
    if legacy:
        _sb(ctx, st, "legacy", "import", legacy)
    if edits:
        _sb(ctx, st, "apply", edits)
    r = _sb(ctx, st, "where", closure, cable, str(fibre))
    r["result"] = _txt(r)
    return r


def act_show_closure(ctx, folders, closure):
    st, _ = _store(ctx, folders)
    return _sb(ctx, st, "show", closure)


def act_import_legacy(ctx, folders, sheets):
    st, _ = _store(ctx, folders)
    r = _sb(ctx, st, "legacy", "import", sheets)
    v = _sb(ctx, st, "check")
    r["result"] = _txt(r) + "\n== validate ==\n" + _txt(v)
    return r


def _keys(ctx, st, closure, keys):
    kf = os.path.join(ctx.out, "keys%d.txt" % _n[0])
    with open(kf, "w") as f:
        f.write("\n".join(keys) + "\n")
    return _sb(ctx, st, "edit", closure, "--keys", kf, "--dump-screen")


def act_editor_view(ctx, folders, closure, tray):
    st, _ = _store(ctx, folders)
    r = _keys(ctx, st, closure, ["tray %s" % tray, "q"])
    r["result"] = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r.get("out") or "")
    return r


def act_editor_splice(ctx, folders, closure, tray, slot, a, b, note):
    st, _ = _store(ctx, folders)
    r = _keys(ctx, st, closure, ["tray %s" % tray, "slot %s" % slot, "n", a, b, "note " + note, "w", "q"])
    s = _sb(ctx, st, "show", closure)
    r["result"] = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", _txt(r)) + "\n== show ==\n" + _txt(s)
    return r


def act_checkout_edit(ctx, folders, closure, crew, edits):
    st, _ = _store(ctx, folders)
    c = _sb(ctx, st, "checkout", closure, "--crew", crew)
    e = _sb(ctx, st, "apply", edits)
    s = _sb(ctx, st, "show", closure)
    e["result"] = _txt(c) + "\n== office edit ==\n" + _txt(e) + "\n== show ==\n" + _txt(s)
    return e


def act_checkout_roundtrip(ctx, folders, closure, crew, edits, accounts):
    st, _ = _store(ctx, folders)
    cp = os.path.join(ctx.out, "crew_%s.sbk" % crew)
    _sb(ctx, st, "checkout", closure, "--crew", crew, "-o", cp)
    ctx.run([EXE, "--copy", cp, "apply", edits], env=ENV)
    r = _sb(ctx, st, "checkin", cp)
    res = _txt(r)
    for a in accounts:
        res += "\n== trace %s ==\n" % a + _txt(_sb(ctx, st, "trace", "--account", a))
    r["result"] = res
    return r


def act_trace(ctx, folders, account=None, port=None, legacy=None):
    st, _ = _store(ctx, folders)
    if legacy:
        _sb(ctx, st, "legacy", "import", legacy)
    r = _sb(ctx, st, "trace", *(["--account", account] if account else ["--port", port]))
    r["result"] = _txt(r)
    return r


def act_loss_budget(ctx, folders, account, assumptions):
    st, _ = _store(ctx, folders)
    r = _sb(ctx, st, "budget", account, "--assumptions", assumptions)
    r["result"] = _txt(r)
    return r


def _cycle(ctx, st, crew, wo):
    cp = os.path.join(ctx.out, "copy_%s_%d.sbk" % (crew, _n[0]))
    _n[0] += 1
    _sb(ctx, st, "copy", "--crew", crew, "-o", cp)
    ctx.run([EXE, "--copy", cp, "apply", wo], env=ENV)
    cs = cp + ".changes"
    ctx.run([EXE, "--copy", cp, "changeset", "-o", cs], env=ENV)
    return cs


def act_crew_merge(ctx, folders, crews, before=None, office_edits=None, merge_twice=None, locate=None, trace=None):
    st, _ = _store(ctx, folders)
    res = ""
    for wo in before or []:
        _sb(ctx, st, "merge", _cycle(ctx, st, "X", wo))
    copies = {}
    for c in crews:
        cp = os.path.join(ctx.out, "copy_%s.sbk" % c["crew"])
        _sb(ctx, st, "copy", "--crew", c["crew"], "-o", cp)
        copies[c["crew"]] = cp
    if office_edits:
        _sb(ctx, st, "apply", office_edits)
    last = None
    for c in crews:
        cp = copies[c["crew"]]
        ctx.run([EXE, "--copy", cp, "apply", c["wo"]], env=ENV)
        cs = cp + ".changes"
        ctx.run([EXE, "--copy", cp, "changeset", "-o", cs], env=ENV)
        last = _sb(ctx, st, "merge", cs)
        res += "== merge %s ==\n" % c["crew"] + _txt(last)
        copies[c["crew"]] = cs
    if merge_twice:
        last = _sb(ctx, st, "merge", copies[merge_twice])
        res += "== merge %s again ==\n" % merge_twice + _txt(last)
    res += "== validate ==\n" + _txt(_sb(ctx, st, "check"))
    for l in locate or []:
        res += "== locate %s %s %s ==\n" % (l["closure"], l["cable"], l["fibre"]) + \
            _txt(_sb(ctx, st, "where", l["closure"], l["cable"], str(l["fibre"])))
    for a in trace or []:
        res += "== trace %s ==\n" % a + _txt(_sb(ctx, st, "trace", "--account", a))
    last["result"] = res
    last["rc"] = 0
    return last


def act_copies_report(ctx, folders, crews, merge):
    st, _ = _store(ctx, folders)
    for c in crews:
        cp = os.path.join(ctx.out, "copy_%s.sbk" % c["crew"])
        _sb(ctx, st, "copy", "--crew", c["crew"], "-o", cp)
        ctx.run([EXE, "--copy", cp, "apply", c["wo"]], env=ENV)
        if c["crew"] in merge:
            ctx.run([EXE, "--copy", cp, "changeset", "-o", cp + ".changes"], env=ENV)
            _sb(ctx, st, "merge", cp + ".changes")
    return _sb(ctx, st, "copies")


def _hashes(st):
    out = {}
    for root, _, files in os.walk(st):
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, st)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


def act_store_layout(ctx, folders):
    st, r = _store(ctx, folders)
    r["result"] = "".join("%s %s\n" % kv for kv in sorted(_hashes(st).items()))
    return r


def act_store_edit_diff(ctx, folders, edits):
    st, _ = _store(ctx, folders)
    a = _hashes(st)
    r = _sb(ctx, st, "apply", edits)
    b = _hashes(st)
    lines = ["added " + k for k in b if k not in a] + ["removed " + k for k in a if k not in b] + \
        ["changed " + k for k in b if k in a and a[k] != b[k]]
    r["result"] = "\n".join(sorted(lines)) + "\n"
    return r


def act_migrated_show(ctx, folders, closure):
    st, _ = _store(ctx, folders)
    cp = os.path.join(ctx.out, "copy_M.sbk")
    _sb(ctx, st, "copy", "--crew", "M", "-o", cp)
    st2 = os.path.join(ctx.out, "migrated")
    ctx.run([EXE, "--store", st2, "migrate-copy", cp], env=ENV)
    return _sb(ctx, st2, "show", closure)


def act_trace_many(ctx, folders, accounts_file):
    st, r = _store(ctx, folders)
    res = ""
    for a in open(accounts_file).read().split():
        res += "== trace %s ==\n" % a + _txt(_sb(ctx, st, "trace", "--account", a))
    r["result"] = res
    return r


def act_trace_all(ctx, folders):
    st, _ = _store(ctx, folders)
    return _sb(ctx, st, "trace-all", timeout=600)


def act_gis_export(ctx, folders, format, closure=None):
    st, _ = _store(ctx, folders)
    out = os.path.join(ctx.out, "plant." + format)
    r = _sb(ctx, st, "export", format, "-o", out)
    if r["rc"] != 0 or not os.path.exists(out):
        return r
    text = ctx.read(out)
    if format == "geojson":
        feats = json.loads(text)["features"]
        pts = [f for f in feats if f["geometry"]["type"] == "Point"]
        lns = [f for f in feats if f["geometry"]["type"] == "LineString"]
        mine = [f for f in feats if closure and closure in json.dumps(f.get("properties", {}))]
        r["result"] = "points: %d\nlines: %d\n%s\n" % (len(pts), len(lns), json.dumps(mine[:1]))
    else:
        pms = re.findall(r"<Placemark\b.*?</Placemark>", text, re.S)
        mine = [p for p in pms if closure and closure in p]
        r["result"] = "placemarks: %d\n%s\n" % (len(pms), mine[0] if mine else "")
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "./..."], env=ENV, timeout=600)
