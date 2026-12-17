"""Reference Zorro: samples hands the other may hold (from what this seat has seen) and plays them out greedily.
Counts one node per simulated card. Only public state and this seat's own cards are read."""
import os
from truco import DECK, Rng, rank, tanto, flor_pts, TRUCO, has_flor

NODES = {"n": 0, "max": 0, "total": 0, "dec": 0}
BUG = os.environ.get("REF_BUG", "")


def greedy(c, best, m):
    """index of the lowest card that beats best, else the lowest"""
    w = [x for x in c if rank(x, m) > best]
    return min(w or c, key=lambda x: rank(x, m))


def playout(mine, opp, lead_me, table, res, mano_me, m):
    """both play greedily; table = the other's card already down (or None). 1 = I win the hand"""
    res = list(res)
    mine, opp = list(mine), list(opp)
    while True:
        if table is not None:
            a = greedy(mine, rank(table, m), m)
            mine.remove(a)
            b, table = table, None
        elif lead_me:
            a = max(mine, key=lambda x: rank(x, m)) if len(mine) < 3 else sorted(mine, key=lambda x: rank(x, m))[1]
            mine.remove(a)
            b = greedy(opp, rank(a, m), m)
            opp.remove(b)
        else:
            b = max(opp, key=lambda x: rank(x, m))
            opp.remove(b)
            a = greedy(mine, rank(b, m), m)
            mine.remove(a)
        NODES["n"] += 2
        ra, rb = rank(a, m), rank(b, m)
        r = 1 if ra > rb else 0 if rb > ra else None
        res.append(r)
        if r is not None:
            lead_me = r == 1
        w = winner(res, mano_me)
        if w is not None:
            return w


def winner(r, mano_me):
    if len(r) == 2 and r[0] is not None and r[1] in (r[0], None):
        return r[0]
    if len(r) == 2 and r[0] is None and r[1] is not None:
        return r[1]
    if len(r) == 3:
        return r[2] if r[2] is not None else r[0] if r[0] is not None else int(mano_me)
    return None


def zorro(h, s, rng=None):
    NODES["n"] = 0
    a = decide(h, s)
    NODES["dec"] += 1
    NODES["total"] += NODES["n"]
    NODES["max"] = max(NODES["max"], NODES["n"])
    return a


def decide(h, s):
    leg, m, o = h.legal(), h.m, 1 - s
    mine = h.cards[s]
    shown = [c for tr in h.tricks for q, c in tr if q == o]
    seen = set(h.dealt[s]) | set(shown) | ({m} if m else set())
    pool = [c for c in DECK if c not in seen]
    k = 3 - len(shown)
    key = 0
    for x in "|".join(h.dealt[s] + shown + [f"{q}{a}" for q, a in h.calls] + [str(h.score)]):
        key = (key * 131 + ord(x)) & ((1 << 61) - 1)
    r = Rng(key)
    if BUG == "peek":
        pool = [c for c in h.cards[o]] or pool
    sam = []
    said = [int(v) for q, v in h.said if q == o and v.isdigit()]
    for _ in range(120):
        p = pool[:]
        for i in range(k):
            j = i + r.next() % (len(p) - i)
            p[i], p[j] = p[j], p[i]
        hand = p[:k]
        if said and len(sam) + (120 - _) > 25 and tanto(shown + hand, m) != said[-1]:
            continue
        sam.append(hand)
        if len(sam) == 40:
            break
    t = tanto(h.dealt[s], m)
    if h.pend and h.pend["kind"] == "flor":
        return "flor" if flor_pts(h.dealt[s], m) >= 29 else "achico"
    if h.pend and h.pend["kind"] == "resto":
        return "quiero" if flor_pts(h.dealt[s], m) >= 34 else "no quiero"
    if "flor" in leg:
        return "flor"
    dice = r.next() % 100
    pe = 0.0
    if "envido" in leg or h.pend and h.pend["kind"] == "envido":
        for x in sam:
            v = tanto(shown + x, m)
            pe += (t > v or t == v and h.mano == s) / len(sam)
    if h.pend and h.pend["kind"] == "envido":
        if pe > 0.85 and "real envido" in leg:
            return "real envido"
        return "quiero" if pe > (0.72 if "falta envido" in h.pend["chain"] else 0.5) else "no quiero"
    if "envido" in leg and (pe > 0.6 or BUG != "honest" and dice < 12 and pe < 0.35):
        return "envido"
    # strength of the hand
    tr = h.tricks[-1]
    other = [c for q, c in tr if q == o]
    res = [None if x is None else int(x == s) for x in h.res]
    if not mine:
        cand, pw = [], 0.0
        me = [c for q, c in tr if q == s][-1]
        for x in sam:
            b = x[0] if x else other[-1]
            q = res + [1 if rank(me, m) > rank(b, m) else 0 if rank(b, m) > rank(me, m) else None]
            pw += (winner(q, h.mano == s) == 1) / len(sam)
            NODES["n"] += 1
    else:
        cand = []
        for c in mine:
            w = 0
            rest = [x for x in mine if x != c]
            for x in sam:
                opp = list(x)
                if other:
                    b = other[0]
                else:
                    if not opp:
                        continue
                    b = greedy(opp, rank(c, m), m)
                    opp.remove(b)
                NODES["n"] += 2
                rr = 1 if rank(c, m) > rank(b, m) else 0 if rank(b, m) > rank(c, m) else None
                q = res + [rr]
                w0 = winner(q, h.mano == s)
                if w0 is None:
                    lead = rr == 1 if rr is not None else not other
                    w0 = playout(rest, opp, lead, None, q, h.mano == s, m) if rest and (opp or not lead) and len(rest) == len(opp) else 0
                w += w0 == 1
            cand.append((w / len(sam), -rank(c, m), c))
        if any(q == s for q, _ in tr):      # I already played this trick: the call came after my card
            pass
        pw = max(cand)[0]
    if h.pend:      # truco pending
        up = TRUCO.get(h.pend["level"] + 1)
        if pw > 0.8 and up in leg:
            return up
        return "quiero" if pw > 0.42 else "no quiero"
    up = [x for x in ("truco", "retruco", "vale cuatro") if x in leg]
    if up and (pw > 0.62 or BUG != "honest" and up[0] == "truco" and pw < 0.4 and dice >= 70 and len(h.res) > 0):
        return up[0]
    return max(cand)[2]
