"""Reference checkout simulation for store 112 (own work, stdlib only). Implements the rules Priya wrote down in
notes/queue_rules.txt, notes/till_outage_policy.txt and notes/front_end_spacing.txt:

* a customer arriving at the checkout zone joins the open till she is eligible for with the FEWEST customers at it
  (being served + waiting); ties go to the lowest till number; no switching afterwards;
* express tills take baskets up to max_items; the self-checkout bank (layout B) takes card/contactless baskets up to
  its max_items and is joined while fewer than `join_below` people wait for it, otherwise the manned rule applies;
* service time = start_s + per_item_s * items + tender_s[tender] (per till when calibrated);
* events at the same second: service completions first (in till order), then till events (file order), then
  arrivals (file order);
* SIGN_OFF: no new customers, the queue is still served; SIGN_ON: open again;
  OFFLINE: everyone at that till re-joins by the rule at that instant, the customer at the belt first (her service
  restarts from zero), then the queue in order; ONLINE: open again, empty;
* wait = service start - arrival; p90 = nearest rank (sorted[ceil(0.9 n) - 1]);
* a lane holds 2 waiting customers; every further waiting customer stands 1.1 m out into the front aisle.
"""
import math


def hms(s):
    h, m, x = (int(v) for v in s.split(":"))
    return h * 3600 + m * 60 + x


def fmt(t):
    t = int(round(t))
    return f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


class Till:
    def __init__(self, cfg):
        self.no = cfg["number"]
        self.kind = cfg.get("type", "manned")          # manned | express | sco
        self.max_items = cfg.get("max_items")
        self.servers = cfg.get("units", 1)
        self.no_cash = cfg.get("no_cash", False)
        self.join_below = cfg.get("join_below")
        self.start_s = cfg["start_s"]
        self.per_item_s = cfg["per_item_s"]
        self.tender_s = dict(cfg["tender_s"])
        self.open = cfg.get("open_at", 0) <= 0
        self.serving = []                              # list of [end_time, cust]
        self.queue = []
        self.max_wait_q = 0
        self.spill_since = None
        self.spill_seconds = 0.0
        self.max_spill = 0
        self.served = 0
        self.log = []

    def present(self):
        return len(self.serving) + len(self.queue)

    def eligible(self, c):
        if self.max_items is not None and c["items"] > self.max_items:
            return False
        if self.no_cash and c["tender"] == "cash":
            return False
        return True

    def service(self, c):
        return self.start_s + self.per_item_s * c["items"] + self.tender_s[c["tender"]] + c.get("noise_s", 0)


def simulate(customers, tills_cfg, events=(), lane_capacity=2):
    """customers: list of {id, t, items, tender} in file order. tills_cfg: list of till dicts.
    events: list of (t, till_no, event) in file order. Returns (per-customer records, till stats)."""
    tills = {c["number"]: Till(c) for c in tills_cfg}
    order = sorted(tills)
    rec = {}
    ev = sorted(enumerate(events), key=lambda x: (x[1][0], x[0]))
    ev = [e for _, e in ev]
    arr = sorted(enumerate(customers), key=lambda x: (x[1]["t"], x[0]))
    arr = [c for _, c in arr]
    ia = ie = 0
    now = 0.0

    def note_spill(tl, t):
        spill = max(0, len(tl.queue) - lane_capacity) if tl.kind != "sco" else 0
        tl.max_spill = max(tl.max_spill, spill)
        tl.max_wait_q = max(tl.max_wait_q, len(tl.queue))
        tl.log.append((t, tl.present()))
        if spill > 0 and tl.spill_since is None:
            tl.spill_since = t
        elif spill == 0 and tl.spill_since is not None:
            tl.spill_seconds += t - tl.spill_since
            tl.spill_since = None

    def start(tl, c, t):
        tl.serving.append([t + tl.service(c), c])
        r = rec[c["id"]]
        r["start"] = t
        r["till"] = tl.no

    def choose(c, t, exclude=None):
        opts = [tills[n] for n in order if tills[n].open and n != exclude and tills[n].eligible(c)]
        sco = [x for x in opts if x.kind == "sco"]
        manned = [x for x in opts if x.kind != "sco"]
        if sco and len(sco[0].queue) < sco[0].join_below:
            return sco[0]
        if not manned:
            return sco[0] if sco else None
        return min(manned, key=lambda x: (x.present(), x.no))

    def join(c, t, exclude=None):
        tl = choose(c, t, exclude)
        if tl is None:
            raise RuntimeError(f"no till for {c['id']} at {fmt(t)}")
        rec[c["id"]]["joined"] = tl.no
        if len(tl.serving) < tl.servers and not tl.queue:
            start(tl, c, t)
        else:
            tl.queue.append(c)
        note_spill(tl, t)

    while True:
        nd = min((s[0] for n in order for s in tills[n].serving), default=math.inf)
        na = arr[ia]["t"] if ia < len(arr) else math.inf
        ne = ev[ie][0] if ie < len(ev) else math.inf
        t = min(nd, na, ne)
        if t == math.inf:
            break
        now = t
        if nd == t:
            for n in order:
                tl = tills[n]
                done = [s for s in tl.serving if s[0] == t]
                for s in done:
                    tl.serving.remove(s)
                    rec[s[1]["id"]]["end"] = t
                    tl.served += 1
                while tl.queue and len(tl.serving) < tl.servers:
                    start(tl, tl.queue.pop(0), t)
                note_spill(tl, t)
            continue
        if ne == t:
            while ie < len(ev) and ev[ie][0] == t:
                _, n, kind = ev[ie]
                ie += 1
                tl = tills[n]
                if kind in ("SIGN_ON", "ONLINE"):
                    tl.open = True
                elif kind == "SIGN_OFF":
                    tl.open = False
                elif kind == "OFFLINE":
                    tl.open = False
                    movers = [s[1] for s in tl.serving] + list(tl.queue)
                    tl.serving, tl.queue = [], []
                    note_spill(tl, t)
                    for c in movers:
                        rec[c["id"]].pop("start", None)
                        rec[c["id"]]["moved_from"] = n
                        join(c, t, exclude=n)
            continue
        while ia < len(arr) and arr[ia]["t"] == t:
            c = arr[ia]
            ia += 1
            rec[c["id"]] = {"id": c["id"], "arrive": c["t"], "items": c["items"], "tender": c["tender"]}
            join(c, t)
    for n in order:
        tl = tills[n]
        if tl.spill_since is not None:
            tl.spill_seconds += now - tl.spill_since
    for r in rec.values():
        r["wait"] = r["start"] - r["arrive"]
    return rec, tills


def summary(rec, tills):
    waits = sorted(r["wait"] for r in rec.values())
    n = len(waits)
    p90 = waits[math.ceil(0.9 * n) - 1]
    out = {"customers": n, "mean_wait_s": round(sum(waits) / n, 2), "p90_wait_s": round(p90, 2),
           "max_wait_s": round(waits[-1], 2), "tills": {}}
    for no, tl in tills.items():
        ws = [r["wait"] for r in rec.values() if r["till"] == no]
        out["tills"][str(no)] = {"served": len(ws), "mean_wait_s": round(sum(ws) / len(ws), 2) if ws else 0.0,
                                 "max_waiting": tl.max_wait_q, "max_spill": tl.max_spill,
                                 "spill_seconds": round(tl.spill_seconds, 2)}
    return out


def count_at(tills, till_no, t):
    """Customers at a till (being served + waiting) at time t, after everything that happened at that second."""
    k = 0
    for when, present in tills[till_no].log:
        if when > t:
            break
        k = present
    return k
