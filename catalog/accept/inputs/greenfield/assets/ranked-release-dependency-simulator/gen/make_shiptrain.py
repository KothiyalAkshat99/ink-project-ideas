#!/usr/bin/env python3
"""shiptrain assets: a fictional fintech's design-system pnpm monorepo snapshot (package.json files only,
pnpm-workspace.yaml, .changeset/ with pending changesets), the team's release-policy.yaml, a branch snapshot with a
production dependency cycle, a CI artifact manifest with a failed upload and a stale tarball, a 900-package generated
workspace, last train's saved plan, and truth from a reference implementation of the policy.
Python 3 stdlib only. Seeded, deterministic.
Usage: python3 -I gen/make_shiptrain.py
"""
import datetime as dt
import hashlib
import json
import random
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 3388
SCOPE = "@carambola"
ORDER = {"patch": 0, "minor": 1, "major": 2}


# ------------------------------------------------------------------ semver (subset used by the fixtures)
def parse_v(v):
    a, b, c = v.split(".")
    return int(a), int(b), int(c)


def inc(v, kind):
    a, b, c = parse_v(v)
    return {"major": f"{a + 1}.0.0", "minor": f"{a}.{b + 1}.0", "patch": f"{a}.{b}.{c + 1}"}[kind]


def satisfies(v, rng):
    x = parse_v(v)
    for alt in rng.split("||"):
        ok = True
        for part in alt.split():
            if part.startswith("^"):
                a, b, c = parse_v(part[1:])
                lo = (a, b, c)
                hi = (a + 1, 0, 0) if a > 0 else ((0, b + 1, 0) if b > 0 else (0, 0, c + 1))
                ok &= lo <= x < hi
            elif part.startswith("~"):
                a, b, c = parse_v(part[1:])
                ok &= (a, b, c) <= x < (a, b + 1, 0)
            elif part.startswith(">="):
                ok &= x >= parse_v(part[2:])
            elif part.startswith("<"):
                ok &= x < parse_v(part[1:])
            else:
                ok &= x == parse_v(part)
        if ok:
            return True
    return False


