# Reference CLI adapter for atollgen, hand-written against the test surface in the idea file. No build exists yet: a worked
# example for the adapter writer; every flag and path is a guess.
# REF-EXE: bin/atoll
import os, re, sys, shutil

BUILD = "go build -o bin/atoll ./cmd/atoll"
W = "-512,-512,1024,1024"


def _a(ctx, *a): return ctx.run([os.path.join(ctx.src, "bin", "atoll")] + [str(x) for x in a], timeout=900)
def smoke(ctx): return _a(ctx, "--help")
def _t(ctx, tool, *a): return ctx.run([sys.executable, "-I", tool] + [str(x) for x in a], timeout=900)["out"].strip()
def _p(ctx, n): return os.path.join(ctx.out, n)
def _all(r): return (r.get("out") or "") + (r.get("err") or "")


def _map(ctx, seed, box, n, *o): p = _p(ctx, n); r = _a(ctx, "map", seed, "--box", box, "--out", p, *o); return p, r
def _hist(ctx, seed, box, n, *o): p = _p(ctx, n); r = _a(ctx, "history", seed, "--box", box, "--out-dir", p, *o); return p, r


def act_map(ctx, seed, box, tool, show, opts):
    p, r = _map(ctx, seed, box, "m.txt", *opts.split())
    if r["rc"] == 0: r["result"] = _t(ctx, tool, *[p if x == "@" else x for x in show.split()])
    return r


def act_twice(ctx, seed, other, box, tool):
    p, r = _map(ctx, seed, box, "a.txt"); q, _ = _map(ctx, seed, box, "b.txt"); o, _ = _map(ctx, other, box, "c.txt"); r["result"] = "again %s, other seed %s" % (_t(ctx, tool, "same", p, q), _t(ctx, tool, "different", p, o)); return r


def act_at(ctx, seed, cells, tool):
    p, r = _map(ctx, seed, "0,0,256,256", "m.txt"); H = open(p).read().split("[height]\n")[1].split("\n"); o = []
    for c in cells.split(): x, y = map(int, c.split(",")); r = _a(ctx, "at", seed, x, y); o.append("ok" if r["out"].strip() == "height " + H[y].split()[x] else r["out"].strip())
    r["result"] = " ".join(o); return r


def act_regions(ctx, seed, lists, box, tool):
    """the same regions in several orders and choices, and one box that holds them all"""
    D = []
    for i, l in enumerate(lists.split("|")):
        f = _p(ctx, "l%d.txt" % i); open(f, "w").write(l.replace(" ", "\n").replace(",", " ") + "\n"); d = _p(ctx, "d%d" % i); r = _a(ctx, "regions", seed, "--list", f, "--out-dir", d); D.append(d)
        if r["rc"]: return r
    p, r = _map(ctx, seed, box, "m.txt"); n = sorted(set(sum((os.listdir(d) for d in D), []))); bad = [x for x in n if len({open(os.path.join(d, x), "rb").read() for d in D if os.path.exists(os.path.join(d, x))}) != 1]
    r["result"] = ("other cells in another order: " + bad[0]) if bad else "%d regions, %s" % (len(n), _t(ctx, tool, "inside", p, *[os.path.join(next(d for d in D if os.path.exists(os.path.join(d, x))), x) for x in n])); return r


def act_list(ctx, seed, box, tool):
    p, r = _map(ctx, seed, box, "m.txt"); q = _a(ctx, "islands", seed, "--box", box); open(_p(ctx, "i.csv"), "w").write(q["out"]); q["result"] = _t(ctx, tool, "islands", p, _p(ctx, "i.csv")); return q


def _campaign(ctx, seed, visits):
    d = _p(ctx, "camp"); r = _a(ctx, "campaign", d, "--seed", seed)
    for v in visits.split(): r = _a(ctx, "visit", d, *v.split(","))
    return d, r


