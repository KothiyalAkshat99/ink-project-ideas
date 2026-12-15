"""QA reference for the licence screen (s6), the C/I estimate (s6, removed s10) and the daily refresh (s9)."""
import math
import linkref as L

SAME_SITE_M = 100.0


def angdiff(a, b):
    d = abs(a - b) % 360
    return 360 - d if d > 180 else d


def relation(f, bw, chans):
    best = None
    for fc, cbw in chans:
        if cbw is None:
            continue
        lo1, hi1, lo2, hi2 = f - bw / 2, f + bw / 2, fc - cbw / 2, fc + cbw / 2
        gap = max(lo1, lo2) - min(hi1, hi2)
        if gap < 0:
            return "co"
        if gap < max(bw, cbw):
            best = "adj"
    return best


def fspl(d_m, f_mhz):
    return 92.45 + 20 * math.log10(f_mhz / 1000) + 20 * math.log10(max(d_m, 1.0) / 1000)


def screen_link(lk, A, B, fab, fba, bw_pl, beam_pl, eirp_pl, gain_pl, radius_m, paths, default_bw=3.0,
                dist=L.hav_dist, brg=L.sph_bearing):
    hits = []
    D = dist(*A, *B)
    for dirn, tx, rx, f in (("A>B", A, B, fab), ("B>A", B, A, fba)):
        for p in paths:
            rel = relation(f, bw_pl, p["chans"])
            if not rel:
                continue
            for role, near, ex_from, ex_to, ours_from, ours_to, ex_bw in (
                    ("victim", tx, p["rx"], p["tx"], tx, rx, p["rx_bw"]),
                    ("source", rx, p["tx"], p["rx"], rx, tx, p["tx_bw"])):
                d = dist(*near, *ex_from)
                if d > radius_m:
                    continue
                bw = ex_bw if ex_bw else default_bw
                if d < SAME_SITE_M:
                    off_ex = off_pl = 0.0; same = True
                else:
                    off_ex = angdiff(brg(*ex_from, *ex_to), brg(*ex_from, *near))
                    off_pl = angdiff(brg(*ours_from, *ours_to), brg(*ours_from, *ex_from))
                    same = False
                if not (same or off_ex <= bw or off_pl <= beam_pl):
                    continue
                ci = None
                if rel == "co" and not same and p["eirp"] is not None and p["rx_gain"] is not None:
                    dex = 0 if off_ex <= bw else 25
                    dpl = 0 if off_pl <= beam_pl else 25
                    fex = p["chans"][0][0]
                    if role == "victim":
                        c = p["eirp"] - fspl(dist(*p["tx"], *p["rx"]), fex) + p["rx_gain"]
                        i = eirp_pl - dpl - fspl(d, f) + p["rx_gain"] - dex
                    else:
                        c = eirp_pl - fspl(D, f) + gain_pl
                        i = p["eirp"] - dex - fspl(d, fex) + gain_pl - dpl
                    ci = round(c - i, 1)
                hits.append({"link": lk, "dir": dirn, "role": role, "cs": p["cs"], "path": p["path"], "rel": rel,
                             "km": round(d / 1000, 2), "off_ex": round(off_ex, 2), "off_pl": round(off_pl, 2),
                             "same_site": same, "ci_db": ci})
    return hits


def tech_key(lic):
    """what the screen depends on: per path geometry, channels, beamwidths, EIRP, RX gain"""
    ps = L.uls_paths({lic["usi"]: lic}, only_active=False)
    return sorted((p["path"], tuple(round(x, 6) for x in p["tx"] + p["rx"]), tuple(p["chans"]), p["rx_bw"], p["tx_bw"],
                   p["eirp"], p["rx_gain"]) for p in ps)


import re
_DATE = re.compile(r"^\d{2}/\d{2}/\d{4}$")


def raw_key(lic):
    """LO/AN/FR/PA/EM records with date fields and the action-performed fields blanked, order-free"""
    out = []
    for t, rows in sorted(lic["raw"].items()):
        for r in rows:
            r = ["" if _DATE.match(x) else x for x in r]
            r[2] = r[3] = ""  # file number, EBF number
            out.append("|".join(r))
    return sorted(out)


def apply_dailies(base, daily_dirs):
    """returns (new uls dict, change list [(date, cs, kind)])"""
    cur = dict(base)
    changes = []
    for d in daily_dirs:
        D = L.load_uls(d)
        for u, lic in D.items():
            old = cur.get(u)
            if lic["status"] != "A":
                kind = "cancelled" if old else "cancelled-unknown"
                cur.pop(u, None)
            elif not old:
                kind = "new"; cur[u] = lic
            else:
                kind = "technical" if raw_key(old) != raw_key(lic) else "administrative"
                cur[u] = lic
            changes.append((d.name, lic["cs"], kind))
    return cur, changes
