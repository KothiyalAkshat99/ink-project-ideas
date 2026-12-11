"""Reference column packer: proves every fixture order can be planned under Liam's rules (not an optimum).

Cartons are stacked in single-footprint columns (600x400, 400x300 or 300x200 modules); columns fill 600x400
quadrants (1, 2 or 4 columns); quadrants fill pallets. Rules honoured: footprint, height, weight, 100 % support,
upright cartons, stack load (column above), BOTTOM_ONLY at the deck, TOP_ONLY at the top, and (mode 'reach')
front-row quadrants hold earlier drops than back-row quadrants with one drop per quadrant.
"""
import math

QUADS = [(0, 0), (600, 0), (0, 400), (600, 400)]     # front row first (y = 0 is the open face)


def module(sk):
    a, b = sorted([sk["L"], sk["W"]], reverse=True)
    return (a, b)


def columns(cartons, skus, hmax):
    """cartons: list of dicts {sku, order, drop}; all of one footprint. Returns columns bottom-up."""
    key = lambda c: ({"BOTTOM_ONLY": 0, "": 1, "TOP_ONLY": 2}[skus[c["sku"]]["rule"]], -c["drop"],
                     -skus[c["sku"]]["kg"], c["sku"], c["order"])
    cols = []
    for c in sorted(cartons, key=key):
        sk = skus[c["sku"]]
        for col in cols:
            if col["closed"] or sk["rule"] == "BOTTOM_ONLY" or col["h"] + sk["H"] > hmax:
                continue
            if any(col["load"][i] + sk["kg"] > skus[b["sku"]]["top"] + 1e-9 for i, b in enumerate(col["items"])):
                continue
            if c["drop"] > min(b["drop"] for b in col["items"]):
                continue
            col["load"] = [x + sk["kg"] for x in col["load"]]
            col["items"].append(c); col["load"].append(0.0); col["h"] += sk["H"]
            col["closed"] = sk["rule"] == "TOP_ONLY"
            break
        else:
            cols.append({"items": [c], "load": [0.0], "h": sk["H"], "closed": sk["rule"] == "TOP_ONLY"})
    return cols


def units(cartons, skus, hmax, mix=False):
    """Group columns into 600x400 quadrant units, one drop per unit."""
    by = {}
    for c in cartons:
        by.setdefault((0 if mix else c["drop"], module(skus[c["sku"]])), []).append(c)
    out = []
    for (drop, mod), cs in sorted(by.items(), key=lambda kv: (kv[0][0], -kv[0][1][0] * kv[0][1][1])):
        cols = columns(cs, skus, hmax)
        per = {(600, 400): 1, (400, 300): 2, (300, 200): 4}[mod]
        for k in range(0, len(cols), per):
            grp = cols[k:k + per]
            kg = sum(skus[i["sku"]]["kg"] for col in grp for i in col["items"])
            out.append({"drop": min(i["drop"] for col in grp for i in col["items"]), "mod": mod, "cols": grp, "kg": kg})
    return out


def place(unit, qx, qy, skus):
    rows = []
    mod = unit["mod"]
    if mod == (600, 400):
        slots, dims = [(0, 0)], (600, 400)
    elif mod == (400, 300):
        slots, dims = [(0, 0), (300, 0)], (300, 400)
    else:
        slots, dims = [(0, 0), (300, 0), (0, 200), (300, 200)], (300, 200)
    for col, (sx, sy) in zip(unit["cols"], slots):
        z = 0.0
        for it in col["items"]:
            sk = skus[it["sku"]]
            rows.append({"order": it["order"], "sku": it["sku"], "drop": it["drop"], "x": qx + sx, "y": qy + sy, "z": z,
                         "l": dims[0], "w": dims[1], "h": sk["H"]})
            z += sk["H"]
    return rows


def cog_off(placed, skus):
    t = sum(skus[r["sku"]]["kg"] for r in placed)
    mx = sum(skus[r["sku"]]["kg"] * (r["x"] + r["l"] / 2) for r in placed) / t
    my = sum(skus[r["sku"]]["kg"] * (r["y"] + r["w"] / 2) for r in placed) / t
    return math.hypot(mx - 600, my - 400)


def pack(cartons, skus, ptype, mode="per_drop"):
    """mode: per_drop (one drop per pallet), reach (drops share pallets, front row earlier), fewest (any mix)."""
    hmax = ptype["max_total_height_mm"] - ptype["deck_height_mm"]
    us = units(cartons, skus, hmax, mix=(mode == "fewest"))
    pallets = []
    if mode == "per_drop":
        groups = {}
        for u in us:
            groups.setdefault(u["drop"], []).append(u)
        seqs = [sorted(g, key=lambda u: -u["kg"]) for _, g in sorted(groups.items())]
    else:
        seqs = [sorted(us, key=lambda u: (u["drop"], -u["kg"])) if mode == "reach" else sorted(us, key=lambda u: -u["kg"])]
    for seq in seqs:
        if mode == "reach":
            cur = []
            for u in seq:
                if len(cur) == 4 or sum(x["kg"] for x in cur) + u["kg"] > ptype["max_load_kg"]:
                    pallets.append(cur); cur = []
                cur.append(u)
            if cur:
                pallets.append(cur)
            continue
        # balanced: as few pallets as the unit count and weight allow, units dealt heaviest first to the lightest pallet
        n = max(math.ceil(len(seq) / 4), math.ceil(sum(u["kg"] for u in seq) / ptype["max_load_kg"]))
        while True:
            bins = [[] for _ in range(n)]
            ok = True
            for u in sorted(seq, key=lambda u: -u["kg"]):
                cand = [b for b in bins if len(b) < 4 and sum(x["kg"] for x in b) + u["kg"] <= ptype["max_load_kg"]]
                if not cand:
                    ok = False
                    break
                min(cand, key=lambda b: (sum(x["kg"] for x in b), len(b))).append(u)
            if ok:
                break
            n += 1
        pallets += bins
    out = []
    for k, us4 in enumerate(pallets):
        best = None
        if len(us4) == 1:
            layouts = [[(300, 200)]]
        elif len(us4) == 2:
            layouts = [[(0, 200), (600, 200)], [(300, 0), (300, 400)]]
        else:
            import itertools
            layouts = [list(p) for p in itertools.permutations(QUADS, len(us4))]
            if len(us4) == 3:
                for tri in ([(0, 0), (600, 0), (300, 400)], [(300, 0), (0, 400), (600, 400)]):
                    layouts += [list(p) for p in itertools.permutations(tri)]
        for lay in layouts:
            if mode == "reach":   # earlier drops in front: unit order is by drop, front slots (y=0) first
                ys = [q[1] for q in lay]
                if any(us4[i]["drop"] < us4[j]["drop"] and ys[i] > ys[j] for i in range(len(us4)) for j in range(len(us4))):
                    continue
            rows = [r for u, (qx, qy) in zip(us4, lay) for r in place(u, qx, qy, skus)]
            off = cog_off(rows, skus)
            if best is None or off < best[0] - 1e-9:
                best = (off, rows)
        out.append(best[1])
    return out