def act_handout(ctx, seed, visits, box, tool, show):
    d, r = _campaign(ctx, seed, visits)
    if r["rc"]: return r
    if show == "again": b = open(os.path.join(d, "campaign.txt")).read(); r = _a(ctx, "campaign", d, "--seed", 99); r["result"] = "unchanged" if open(os.path.join(d, "campaign.txt")).read() == b else "overwritten"; return r
    p, _ = _map(ctx, seed, box, "m.txt", "--campaign", d) if False else _map(ctx, seed, box, "m.txt"); o = _p(ctx, "h.txt")
    if show == "seen": r = _a(ctx, "seen", d); open(o, "w").write(r["out"])
    else: r = _a(ctx, "handout", d, "--box", box, "--out", o)
    r["result"] = _t(ctx, tool, show, p, d, o); return r


def act_history(ctx, seed, box, inner, tool, show, names):
    o = ["--names", names] if names else []; h, r = _hist(ctx, seed, box, "h", *o)
    if r["rc"]: return r
    if show == "rules": x, y, w, g = map(int, box.split(",")); p, _ = _map(ctx, seed, box, "m.txt"); r["result"] = _t(ctx, tool, "history", h, p, *(["big"] if w >= 1024 else []))
    elif show == "story": q, _ = _hist(ctx, seed, inner, "q", *o); r["result"] = _t(ctx, tool, "story", h, q)
    elif show == "names": r["result"] = _t(ctx, tool, "names", h, names)
    elif show == "namesany": r["result"] = _t(ctx, tool, "namesany", h)
    elif show == "oldnames": q = _a(ctx, "oldnames", seed, "--box", box, *o); open(_p(ctx, "o.csv"), "w").write(q["out"]); r["result"] = _t(ctx, tool, "oldnames", _p(ctx, "o.csv"), h)
    return r


def act_changes(ctx, seed, tool, show):
    """what players do on the home island: names of places and cells come from the world itself"""
    B = "0,0,256,256"; d, r = _campaign(ctx, seed, "128,128,9"); h, _ = _hist(ctx, seed, B, "h0"); m, _ = _map(ctx, seed, B, "m0.txt"); a, ap, b, bp, ruin = _t(ctx, tool, "pick", h, "places").split(); C = dict(x.split("=") for x in _t(ctx, tool, "pick", m, "cells").split()); dry = C["dry"].split(","); new = "1" if bp != "1" else "2"
    if show == "refused":
        o = []; f = os.path.join(d, "campaign.txt"); t = open(f).read()
        for c in (["1001", "burn", "nosuchplace"], ["1001", "burn", ruin], ["1001", "take", a, ap], ["1001", "take", a, "10"], ["1001", "height"] + C["sea"].split(",")[:2] + ["5"], ["1001", "height"] + C["river"].split(",")[:2] + ["5"], ["1001", "height"] + dry[:2] + ["0"], ["900", "burn", a]):
            if c[2] == "-": o.append("2"); continue
            o.append(str(_a(ctx, "change", d, *c)["rc"]))
        r["result"] = " ".join(o) + (" unchanged" if open(f).read() == t else " written"); r["rc"] = 0; return r
    L = [["1001", "burn", a], ["1002", "found"] + dry[:2] + ["4", "12", "Camp", "Regret"], ["1002", "take", b, new], ["1003", "height"] + dry[:2] + [str(int(dry[2]) + 37)]] + ([["1004", "rename", b, "Biscuit", "Town"]] if show == "rename" else [])
    for c in L:
        r = _a(ctx, "change", d, *c)
        if r["rc"]: return r
    h1, r = _hist(ctx, "-", B, "h1", "--campaign", d) if False else (_p(ctx, "h1"), _a(ctx, "history", "--campaign", d, "--box", B, "--out-dir", _p(ctx, "h1"))); m1 = _p(ctx, "m1.txt"); _a(ctx, "map", "--campaign", d, "--box", B, "--out", m1)
    P = {l.split(",")[0]: l.split(",") for l in open(os.path.join(h1, "places.csv"), encoding="utf-8").read().splitlines()[1:]}; H = open(m1).read().split("[height]\n")[1].split("\n"); x, y = int(dry[0]), int(dry[1])
    if show == "rules": r["result"] = _t(ctx, tool, "history", h1, m1)
    elif show == "rename": r["result"] = "%s / %s" % (P[b][6], P[b][0] == b)
    elif show == "done": r["result"] = "burnt %s, taken %s, founded %s, height %s, players %d" % (P[a][4], P[b][3] == new, ",".join(P["c2"][1:]) == ",".join(dry[:2] + ["4", "lives", "12", "Camp Regret"]), H[y].split()[x] == str(int(dry[2]) + 37), open(os.path.join(h1, "events.csv")).read().count(",players"))
    elif show == "others": h2, _ = _hist(ctx, seed, B, "h2"); m2, _ = _map(ctx, seed, B, "m2.txt"); r["result"] = " ".join(_t(ctx, tool, "same", p, q) for p, q in ((m, m2), (os.path.join(h, "places.csv"), os.path.join(h2, "places.csv")), (os.path.join(h, "events.csv"), os.path.join(h2, "events.csv"))))
    return r


