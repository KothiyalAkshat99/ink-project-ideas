"""Cell inventories and scenario events for every staged PM set (shared by make_samples and make_truth)."""
import datetime as dt

import world as w

D = dt.date


def _jmk_cluster(n):
    return "Blansko" if n <= 10 else ("Vyškov" if n <= 20 else "Hodonín")


def _zln_cluster(n):
    return "Zlín-město" if n <= 10 else "Kroměříž"


BRNO = w.make_cells("valtek", "BRN", 101, 12, lambda n: "Brno-jih", "kvarta")
JMK = w.make_cells("valtek", "JMK", 1, 30, _jmk_cluster, "kvarta")
ZLN = w.make_cells("sorana", "ZLN", 1, 20, _zln_cluster, "kvarta", nr=True)


def by_site(cells):
    out = {}
    for c in cells:
        out.setdefault(c.site, []).append(c)
    return sorted(out.items())


def lt(t):
    return w.local(t)


def in_local(t, day, h0, h1):
    l = lt(t)
    hh = l.hour + l.minute / 60.0
    return l.date() == day and h0 <= hh < h1


# ---------------------------------------------------------------- s1: BRNO-JIH, 24-25 Oct 2026 (DST end)
S1_DAYS = [D(2026, 10, 24), D(2026, 10, 25)]


def ev_s1(obj, t):
    if isinstance(obj, w.Cell) and obj.cell == "BRN0111-3":  # lift-lobby indoor cell, near-silent at night
        return {"mods": {"load": 0.03}}
    return None


# ---------------------------------------------------------------- s3: JMK-VENKOV week 45
S3_DAYS = [D(2026, 11, 2) + dt.timedelta(days=i) for i in range(7)]


def ev_s3(obj, t):
    if isinstance(obj, w.Cell) and obj.cell == "JMK0008-2":
        if in_local(t, D(2026, 11, 4), 10.25, 13.0):
            return {"mods": {"unavail_auto": 1.0}}
        if in_local(t, D(2026, 11, 4), 10.0, 10.25):
            return {"mods": {"unavail_auto": 0.4}}
    if isinstance(obj, w.Cell) and obj.cell == "JMK0019-1" and in_local(t, D(2026, 11, 6), 15.0, 15.25):
        return {"mods": {"unavail_auto": 0.15}}
    return None


# ---------------------------------------------------------------- s4: Sorana ZLN + Valtek JMK, 16-18 Nov
S4_DAYS = [D(2026, 11, 16), D(2026, 11, 17), D(2026, 11, 18)]


def ev_s4(obj, t):
    if isinstance(obj, w.Cell) and obj.cell == "ZLN0006-N1" and in_local(t, D(2026, 11, 17), 8.0, 9.0):
        return {"mods": {"sgnb_fail_x": 6.0}}
    return None


# ---------------------------------------------------------------- s5: outage week 48 (JMK)
S5_DAYS = [D(2026, 11, 23) + dt.timedelta(days=i) for i in range(7)]
S5_POWER_SITES = ["JMK0011", "JMK0012", "JMK0013", "JMK0014"]


def s5_file_state(t):
    """'ok' | 'missing' | 'redelivered' (missing in the day folder, present in redelivered/) | 'dup' (both) |
    'truncated'."""
    if in_local(t, D(2026, 11, 25), 14.0, 17.0):
        return "redelivered"
    if in_local(t, D(2026, 11, 25), 17.0, 20.0):
        return "missing"
    if in_local(t, D(2026, 11, 25), 13.0, 14.0):
        return "dup"
    if in_local(t, D(2026, 11, 28), 9.75, 10.0):
        return "truncated"
    return "ok"


def ev_s5(obj, t):
    if isinstance(obj, str):
        if obj in S5_POWER_SITES and in_local(t, D(2026, 11, 26), 2.0, 11.0):
            return {"absent": True}
        if obj == "JMK0021" and lt(t).date() == D(2026, 11, 27):
            return {"absent": True}
        if obj == "JMK0003" and lt(t) >= dt.datetime(2026, 11, 24, 10, 0, tzinfo=lt(t).tzinfo):
            return {"sw": "L26.3.0"}
        return None
    c = obj
    if c.site in S5_POWER_SITES and in_local(t, D(2026, 11, 26), 11.0, 11.5):
        return {"suspect": True, "mods": {"load": 6.0, "thp_x": 40.0}}
    if c.cell == "JMK0007-2" and lt(t).date() in (D(2026, 11, 28), D(2026, 11, 29)):
        return {"mods": {"locked": True}}
    if c.site == "JMK0003" and in_local(t, D(2026, 11, 24), 10.0, 24.0):
        return {"nil": {"DRB"}}
    return None


# ---------------------------------------------------------------- s6: week 49, both vendors
S6_DAYS = [D(2026, 11, 30) + dt.timedelta(days=i) for i in range(7)]


def _days(*ds):
    return {D(2026, 12, x) if x < 15 else D(2026, 11, x) for x in ds}


S6_EVENTS = {
    "JMK0017-3": ("rrc", _days(1, 2, 3, 4, 5), 0.034),
    "JMK0025-1": ("rrc", _days(3), 0.04),
    "JMK0002-3": ("rrc_low", _days(30, 1, 2, 3, 4, 5, 6), 0.05),
    "JMK0012-1": ("rrc", _days(2, 3, 4), 0.045),
    "ZLN0004-L1": ("drop", _days(2, 3, 4), 0.032),
    "ZLN0015-L2": ("drop", _days(1, 5), 0.03),
    "ZLN0009-N2": ("sgnb", _days(1, 2, 4, 5), 0.085),
    "JMK0028-2": ("rrc", _days(4, 5, 6), 0.026),
}


def ev_s6(obj, t):
    if not isinstance(obj, w.Cell) or obj.cell not in S6_EVENTS:
        return None
    kind, days, val = S6_EVENTS[obj.cell]
    if lt(t).date() not in days:
        return {"mods": {"load": 0.012}} if kind == "rrc_low" else None
    if kind == "rrc":
        return {"mods": {"rrc_fail_x": val / obj.rrc_fail}}
    if kind == "rrc_low":
        return {"mods": {"load": 0.012, "rrc_fail_x": val / obj.rrc_fail}}
    if kind == "drop":
        return {"mods": {"drop_x": val / obj.drop}}
    if kind == "sgnb":
        return {"mods": {"sgnb_fail_x": val / obj.rrc_fail}}
    return None


def rops(days):
    out = []
    for d in days:
        out.extend(w.day_rops(d))
    return out