# ------------------------------------------------------------------ the design-system workspace
W = "workspace:^"
PKGS = [
    # name, version, private, dependencies, peerDependencies, devDependencies, folder
    ("tokens", "5.4.2", False, {}, {}, {}),
    ("fonts", "2.1.0", False, {}, {}, {}),
    ("icons", "6.3.0", False, {"tokens": W}, {}, {}),
    ("utils", "3.8.1", False, {}, {}, {}),
    ("hooks", "4.2.0", False, {"utils": W}, {"react": "^18.2.0"}, {}),
    ("theme", "5.1.3", False, {"tokens": W, "fonts": W}, {}, {}),
    ("i18n", "2.4.0", False, {"utils": W}, {}, {}),
    ("motion", "1.9.2", False, {"tokens": W}, {}, {}),
    ("react", "9.2.0", False, {"theme": W, "hooks": W, "utils": W}, {"tokens": W, "react": "^18.2.0"}, {"test-utils": "workspace:*"}),
    ("test-utils", "0.4.0", True, {"react": "workspace:*"}, {}, {}),
    ("icons-react", "6.3.1", False, {"icons": W}, {"react": W}, {}),
    ("button", "4.6.0", False, {"react": W, "tokens": "^5.2.0", "icons-react": W}, {}, {"test-utils": "workspace:*"}),
    ("input", "4.3.2", False, {"react": W}, {}, {}),
    ("select", "3.7.0", False, {"react": W, "input": W, "icons-react": W}, {}, {}),
    ("modal", "3.2.1", False, {"react": W, "motion": W, "button": W}, {}, {}),
    ("tooltip", "2.8.0", False, {"react": W, "motion": W}, {}, {}),
    ("table", "5.0.4", False, {"react": W, "icons-react": W, "pagination": W}, {}, {}),
    ("pagination", "2.2.0", False, {"react": W, "button": W}, {}, {}),
    ("charts", "3.1.0", False, {"tokens": "^5.0.0", "theme": W}, {"react": W}, {}),
    ("datepicker", "2.9.1", False, {"react": W, "input": W, "i18n": W}, {}, {}),
    ("toast", "1.6.0", False, {"react": W, "motion": W, "icons-react": W}, {}, {}),
    ("tabs", "2.0.3", False, {"react": W}, {}, {}),
    ("card", "1.4.0", False, {"react": W, "theme": W}, {}, {}),
    ("avatar", "1.3.2", False, {"react": W, "icons": "~6.3.0"}, {}, {}),
    ("badge", "1.2.0", False, {"react": W, "tokens": W}, {}, {}),
    ("layout", "3.0.0", False, {"react": W, "theme": W}, {}, {}),
    ("form", "4.1.0", False, {"input": W, "select": W, "datepicker": "2.9.1", "button": W}, {}, {}),
    ("dropdown", "2.5.0", False, {"react": W, "menu": "~2.5.0"}, {}, {}),
    ("menu", "2.5.0", False, {"react": W, "icons-react": W}, {}, {}),
    ("stepper", "1.1.0", False, {"react": W, "button": W}, {}, {}),
    ("skeleton", "1.0.4", False, {"react": W, "motion": W}, {}, {}),
    ("a11y", "2.3.0", False, {"utils": W}, {}, {}),
    ("dashboard", "1.8.0", False, {"charts": W, "card": W, "layout": W, "table": W}, {}, {}),
    ("codemods", "3.0.1", False, {"utils": W}, {}, {"react": "workspace:*"}),
    ("eslint-config", "7.0.0", False, {}, {}, {}),
    ("tsconfig", "2.0.0", True, {}, {}, {}),
    ("docs", "0.0.0", True, {"react": "workspace:*", "charts": "workspace:*", "form": "workspace:*"}, {}, {}),
    ("storybook-addon", "1.2.0", False, {"theme": W}, {"react": W}, {"tokens": "^5.0.0"}),
]
CHANGESETS = [
    ("brave-tokens-rename", {"tokens": "major"}, "Rename spacing tokens to the 4 px scale (space-1 ... space-12); old names removed."),
    ("quiet-icons-sprite", {"icons": "major"}, "Drop the legacy SVG sprite build; icons ship as individual ES modules only."),
    ("tidy-hooks-cleanup", {"hooks": "minor"}, "Add useMediaQuery; deprecate useBreakpoint."),
    ("lucky-charts-axis", {"charts": "minor"}, "Time axis supports business-day gaps."),
    ("calm-datepicker-fix", {"datepicker": "patch", "i18n": "patch"}, "Fix pt-BR month names in the datepicker header."),
    ("red-button-loading", {"button": "minor"}, "Button gets a loading state with an accessible label."),
    ("odd-docs-note", {"docs": "patch"}, "Docs: release notes page."),
]


def full(n):
    return f"{SCOPE}/{n}"


def pkg_json(name, ver, private, d, p, v):
    def ext(m):
        return {(full(k) if k != "react" or not m[k].startswith("^18") else "react"): m[k] for k in m}
    j = {"name": full(name), "version": ver}
    if private:
        j["private"] = True
    else:
        j["publishConfig"] = {"access": "public"}
    j.update({"type": "module", "main": "./dist/index.js", "types": "./dist/index.d.ts", "files": ["dist"],
              "scripts": {"build": "tsup src/index.ts --dts", "test": "vitest run"}})
    if d:
        j["dependencies"] = ext(d)
    if p:
        j["peerDependencies"] = ext(p)
    if v:
        j["devDependencies"] = ext(v)
    return json.dumps(j, indent=2) + "\n"