def act_atlas(ctx, seed, box, scale, looks, places, tool):
    p = _p(ctx, "a.txt"); r = _a(ctx, "atlas", seed, "--box", box, "--scale", scale, "--out", p, *(["--places", "yes"] if places == "yes" else []))
    if r["rc"] or not looks: return r
    M = [_map(ctx, seed, b, "m%d.txt" % i)[0] for i, b in enumerate(looks.split())]; h = _hist(ctx, seed, looks.split()[0], "h")[0] if places == "yes" else "-"; r["result"] = _t(ctx, tool, "atlas", p, h, *M); return r


def act_old_campaign(ctx, seed, tool, show):
    """a campaign.txt as it was before there were generations, with visits on the home island and on a second one found in the world"""
    old, r = _map(ctx, seed, W, "old.txt", "--gen", 1)
    if r["rc"]: return r
    new, _ = _map(ctx, seed, W, "new.txt", "--gen", 2); s = _t(ctx, tool, "pick", old, "second").split(); home = dict(x.split("=") for x in _t(ctx, tool, "pick", _map(ctx, seed, "0,0,256,256", "h.txt", "--gen", 1)[0], "cells").split())["dry"].split(",")
    d = _p(ctx, "camp"); os.makedirs(d); open(os.path.join(d, "campaign.txt"), "w").write("seed %s\nvisit 128 128 12\nvisit %s 6\nchange 1003 height %s %s %d\n" % (seed, s[0].replace(",", " "), home[0], home[1], int(home[2]) + 5))
    if show == "lift": r = _a(ctx, "lift", d, *s[0].split(","))
    now = _p(ctx, "now.txt"); r = _a(ctx, "map", "--campaign", d, "--box", W, "--out", now)
    if r["rc"] == 0: r["result"] = _t(ctx, tool, "rivers", now, 1) if show == "rivers" else _t(ctx, tool, "gens", old, new, now, d)
    return r


def act_new_campaign(ctx, seed, tool):
    d, r = _campaign(ctx, seed, "128,128,10"); p = _p(ctx, "n.txt"); r = _a(ctx, "map", "--campaign", d, "--box", W, "--out", p); r["result"] = _t(ctx, tool, "reefs", p, "yes"); return r


def act_route(ctx, seed, box, start, end, on, tool):
    """start and end: X,Y or `second` for the mountain of another island"""
    p, _ = _map(ctx, seed, box, "m.txt"); s = _t(ctx, tool, "pick", p, "second").split(); A, B = (s[0] if q == "second" else q for q in (start, end)); r = _a(ctx, "route", seed, "--box", box, "--from", A, "--to", B, *(["--on", "foot"] if on else []))
    if r["rc"] == 0: o = _p(ctx, "r.txt"); open(o, "w").write(r["out"]); r["result"] = _t(ctx, tool, "route", p, o, *A.split(","), *B.split(","), *([on] if on else []))
    return r
