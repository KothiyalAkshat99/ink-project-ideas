"""Reference implementation of asof's feature rules (Beatriz's notes). Used only by build_all.py for truth.
Hand-written 2026-12-14 (next50 carding pass, w3). Times are integer seconds since 1970 UTC."""
from bisect import bisect_left
from datetime import datetime, timezone

DST_START = 1541300400   # 2018-11-04T03:00:00Z (00:00 BRT -> 01:00 BRST)
DST_END = 1550368800     # 2019-02-17T02:00:00Z (00:00 BRST -> 23:00 BRT on the 16th)
DAY = 86400


def sp_offset(t):
    return -7200 if DST_START <= t < DST_END else -10800


def local_date(t):
    return datetime.fromtimestamp(t + sp_offset(t), timezone.utc).strftime("%Y-%m-%d")


def local_to_utc(y, mo, d, h, mi, s, dup):
    """Wall time in Sao Paulo -> UTC. dup=1 picks the second occurrence in the repeated hour."""
    naive = int(datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc).timestamp())
    first = naive + 7200   # as BRST (-02)
    second = naive + 10800  # as BRT (-03)
    c = [u for u in (first, second) if sp_offset(u) == -(u - naive)]
    if len(c) == 2:
        return second if dup else first
    return c[0] if c else second


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def visible(evs, t, mode, cutoff=None):
    """evs: one customer's event versions. mode 'extract': final version, known_at ignored.
    mode 'bitemporal': latest version with known_at <= (cutoff or t)."""
    k = t if cutoff is None else cutoff
    best = {}
    for e in evs:
        if mode == "bitemporal" and e["ka"] > k:
            continue
        b = best.get(e["txn"])
        if b is None or e["ver"] > b["ver"]:
            best[e["txn"]] = e
    return list(best.values())


def features(evs, labels_by_txn, t, mode, pix_key=None, cutoff=None, lineage=False):
    vis = [e for e in visible(evs, t, mode, cutoff) if e["et"] < t and e["st"] == "approved"]
    d24 = [e for e in vis if e["et"] >= t - DAY]
    d7 = [e for e in vis if e["et"] >= t - 7 * DAY]
    d30 = [e for e in vis if e["et"] >= t - 30 * DAY and e["ch"] == "card"]
    lt = local_date(t)
    today = [e for e in vis if local_date(e["et"]) == lt]
    kmax = t if cutoff is None else cutoff
    allv = visible(evs, t, mode, cutoff)
    lab = 0
    labsrc = []
    for e in allv:
        for (lt_, rt) in labels_by_txn.get(e["txn"], []):
            if rt <= kmax and (cutoff is None or e["et"] < t):
                lab += 1
                labsrc.append(f"{e['txn']}@{lt_}")
    pix7 = [e for e in d7 if e["ch"] == "pix"]
    out = {"n_txn_24h": len(d24), "sum_amount_7d": sum(e["amt"] for e in d7),
           "n_merchants_30d": len({e["merch"] for e in d30}), "n_today_local": len(today),
           "prior_labels": lab, "n_pix_keys_7d": len({e["key"] for e in pix7})}
    if pix_key is not None:
        out["new_payee"] = 0 if any(e["ch"] == "pix" and e["key"] == pix_key and e["et"] >= t - 90 * DAY
                                    for e in vis) else 1
    if lineage:
        tag = lambda es: sorted(f"{e['txn']}@{e['ver']}" for e in es)
        out["_lineage"] = {"n_txn_24h": tag(d24), "sum_amount_7d": tag(d7), "n_today_local": tag(today),
                           "n_merchants_30d": tag(d30), "n_pix_keys_7d": tag(pix7), "prior_labels": sorted(labsrc)}
    return out


def training(all_evs, labels_by_txn, snapshot, maturity_days, start, mode, policy="v1", withdrawn=None):
    """Rows for approved transactions (status as known at the snapshot) with start <= event_time <= snapshot -
    maturity. Label 1 if a report counts with reported_at <= min(snapshot, event_time + maturity)."""
    by_c = {}
    for e in all_evs:
        by_c.setdefault(e["cust"], []).append(e)
    rows = []
    lim = snapshot - maturity_days * DAY
    for c, evs in by_c.items():
        for e in visible(evs, snapshot, mode):
            if e["st"] != "approved" or not (start <= e["et"] <= lim):
                continue
            cut = min(snapshot, e["et"] + maturity_days * DAY)
            lab = 0
            for (lt_, rt) in labels_by_txn.get(e["txn"], []):
                if rt <= cut:
                    if policy == "v2" and lt_ == "med" and withdrawn and withdrawn.get(e["txn"], 10 ** 12) <= cut:
                        continue
                    lab = 1
            f = features(evs, labels_by_txn, e["et"], mode)
            rows.append((e["txn"], c, e["et"], f, lab))
    rows.sort(key=lambda r: (r[2], r[0]))
    return rows