def model(pkgs):
    m = {}
    for name, ver, private, d, p, v in pkgs:
        m[name] = dict(version=ver, private=private,
                       deps={k: r for k, r in d.items() if not (k == "react" and r.startswith("^18"))},
                       peers={k: r for k, r in p.items() if not (k == "react" and r.startswith("^18"))},
                       dev=dict(v))
    return m


def effective(rng, old):
    if rng.startswith("workspace:"):
        return None       # rewritten at publish
    return rng


def compute_bumps(m, changesets, ignore=("docs",)):
    bump, cause = {}, {}
    warnings = []
    for cid, items, _ in changesets:
        for n, k in items.items():
            if m[n]["private"] or n in ignore:
                warnings.append(f"{cid}: {n} is private/ignored")
                continue
            if n not in bump or ORDER[k] > ORDER[bump[n]]:
                bump[n], cause[n] = k, cid
    changed = True
    while changed:
        changed = False
        for n, info in m.items():
            if info["private"]:
                continue
            for dep, rng in info["deps"].items():
                if dep in bump and n not in bump:
                    bump[n], cause[n] = "patch", f"dependency {dep}"
                    changed = True
            for dep, rng in info["peers"].items():
                if dep in bump:
                    newv = inc(m[dep]["version"], bump[dep])
                    r = rng if not rng.startswith("workspace:") else "^" + m[dep]["version"]
                    if not satisfies(newv, r) and ORDER.get(bump.get(n), -1) < ORDER["major"]:
                        bump[n], cause[n] = "major", f"peer {dep} leaves {r}"
                        changed = True
    newv = {n: inc(m[n]["version"], k) for n, k in bump.items()}
    return bump, newv, cause, warnings


def root_cause(n, cause):
    seen = set()
    while n not in seen:
        seen.add(n)
        c = cause[n]
        if c.startswith("dependency "):
            n = c.split(" ")[1]
        elif c.startswith("peer "):
            n = c.split(" ")[1]
        else:
            return c
    return cause[n]


def broken_ranges(m, newv, cause):
    out = []
    for n, info in sorted(m.items()):
        for kind in ("deps", "peers"):
            for dep, rng in info[kind].items():
                if dep in newv and not rng.startswith("workspace:") and not satisfies(newv[dep], rng):
                    out.append(dict(package=n, dependency=dep, range=rng, new=newv[dep], kind=kind,
                                    changeset=root_cause(dep, cause)))
    return out


def edges(m, newv):
    e = {n: set() for n in newv}
    for n in newv:
        for kind in ("deps", "peers"):
            for dep, rng in m[n][kind].items():
                if dep in newv and (rng.startswith("workspace:") or satisfies(newv[dep], rng)):
                    e[n].add(dep)
    return e


def topo(e):
    indeg = {n: len(v) for n, v in e.items()}
    users = {n: [] for n in e}
    for n, v in e.items():
        for d in v:
            users[d].append(n)
    ready = sorted(n for n, k in indeg.items() if k == 0)
    out = []
    while ready:
        n = ready.pop(0)
        out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                ready.append(u)
                ready.sort()
    return out


POLICY = """# Release policy for the Carambola design system (release engineering, rev 2026-02)
release_windows:
  days: [Tue, Thu]
  time: "10:00"
  timezone: America/Sao_Paulo
train_start: 2026-03-03
qa_hold_days:          # calendar days after train_start before a package with this bump may publish
  major: 7
  minor: 2
  patch: 0
bump_rules:
  own: highest bump among the pending changesets that name the package
  dependencies: a package is bumped at least patch when anything in its dependencies is released (transitively)
  peerDependencies: a package is bumped major when a released peer's new version leaves its peer range; nothing otherwise
  devDependencies: never cause a bump
  private: private packages and packages in .changeset/config.json "ignore" are never bumped or published
ranges:
  workspace_protocol: workspace:^ / workspace:~ / workspace:* are rewritten to the new version at publish and never break
  explicit: explicit ranges in dependencies and peerDependencies are owned by the package team and are NOT rewritten;
    if a new version leaves one, report it with the changeset that caused the release
  dev: devDependencies ranges are not checked
ordering:
  prerequisite: a released package in dependencies or peerDependencies whose new version the range accepts
  ties: alphabetical by package name
  same_window: a package may publish in the same window as its prerequisites, after them
cycles:
  dev_only: a cycle with at least one devDependencies edge is reported and broken at the dev edge
  production: a cycle made only of dependencies / peerDependencies edges is an error; no plan is produced
artifacts:
  a package publishes only if CI built its tarball for exactly the planned version and the upload succeeded;
  otherwise it and everything that needs it (prerequisite chains) are blocked
"""


