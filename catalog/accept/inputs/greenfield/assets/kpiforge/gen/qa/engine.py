"""QA reference KPI engine: counter store, time-then-space aggregation by counter type, formula evaluation.

Rules (the persona's, stated in the session intents / LANGUAGE.md):
  * time first, then space: per cell, CC counters are summed over the period's quarters, GAUGE counters averaged over
    the quarters that have a value, MAX counters take the maximum; across cells CC sum, GAUGE mean, MAX max;
  * then the formula is evaluated on the aggregated counters (ratio of sums, never mean of ratios);
  * a missing quarter, a NIL value or a suspect quarter (unless included) contributes nothing; period_s = 900 s per
    quarter that arrived (not suspect) per cell;
  * days and hours are Europe/Prague local time.
"""
import collections
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import world as w  # noqa: E402
from qa import kfref, pmread  # noqa: E402


class Store:
    def __init__(self):
        self.d = collections.defaultdict(dict)  # cell -> begin -> rec
        self.meta = {}
        self.bad_files = []
        self.dupes = 0

    def add(self, rec):
        c = rec["cell"]
        self.meta.setdefault(c, {"site": rec["site"], "vendor": rec["vendor"], "tech": rec["tech"]})
        slot = self.d[c].setdefault(rec["begin"], {"vals": {}, "suspect": False, "nil": set(), "infos": set()})
        if rec["info"] in slot["infos"]:
            self.dupes += 1
            return
        slot["infos"].add(rec["info"])
        slot["suspect"] = slot["suspect"] or rec["suspect"]
        for k, v in rec["values"].items():
            slot["vals"][k] = v
            if v is None:
                slot["nil"].add(rec["info"])

    def load_files(self, files, sor_dict=None, mapping=None):
        for f in files:
            try:
                recs = list(pmread.read_path(f, sor_dict, mapping))
            except Exception as e:  # truncated / broken file
                self.bad_files.append((os.path.basename(f), type(e).__name__))
                continue
            for r in recs:
                self.add(r)


def load_types(valtek_dict=None, sorana_dict=None, mapping=None):
    t = {}
    if valtek_dict:
        with open(valtek_dict, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter=";"):
                t[row["counter"]] = row["type"]
    if sorana_dict:
        sd = pmread.load_sorana_dictionary(sorana_dict)
        for cid, row in sd.items():
            t[row["counter_name"]] = row["type"]
            if mapping and row["counter_name"] in mapping:
                t[mapping[row["counter_name"]][0]] = row["type"]
    return t


def day_of(begin):
    return w.local(begin).date()


def time_agg(store, cell, begins, types, include_suspect=False):
    rows = store.d.get(cell, {})
    sums, cnts, maxs = {}, collections.Counter(), {}
    n = 0
    for b in begins:
        rec = rows.get(b)
        if rec is None or (rec["suspect"] and not include_suspect):
            continue
        n += 1
        for k, v in rec["vals"].items():
            if v is None:
                continue
            ty = types.get(k, "CC")
            if ty == "MAX":
                maxs[k] = v if k not in maxs else max(maxs[k], v)
            else:
                sums[k] = sums.get(k, 0.0) + v
                cnts[k] += 1
    out = {}
    for k, s in sums.items():
        out[k] = s / cnts[k] if types.get(k, "CC") == "GAUGE" else s
    out.update(maxs)
    out["period_s"] = 900.0 * n if n else None
    out["_rops"] = n
    return out


def space_agg(aggs, types):
    out = {}
    keys = set()
    for a in aggs:
        keys.update(a)
    for k in keys:
        if k == "_rops":
            continue
        vals = [a[k] for a in aggs if a.get(k) is not None]
        if not vals:
            out[k] = None
            continue
        ty = "CC" if k == "period_s" else types.get(k, "CC")
        if ty == "GAUGE":
            out[k] = sum(vals) / len(vals)
        elif ty == "MAX":
            out[k] = max(vals)
        else:
            out[k] = sum(vals)
    return out


def begins_for_days(days):
    out = []
    for d in days:
        out.extend(w.day_rops(d))
    return out


def kpi(store, defs, name, cells, begins, types, include_suspect=False):
    aggs = [time_agg(store, c, begins, types, include_suspect) for c in cells]
    aggs = [a for a in aggs if a["_rops"]]
    if not aggs:
        return None
    agg = space_agg(aggs, types) if len(aggs) > 1 else aggs[0]
    return kfref.evaluate(defs[name], agg, defs)


def defs_from(*paths, on=None):
    """name -> AST, taking for each KPI the version valid on date `on` (latest valid_from <= on)."""
    allk = {}
    for p in paths:
        for n, vers in kfref.load(p).items():
            allk.setdefault(n, []).extend(vers)
    out = {}
    for n, vers in allk.items():
        cands = [v for v in vers if on is None or v["valid_from"] is None or v["valid_from"] <= str(on)]
        if not cands:
            continue
        cands.sort(key=lambda v: v["valid_from"] or "")
        out[n] = cands[-1]["expr"]
    return out


def r(x, nd=4):
    return None if x is None else round(x, nd)
