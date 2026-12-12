# Reference CLI adapter for pciplan, hand-written 2026-12-12 against the idea file's "Test surface"
# (`pciplan --state DIR load|check|assign|plan|optimise|border ...`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Plan state goes to ctx.out.
import csv
import io
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j && ctest --test-dir build -N"
EXE = ["build/pciplan"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _st(ctx):
    return EXE + ["--state", os.path.join(ctx.out, "state")]


def _load(ctx, cm, inventory, ho_stats=None):
    for f in cm:
        r = ctx.run(_st(ctx) + ["load", "cm", f], timeout=600)
        if r["rc"]:
            return r
    for f in inventory:
        r = ctx.run(_st(ctx) + ["load", "inventory", f], timeout=600)
        if r["rc"]:
            return r
    for f in ho_stats or []:
        r = ctx.run(_st(ctx) + ["load", "ho", f])
        if r["rc"]:
            return r
    return None


def _opts(virtual=None, remove_cell=None):
    return (["--virtual-neighbours"] if virtual else []) + (["--without", remove_cell] if remove_cell else [])


def _types(text, types):
    if not types:
        return text
    rows = [r for r in csv.reader(io.StringIO(text)) if r]
    keep = [rows[0]] + [r for r in rows[1:] if len(r) > 2 and r[2].strip() in types] if rows else []
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(keep)
    return buf.getvalue()


def act_conflicts(ctx, cm, inventory, virtual=None, ho_stats=None, remove_cell=None, types=None):
    r = _load(ctx, cm, inventory, ho_stats)
    if r:
        return _both(r)
    s = ctx.run(_st(ctx) + ["check", "--csv"] + _opts(virtual, remove_cell), timeout=600)
    s["result"] = _types(s.get("out") or "", types)
    return s


def act_totals(ctx, cm, inventory, virtual=None, ho_stats=None, remove_cell=None):
    r = _load(ctx, cm, inventory, ho_stats)
    if r:
        return _both(r)
    s = ctx.run(_st(ctx) + ["check", "--totals", "--csv"] + _opts(virtual, remove_cell), timeout=600)
    s["result"] = s.get("out") or ""
    return s


def _assign(ctx, cm, inventory, new_cells, venues, border, virtual, ho_stats):
    r = _load(ctx, cm, inventory, ho_stats)
    if r:
        return r
    r = ctx.run(_st(ctx) + ["load", "venues", venues])
    if r["rc"]:
        return r
    r = ctx.run(_st(ctx) + ["load", "border", border])
    if r["rc"]:
        return r
    r = ctx.run(_st(ctx) + ["assign", new_cells, "--csv"] + _opts(virtual))
    return r if r["rc"] else ("ok", r)


def _report(ctx, report, virtual, r_assign=None, base="base"):
    if report == "assignments":
        x = r_assign
    elif report == "diff":
        x = ctx.run(_st(ctx) + ["plan", "diff", base, "latest", "--csv"])
    elif report == "hard":
        x = ctx.run(_st(ctx) + ["check", "--csv"] + _opts(virtual))
        x["out"] = _types(x.get("out") or "", ["collision", "confusion"])
    elif report == "orders":
        x = ctx.run(_st(ctx) + ["plan", "export", base, "latest"])
    else:
        x = ctx.run(_st(ctx) + ["check", "--totals", "--csv"] + _opts(virtual))
    x["result"] = x.get("out") or ""
    return x


def act_assign(ctx, cm, inventory, new_cells, venues, border, report, virtual=None, ho_stats=None):
    r = _assign(ctx, cm, inventory, new_cells, venues, border, virtual, ho_stats)
    if not isinstance(r, tuple):
        return _both(r)
    return _report(ctx, report, virtual, r[1])


def act_retune(ctx, cm, inventory, new_cells, venues, border, retune_list, report, virtual=None):
    r = _assign(ctx, cm, inventory, new_cells, venues, border, virtual, None)
    if not isinstance(r, tuple):
        return _both(r)
    x = ctx.run(_st(ctx) + ["plan", "apply", retune_list])
    if x["rc"]:
        return _both(x)
    return _report(ctx, report, virtual, base="previous")


def act_optimise(ctx, cm, inventory, venue, budget, report, ho_stats=None, virtual=None, locked=None):
    r = _load(ctx, cm, inventory, ho_stats)
    if r:
        return _both(r)
    x = ctx.run(_st(ctx) + ["optimise", venue, "--budget", str(budget)] + (["--locked", locked] if locked else [])
                + _opts(virtual), timeout=600)
    if x["rc"]:
        return _both(x)
    return _report(ctx, report, virtual, base="previous")


def act_border_check(ctx, cm, inventory, border, report, venues=None):
    r = _load(ctx, cm, inventory)
    if r:
        return _both(r)
    if venues:
        r = ctx.run(_st(ctx) + ["load", "venues", venues])
        if r["rc"]:
            return _both(r)
    s = ctx.run(_st(ctx) + ["border", "check", "--by", "venue" if report == "venues" else "cell", "--csv"] + list(border),
                timeout=600)
    s["result"] = s.get("out") or ""
    return s