def windows_from(d):
    while d.weekday() not in (1, 3):
        d += dt.timedelta(days=1)
    return d


def calendar(m, bump, newv, e, start, earliest_override=None):
    win = {}
    for n in topo(e):
        early = start + dt.timedelta(days={"major": 7, "minor": 2, "patch": 0}[bump[n]])
        if earliest_override and n in earliest_override:
            early = max(early, earliest_override[n])
        d = windows_from(early)
        for p in e[n]:
            d = max(d, win[p])
        win[n] = d
    return win


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="")


def write_workspace(root, pkgs, changesets, name="carambola-ds"):
    write(root / "package.json", json.dumps({"name": name, "private": True, "packageManager": "pnpm@9.15.0",
                                             "scripts": {"build": "pnpm -r build", "release": "changeset publish"},
                                             "devDependencies": {"@changesets/cli": "^2.27.10", "typescript": "^5.6.3"}},
                                            indent=2) + "\n")
    write(root / "pnpm-workspace.yaml", "packages:\n  - \"packages/*\"\n  - \"tooling/*\"\n")
    write(root / ".changeset" / "config.json", json.dumps({
        "$schema": "https://unpkg.com/@changesets/config@3.0.4/schema.json", "changelog": "@changesets/cli/changelog",
        "commit": False, "fixed": [], "linked": [], "access": "public", "baseBranch": "main",
        "updateInternalDependencies": "patch", "ignore": [full("docs")] if any(p[0] == "docs" for p in pkgs) else []},
        indent=2) + "\n")
    write(root / ".changeset" / "README.md", "# Changesets\n\nRun `pnpm changeset` to add one.\n")
    for name, ver, private, d, p, v in pkgs:
        folder = "tooling" if name in ("eslint-config", "tsconfig", "test-utils") else "packages"
        write(root / folder / name / "package.json", pkg_json(name, ver, private, d, p, v))
    for cid, items, text in changesets:
        fm = "".join(f'"{full(n)}": {k}\n' for n, k in items.items())
        write(root / ".changeset" / f"{cid}.md", f"---\n{fm}---\n\n{text}\n")


