# Reference CLI adapter for fixturegen, hand-written 2026-12-14 against the idea file's test surface
# (`fg draw|check|schedule|constraints|travel|club|washout|edit|merge`). No build exists yet: a worked example for
# the check_adapter LLM; the project layout and dll path are GUESSES.
import csv
import io
import os
import re

BUILD = "dotnet build src/Fg/Fg.fsproj -c Release --source ./packages"
EXE = ["dotnet", "src/Fg/bin/Release/net8.0/fg.dll"]
LINE = re.compile(r"(error line=\d+ col=\d+ code=\w+|constraints ok rules=\d+ sets=\d+)")


def _fg(ctx, args):
    return ctx.run(EXE + args)


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _first(r, prefix):
    for ln in _all(r).splitlines():
        if ln.strip().startswith(prefix):
            return ln.strip()
    return ""


def _cons(constraints):
    return [] if constraints in (None, "", "-") else ["--constraints", constraints]


def _cols(text, cols, key=None):
    """Reshape a CSV the product wrote: keep `cols` (found by header name, any case), optionally sort by `key`."""
    rows = list(csv.reader(io.StringIO((text or "").lstrip("﻿"))))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        return ""
    head = [h.strip().lower() for h in rows[0]]
    idx = [head.index(c) if c in head else None for c in cols]
    data = [[(r[i].strip() if i is not None and i < len(r) else "") for i in idx] for r in rows[1:]]
    if key:
        data.sort(key=lambda r: r[cols.index(key)])
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    w.writerows(data)
    return buf.getvalue()


SCHED = ["id", "date", "start", "venue", "court", "status"]


def smoke(ctx):
    return _fg(ctx, ["--help"])


def act_draw(ctx, season, show):
    out = os.path.join(ctx.out, "draw.csv")
    r = _fg(ctx, ["draw", "--season", season, "--out", out])
    if show == "csv" and r["rc"] == 0:
        r["result"] = ctx.read(out)
    else:
        r["result"] = _all(r)
    return r


def act_check(ctx, season, schedule, constraints, show):
    out = os.path.join(ctx.out, "report.csv")
    r = _fg(ctx, ["check", "--season", season, "--schedule", schedule, "--report", out] + _cons(constraints))
    if show == "report" and r["rc"] == 0:
        r["result"] = _cols(ctx.read(out), ["code", "fixture", "team"])
    else:
        r["result"] = _first(r, "check ")
    return r


def act_schedule(ctx, season, constraints, seed, budget, show):
    out = os.path.join(ctx.out, "sched.csv")
    args = ["schedule", "--season", season, "--seed", str(seed), "--out", out, "--stats"] + _cons(constraints)
    if budget not in (None, "", "-"):
        args += ["--budget", str(budget)]
    r = _fg(ctx, args)
    if r["rc"] == 3 and budget not in (None, "", "-"):
        r["rc"] = 0        # exit 3 = "best I have still has hard rows", an allowed answer under a budget
    if r["rc"] != 0:
        r["result"] = _all(r)
        return r
    if show == "line":
        r["result"] = _first(r, "scheduled ")
    elif show == "nodes":
        m = re.search(r"stats nodes=(\d+)", _all(r))
        r["result"] = m.group(1) if m else ""
    elif show == "file":
        r["result"] = ctx.read(out)
    elif show == "ids":
        rows = list(csv.DictReader(io.StringIO(ctx.read(out).lstrip("﻿"))))
        r["result"] = "".join(sorted(x["id"].strip() + "\n" for x in rows))
    elif show in ("check_line", "cost"):
        c = _fg(ctx, ["check", "--season", season, "--schedule", out, "--report",
                      os.path.join(ctx.out, "report.csv")] + _cons(constraints))
        line = _first(c, "check ")
        c["result"] = line if show == "check_line" else (re.search(r"cost=(\d+)", line) or [None, ""])[1]
        return c
    return r


def act_cons_one(ctx, season, file, cmd):
    r = _fg(ctx, ["constraints", cmd, "--season", season, file])
    if cmd == "show" and r["rc"] == 0:
        r["result"] = r.get("out") or ""
        return r
    m = LINE.search(_all(r))
    r["result"] = m.group(1) if m else _all(r)
    if m:
        r["rc"] = 0
    return r


def act_cons_dir(ctx, season, folder):
    lines = []
    last = None
    for name in sorted(f for f in os.listdir(folder) if f.endswith(".fgc")):
        last = _fg(ctx, ["constraints", "check", "--season", season, os.path.join(folder, name)])
        m = LINE.search(_all(last))
        lines.append(f"{name}: {m.group(1) if m else _all(last).strip()[:80]}")
    last["result"] = "".join(x + "\n" for x in lines)
    last["rc"] = 0
    return last


def act_travel(ctx, season, schedule):
    out = os.path.join(ctx.out, "travel.csv")
    r = _fg(ctx, ["travel", "--season", season, "--schedule", schedule, "--csv", out])
    r["result"] = ctx.read(out) if r["rc"] == 0 else _all(r)
    return r


def act_club(ctx, season, schedule, club):
    out = os.path.join(ctx.out, "club.csv")
    r = _fg(ctx, ["club", "--season", season, "--schedule", schedule, "--club", club, "--csv", out])
    r["result"] = ctx.read(out) if r["rc"] == 0 else _all(r)
    return r


def act_washout(ctx, season, schedule, washed, constraints, show):
    out = os.path.join(ctx.out, "after.csv")
    cand = os.path.join(ctx.out, "candidates.csv")
    args = ["washout", "--season", season, "--schedule", schedule, "--washed", washed, "--out", out] \
        + _cons(constraints) + (["--candidates", cand] if show == "candidates" else [])
    r = _fg(ctx, args)
    if r["rc"] != 0:
        r["result"] = _all(r)
    elif show == "schedule":
        r["result"] = _cols(ctx.read(out), SCHED, key="id")
    elif show == "candidates":
        r["result"] = ctx.read(cand)
    else:
        r["result"] = _first(r, "washout ")
    return r


def _edit(ctx, season, schedule, constraints, script, out):
    return _fg(ctx, ["edit", "--season", season, "--schedule", schedule, "--script", script, "--out", out]
               + _cons(constraints))


def act_edit(ctx, season, schedule, constraints, script, show):
    out = os.path.join(ctx.out, "edited.csv")
    r = _edit(ctx, season, schedule, constraints, script, out)
    if r["rc"] != 0:
        r["result"] = _all(r)
    elif show == "lines":
        r["result"] = r.get("out") or ""
    elif show == "file":
        r["result"] = ctx.read(out)
    else:
        r["result"] = _cols(ctx.read(out), SCHED, key="id")
    return r


def act_merge(ctx, season, base, constraints, ours, theirs, order, show):
    o = os.path.join(ctx.out, "ours.csv")
    t = os.path.join(ctx.out, "theirs.csv")
    _edit(ctx, season, base, constraints, ours, o)
    _edit(ctx, season, base, constraints, theirs, t)
    a, b = (o, t) if order == "ab" else (t, o)
    m = os.path.join(ctx.out, "merged.csv")
    c = os.path.join(ctx.out, "conflicts.csv")
    r = _fg(ctx, ["merge", "--season", season, "--base", base, "--ours", a, "--theirs", b, "--out", m,
                  "--conflicts", c])
    if r["rc"] != 0:
        r["result"] = _all(r)
    elif show == "merged":
        r["result"] = _cols(ctx.read(m), SCHED, key="id")
    elif show == "conflicts":
        r["result"] = _cols(ctx.read(c), ["id", "kind", "with"])
    else:
        r["result"] = _first(r, "merge ")
    return r