def main():
    for d in (S, T, C):
        shutil.rmtree(d, ignore_errors=True)
    T.mkdir(parents=True)
    truth = {}
    m = model(PKGS)
    # s1 workspace without changesets
    write_workspace(S / "s1" / "ds-monorepo", PKGS, [])
    pub = [n for n in m if not m[n]["private"]]
    truth["s1"] = dict(packages=len(PKGS), private=sorted(n for n in m if m[n]["private"]), public=len(pub),
                       internal_edges=dict(deps=sum(len(i["deps"]) for i in m.values()),
                                           peers=sum(len(i["peers"]) for i in m.values()),
                                           dev=sum(len(i["dev"]) for i in m.values())),
                       button_deps={"react": W, "tokens": "^5.2.0", "icons-react": W})
    # s2 changesets
    root2 = S / "s2" / "ds-monorepo" / ".changeset"
    for cid, items, text in CHANGESETS:
        fm = "".join(f'"{full(n)}": {k}\n' for n, k in items.items())
        write(root2 / f"{cid}.md", f"---\n{fm}---\n\n{text}\n")
    bump, newv, cause, warns = compute_bumps(m, CHANGESETS)
    truth["s2"] = dict(released=len(bump), by_kind={k: sum(1 for v in bump.values() if v == k) for k in ORDER},
                       versions=newv, cause=cause, warnings=warns,
                       not_released=sorted(n for n in m if n not in bump))
    # s4 broken ranges
    br = broken_ranges(m, newv, cause)
    truth["s4"] = dict(broken=br, count=len(br), not_broken_decoys=["dropdown -> menu ~2.5.0 (menu 2.5.1)",
                                                                    "storybook-addon devDependencies tokens ^5.0.0 (dev not checked)"])
    # s3 order
    e = edges(m, newv)
    order = topo(e)
    assert len(order) == len(newv)
    truth["s3"] = dict(order=order, first=order[:6], length=len(order),
                       prereq={n: sorted(e[n]) for n in ("button", "charts", "dashboard", "react")})
    # s5 calendar
    write(S / "s5" / "ds-monorepo" / "release-policy.yaml", POLICY)
    start = dt.date(2026, 3, 3)
    cal = calendar(m, bump, newv, e, start)
    truth["s5"] = dict(windows={n: d.isoformat() for n, d in cal.items()},
                       per_window={d: sum(1 for x in cal.values() if x.isoformat() == d) for d in sorted({x.isoformat() for x in cal.values()})},
                       last=max(cal.values()).isoformat())
    # s6 icons slips a week
    cal6 = calendar(m, bump, newv, e, start, earliest_override={"icons": dt.date(2026, 3, 16)})
    delayed = sorted(n for n in cal if cal6[n] != cal[n])
    thursday = sorted(n for n in cal6 if cal6[n] == dt.date(2026, 3, 5))
    truth["s6"] = dict(delayed=delayed, delayed_count=len(delayed), new_dates={n: cal6[n].isoformat() for n in delayed},
                       ships_thursday=thursday, last=max(cal6.values()).isoformat())
    # s7 branch with a production cycle (table <-> pagination) plus the existing dev cycle react <-> test-utils
    pk7 = []
    for row in PKGS:
        name, ver, private, d, p, v = row
        if name == "pagination":
            d = dict(d, table=W)
        pk7.append((name, ver, private, d, p, v))
    write_workspace(S / "s7" / "branches" / "table-pagination-merge", pk7, CHANGESETS)
    truth["s7"] = dict(main_cycles=[["react", "test-utils", "react"]], main_cycle_kind="dev",
                       branch_production_cycle=["pagination", "table", "pagination"],
                       codemods_react_dev_edge="codemods -> react is dev, not a cycle (react does not need codemods)")
    # s8 artifacts
    arts = []
    for n in order:
        ver = newv[n]
        built = ver if n != "tooltip" else m[n]["version"]
        tgz = f"carambola-{n}-{built}.tgz"
        integ = "sha512-" + hashlib.sha512(f"{n}@{built}".encode()).hexdigest()[:86]
        arts.append({"package": full(n), "version": built, "tarball": tgz, "integrity": integ,
                     "uploaded": n != "charts", "job": f"build-{n}", "pipeline": 48213})
    write(S / "s8" / "ds-monorepo" / "ci" / "artifacts-2026-03-10.json",
          json.dumps({"pipeline": 48213, "commit": "9c41e07b2d", "finished_at": "2026-03-09T22:41:07-03:00", "artifacts": arts}, indent=2) + "\n")
    bad = {"charts", "tooltip"}
    blocked = set(bad)
    ch = True
    while ch:
        ch = False
        for n in order:
            if n not in blocked and e[n] & blocked:
                blocked.add(n)
                ch = True
    truth["s8"] = dict(blocked=sorted(blocked), missing_upload=["charts"], version_mismatch=["tooltip"],
                       tooltip_built=m["tooltip"]["version"], tooltip_planned=newv["tooltip"],
                       publishable=len(order) - len(blocked))
    # s9 big workspace
    rng = random.Random(SEED)
    N = 900
    names = [f"pkg-{i:03d}" for i in range(N)]
    big = []
    for i, n in enumerate(names):
        layer = i // 100
        d, p, v = {}, {}, {}
        if layer > 0:
            for j in rng.sample(range(0, layer * 100), min(rng.randint(1, 4), layer * 100)):
                d[names[j]] = W if rng.random() < 0.85 else "^" + "1.0.0"
            if rng.random() < 0.08:
                j = rng.randrange(0, layer * 100)
                if names[j] not in d:
                    p[names[j]] = W
        big.append([n, f"1.{rng.randint(0, 9)}.{rng.randint(0, 9)}", rng.random() < 0.03, d, p, v])
    # explicit ranges must match the dependency's current major so only majors break them
    vers = {r[0]: r[1] for r in big}
    for r in big:
        for k in list(r[3]):
            if not r[3][k].startswith("workspace:"):
                r[3][k] = "^" + vers[k]
    # two dev cycles
    for a, b in ((names[850], names[120]), (names[870], names[310])):
        big[names.index(b)][5][a] = "workspace:*"
    big = [tuple(r) for r in big]
    csets = []
    for k in range(40):
        picks = rng.sample(names[:600], rng.randint(1, 3))
        kinds = {p_: rng.choice(["patch", "patch", "minor", "minor", "major"]) for p_ in picks}
        csets.append((f"cs-{k:02d}", kinds, f"Change set {k}."))
    write_workspace(S / "s9" / "platform-monorepo", big, csets, name="platform")
    mb = model(big)
    bb, nb, cb, wb = compute_bumps(mb, csets, ignore=())
    brb = broken_ranges(mb, nb, cb)
    eb = edges(mb, nb)
    ob = topo(eb)
    assert len(ob) == len(nb)
    truth["s9"] = dict(packages=N, released=len(nb), by_kind={k: sum(1 for v in bb.values() if v == k) for k in ORDER},
                       broken=len(brb), first=ob[:3], last=ob[-1], warnings=len(wb), dev_cycles=2)
    # s10 last train's plan (Feb) and its inputs
    feb = [("spring-tokens-shadow", {"tokens": "minor"}, "Shadow tokens for elevation levels 0-5."),
           ("small-table-sticky", {"table": "patch"}, "Sticky header fix in Safari.")]
    m10 = model(PKGS)
    for n, ver in (("tokens", "5.3.0"), ("table", "5.0.3"), ("theme", "5.1.2"), ("react", "9.1.4")):
        m10[n]["version"] = ver
    b10, n10, c10, _ = compute_bumps(m10, feb)
    e10 = edges(m10, n10)
    o10 = topo(e10)
    cal10 = calendar(m10, b10, n10, e10, dt.date(2026, 2, 17))
    plan = {"train": "2026-02-17", "policy_rev": "2026-02", "inputs": {"changesets": [c[0] for c in feb]},
            "steps": [{"step": i + 1, "package": full(n), "from": m10[n]["version"], "to": n10[n], "bump": b10[n],
                       "window": cal10[n].isoformat() + "T10:00-03:00", "prerequisites": sorted(full(x) for x in e10[n])}
                      for i, n in enumerate(o10)]}
    write(S / "s10" / "ds-monorepo" / "trains" / "2026-02-17.plan.json", json.dumps(plan, indent=2) + "\n")
    truth["s10"] = dict(steps=len(order), button_prereq=sorted(e["button"]), button_window=cal["button"].isoformat(),
                        feb_steps=len(o10), feb_first=o10[0])
    # check inputs: a changeset naming an unknown package; malformed front matter
    write(C / "bad-changesets" / "ghost-package.md", f'---\n"{full("sliders")}": minor\n---\n\nNew slider.\n')
    write(C / "bad-changesets" / "broken-frontmatter.md", f'---\n"{full("tokens")}" major\n---\n\nTypo.\n')
    for k, v in truth.items():
        (T / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
