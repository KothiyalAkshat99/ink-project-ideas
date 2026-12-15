#!/usr/bin/env python3
"""holdreplay asset generator (stdlib only, seeded, deterministic).

Writes Chiara's replay-data/ folder (kcat -J dumps of the order-events topic, policy files, notes) into
<out>/replay-data/, the hidden check-time inputs into <check_inputs>/, and the truth the checks compare against into
<truth>/. Truth comes from the reference replayer in this file (class Replayer), which implements the rules stated in
the idea file (ideas/ranked-stock-reservation-simulator.md, "Replay rules").

    python3 -I gen/holdgen.py --seed 2611 --out samples --truth truth --check-inputs check_inputs
"""
import argparse
import binascii
import csv
import datetime as dt
import heapq
import io
import json
import os
import random

UTC = dt.timezone.utc
ROME_W = dt.timezone(dt.timedelta(hours=1))      # Europe/Rome in winter (all fixture dates are CET)
TOPIC = "order-events"
NPART = 3
OFFSET_BASE = {0: 1284330, 1: 1279912, 2: 1291047}

SKUS = {
    "BRK-220": ("Hydraulic disc brake set, 2-piston, pair", 8990),
    "CHN-12S-126": ("12-speed chain, 126 links, quick link", 3450),
    "TYR-700x28-FLD": ("Road tyre 700x28c folding, tubeless ready", 4290),
    "CST-11-34": ("11-speed cassette 11-34T", 5990),
    "TUB-29-PRS": ("Inner tube 29x2.1-2.4 Presta 48 mm", 690),
    "LGT-USB-800": ("USB-C front light 800 lm", 3990),
    "PED-SPD-CLP": ("Clipless pedal pair, 2-bolt cleats", 6490),
    "BAR-TAPE-BLK": ("Bar tape 2.5 mm black", 1890),
}

DEFAULT_POLICY = {"version": "builtin", "holdMinutes": 15, "latePayment": "refund",
                  "partialCancel": "release_remainder"}


# ----------------------------------------------------------------------------------------------- time helpers
def iso_z(ms):
    t = dt.datetime.fromtimestamp(ms / 1000, UTC)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (ms % 1000)


def iso_rome(ms):
    t = dt.datetime.fromtimestamp(ms / 1000, ROME_W)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + "%03d+01:00" % (ms % 1000)


def ms_of(s):
    """ISO-8601 with Z or +hh:mm offset -> epoch ms (UTC)."""
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return int(round(t.timestamp() * 1000))


def utc_ms(y, mo, d, h=0, mi=0, s=0, ms=0):
    return int(dt.datetime(y, mo, d, h, mi, s, ms * 1000, tzinfo=UTC).timestamp() * 1000)


# ----------------------------------------------------------------------------------------------- dump writer
class Topic:
    """Collects produced messages, assigns partitions/offsets, writes a kcat -C -J -e style dump."""

    def __init__(self, rng):
        self.rng = rng
        self.msgs = []          # (produce_ts, seq, key, payload, headers, forced_partition)
        self.seq = 0

    def produce(self, key, payload, headers=None, partition=None, lag=None, at=None):
        occ = ms_of(payload["occurredAt"]) if payload is not None else at
        lag = self.rng.randint(4, 380) if lag is None else lag
        self.seq += 1
        self.msgs.append([occ + lag, self.seq, key, payload, headers or [], partition])

    def build(self):
        """Assign partitions and offsets in produce order. Returns list of envelope dicts in offset order per partition."""
        parts = {p: [] for p in range(NPART)}
        for ts, seq, key, payload, headers, part in sorted(self.msgs, key=lambda m: (m[0], m[1])):
            if part is None:
                part = binascii.crc32(key.encode()) % NPART if key is not None else 0
            off = OFFSET_BASE[part] + len(parts[part])
            hdr = ["event-type", payload["type"] if payload else "tombstone", "producer",
                   PRODUCER.get(payload["type"] if payload else "", "order-svc")] + headers
            env = {"topic": TOPIC, "partition": part, "offset": off, "tstype": "create", "ts": ts, "broker": 1 + part,
                   "headers": hdr, "key": key,
                   "payload": None if payload is None else json.dumps(payload, separators=(",", ":"), ensure_ascii=False)}
            parts[part].append(env)
        return parts

    def dump(self, interleave=True, only=None, trailer=None):
        parts = self.build()
        if only is not None:
            parts = {p: v for p, v in parts.items() if p in only}
        lines = []
        if interleave:      # kcat prints fetch batches as they arrive: chunks per partition, not time order
            idx = {p: 0 for p in parts}
            while any(idx[p] < len(parts[p]) for p in parts):
                for p in sorted(parts):
                    n = self.rng.randint(15, 160)
                    for env in parts[p][idx[p]:idx[p] + n]:
                        lines.append(json.dumps(env, separators=(",", ":"), ensure_ascii=False))
                    idx[p] += n
        else:
            for p in sorted(parts):
                lines += [json.dumps(e, separators=(",", ":"), ensure_ascii=False) for e in parts[p]]
        if trailer:
            lines += trailer(parts)
        return "\n".join(lines) + "\n"


PRODUCER = {"StockReceived": "inventory-svc", "StockAdjusted": "inventory-svc", "PriceChanged": "catalog-svc",
            "HoldSweepTick": "hold-sweeper", "PaymentCaptured": "payments-svc"}


def reached_end(parts):
    out = []
    for p in sorted(parts):
        if parts[p]:
            out.append("%% Reached end of topic %s [%d] at offset %d: exiting" % (TOPIC, p, parts[p][-1]["offset"] + 1))
    return out


# ----------------------------------------------------------------------------------------------- event factory
class Ev:
    def __init__(self, rng):
        self.rng = rng

    def uuid(self):
        r = self.rng.getrandbits(128)
        h = "%032x" % r
        return "%s-%s-4%s-%s%s-%s" % (h[0:8], h[8:12], h[13:16], "89ab"[r % 4], h[17:20], h[20:32])

    def hexs(self, n):
        return "".join(self.rng.choice("0123456789abcdef") for _ in range(n))

    def alnum(self, n):
        return "".join(self.rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))

    def received(self, ms, sku, qty, asn, rome=True):
        return {"type": "StockReceived", "schemaVersion": 3, "eventId": self.uuid(),
                "occurredAt": iso_rome(ms) if rome else iso_z(ms), "sku": sku, "qty": qty, "warehouse": "VR1",
                "asn": asn}

    def adjusted(self, ms, sku, delta, reason):
        return {"type": "StockAdjusted", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_rome(ms),
                "sku": sku, "delta": delta, "reason": reason, "warehouse": "VR1"}

    def price(self, ms, sku, cents):
        return {"type": "PriceChanged", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "sku": sku, "priceCents": cents, "currency": "EUR"}

    def hold(self, ms, order, lines):
        return {"type": "HoldRequested", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "orderId": order, "cartId": "c_" + self.hexs(12), "customerRef": "cu_" + self.hexs(10),
                "lines": [{"sku": s, "qty": q, "unitPriceCents": SKUS[s][1] if s in SKUS else 0} for s, q in lines]}

    def paid(self, ms, order, cents):
        return {"type": "PaymentCaptured", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "orderId": order, "amountCents": cents, "currency": "EUR", "pspRef": "pi_" + self.alnum(24)}

    def shipped(self, ms, order, lines):
        return {"type": "Shipped", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "orderId": order, "shipmentId": "SHP-" + self.hexs(8).upper(), "carrier": "NORDEX",
                "lines": [{"sku": s, "qty": q} for s, q in lines]}

    def cancelled(self, ms, order, reason):
        return {"type": "OrderCancelled", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "orderId": order, "reason": reason}

    def tick(self, ms):
        return {"type": "HoldSweepTick", "schemaVersion": 3, "eventId": self.uuid(), "occurredAt": iso_z(ms),
                "sweeper": "hold-sweeper-0"}


def amount(lines):
    return sum(SKUS[s][1] * q for s, q in lines)


# ----------------------------------------------------------------------------------------------- reference replayer
class Replayer:
    """Reference semantics (the idea file's "Replay rules", R1..R14)."""

    def __init__(self, policies=None, dedupe=True, validate=True):
        pol = policies or [dict(DEFAULT_POLICY, effectiveFrom="1970-01-01T00:00:00Z")]
        self.policies = sorted(pol, key=lambda p: ms_of(p.get("effectiveFrom", "1970-01-01T00:00:00Z")))
        self.dedupe, self.validate = dedupe, validate
        self.stock = {}
        self.orders = {}
        self.heap = []
        self.hseq = 0
        self.seen = set()
        self.log = {"rejections": [], "invalid": [], "duplicates": 0, "late": [], "refund_flagged": [],
                    "rereserved": [], "expired": [], "noops": [], "ship_rejected": [], "adjust_rejected": [],
                    "ignored_types": 0, "tombstones": 0, "non_json": 0, "events": 0}
        self.clock = None
        self.timeline_hook = None

    # -- helpers
    def policy_at(self, ms):
        cur = self.policies[0]
        for p in self.policies:
            if ms_of(p.get("effectiveFrom", "1970-01-01T00:00:00Z")) <= ms:
                cur = p
        return cur

    def sku(self, s):
        return self.stock.setdefault(s, {"received": 0, "adjusted": 0, "available": 0, "held": 0, "committed": 0,
                                         "shipped": 0})

    def conservation_ok(self):
        return all(v["received"] + v["adjusted"] == v["available"] + v["held"] + v["committed"] + v["shipped"]
                   and min(v["available"], v["held"], v["committed"], v["shipped"]) >= 0 for v in self.stock.values())

    def expire_until(self, t):
        while self.heap and self.heap[0][0] <= t:
            deadline, _, oid = heapq.heappop(self.heap)
            o = self.orders[oid]
            if o["state"] != "held" or o["deadline"] != deadline:
                continue
            for s, q in o["remaining"].items():
                st = self.sku(s)
                st["held"] -= q
                st["available"] += q
            o["state"] = "expired"
            o["expiredAt"] = deadline
            self.log["expired"].append(oid)
            if self.timeline_hook:
                self.timeline_hook(deadline)

    # -- parsing
    @staticmethod
    def parse(texts):
        recs = []
        for name, text in texts:
            for ln, line in enumerate(text.splitlines(), 1):
                if not line.strip():
                    continue
                recs.append((name, ln, line))
        return recs

    def load(self, texts):
        evs = []
        for name, ln, line in self.parse(texts):
            if not line.lstrip().startswith("{"):
                self.log["non_json"] += 1
                continue
            env = json.loads(line)
            if env.get("payload") is None:
                self.log["tombstones"] += 1
                continue
            p = json.loads(env["payload"])
            evs.append((ms_of(p["occurredAt"]), env["partition"], env["offset"], p))
        evs.sort(key=lambda e: (e[0], e[1], e[2]))
        return evs

    def valid(self, p):
        t = p.get("type")
        isint = lambda v: isinstance(v, int) and not isinstance(v, bool)
        if not isinstance(p.get("eventId"), str):
            return "eventId"
        if t == "StockReceived":
            return None if isinstance(p.get("sku"), str) and isint(p.get("qty")) and p["qty"] > 0 else "qty"
        if t == "StockAdjusted":
            return None if isinstance(p.get("sku"), str) and isint(p.get("delta")) and p["delta"] != 0 else "delta"
        if t in ("HoldRequested", "Shipped"):
            if not isinstance(p.get("orderId"), str) or not p["orderId"]:
                return "orderId"
            ls = p.get("lines")
            if not isinstance(ls, list) or not ls:
                return "lines"
            for l in ls:
                if not isinstance(l.get("sku"), str) or not isint(l.get("qty")) or l["qty"] <= 0:
                    return "lines.qty"
            return None
        if t in ("PaymentCaptured", "OrderCancelled"):
            return None if isinstance(p.get("orderId"), str) and p["orderId"] else "orderId"
        return None

    # -- replay
    def run(self, texts, until=None):
        for t, part, off, p in self.load(texts):
            self.step(t, part, off, p)
        if until is not None:
            self.expire_until(until)
            self.clock = until
        return self

    def step(self, t, part, off, p):
        typ = p.get("type")
        self.expire_until(t)
        self.clock = t
        if typ not in ("StockReceived", "StockAdjusted", "HoldRequested", "PaymentCaptured", "Shipped",
                       "OrderCancelled", "HoldSweepTick"):
            self.log["ignored_types"] += 1
            return
        if self.dedupe and p.get("eventId") in self.seen:
            self.log["duplicates"] += 1
            return
        if self.validate:
            bad = self.valid(p)
            if bad:
                self.log["invalid"].append({"partition": part, "offset": off, "field": bad})
                return
        self.seen.add(p.get("eventId"))
        self.log["events"] += 1
        getattr(self, "on_" + typ)(t, p, part, off)
        if self.timeline_hook:
            self.timeline_hook(t)

    def on_HoldSweepTick(self, t, p, part, off):
        pass

    def on_StockReceived(self, t, p, part, off):
        st = self.sku(p["sku"])
        st["received"] += p["qty"]
        st["available"] += p["qty"]

    def on_StockAdjusted(self, t, p, part, off):
        st = self.sku(p["sku"])
        if p["delta"] < 0 and -p["delta"] > st["available"]:
            self.log["adjust_rejected"].append({"partition": part, "offset": off, "sku": p["sku"], "delta": p["delta"],
                                                "available": st["available"]})
            return
        st["adjusted"] += p["delta"]
        st["available"] += p["delta"]

    def on_HoldRequested(self, t, p, part, off):
        oid = p["orderId"]
        if oid in self.orders:
            self.log["noops"].append((oid, "HoldRequested"))
            return
        need = {}
        for l in p["lines"]:
            need[l["sku"]] = need.get(l["sku"], 0) + l["qty"]
        o = {"id": oid, "lines": dict(need), "remaining": dict(need), "shipped": {s: 0 for s in need},
             "createdAt": t, "state": None, "deadline": None, "amount": sum(l["qty"] * l.get("unitPriceCents", 0)
                                                                            for l in p["lines"])}
        self.orders[oid] = o
        for s, q in need.items():
            if self.sku(s)["available"] < q:
                o["state"] = "rejected"
                self.log["rejections"].append({"orderId": oid, "sku": s, "requested": q,
                                               "available": self.sku(s)["available"]})
                return
        for s, q in need.items():
            st = self.sku(s)
            st["available"] -= q
            st["held"] += q
        pol = self.policy_at(t)
        o["state"] = "held"
        o["deadline"] = t + int(pol["holdMinutes"]) * 60000
        o["policy"] = pol.get("version")
        self.hseq += 1
        heapq.heappush(self.heap, (o["deadline"], self.hseq, oid))

    def _commit(self, o):
        for s, q in o["remaining"].items():
            st = self.sku(s)
            st["held"] -= q
            st["committed"] += q
        o["state"] = "paid"

    def on_PaymentCaptured(self, t, p, part, off):
        o = self.orders.get(p["orderId"])
        if o is None:
            self.log["noops"].append((p["orderId"], "PaymentCaptured:unknown"))
            return
        if o["state"] == "held":
            self._commit(o)
            o["paidAt"] = t
            return
        if o["state"] == "expired":
            self.log["late"].append(o["id"])
            pol = self.policy_at(t)
            if pol["latePayment"] == "rereserve_or_refund" and all(
                    self.sku(s)["available"] >= q for s, q in o["remaining"].items()):
                for s, q in o["remaining"].items():
                    st = self.sku(s)
                    st["available"] -= q
                    st["committed"] += q
                o["state"] = "paid"
                o["rereserved"] = True
                o["paidAt"] = t
                self.log["rereserved"].append(o["id"])
            else:
                o["state"] = "refund_flagged"
                self.log["refund_flagged"].append(o["id"])
            return
        if o["state"] == "rejected":
            o["state"] = "refund_flagged"
            self.log["refund_flagged"].append(o["id"])
            return
        self.log["noops"].append((o["id"], "PaymentCaptured:" + o["state"]))

    def on_Shipped(self, t, p, part, off):
        o = self.orders.get(p["orderId"])
        if o is None or o["state"] != "paid":
            self.log["ship_rejected"].append({"orderId": p["orderId"], "reason": "unknown_order" if o is None else
                                              ("not_paid" if o["state"] == "held" else "state_" + o["state"])})
            return
        req = {}
        for l in p["lines"]:
            req[l["sku"]] = req.get(l["sku"], 0) + l["qty"]
        for s, q in req.items():
            if o["remaining"].get(s, 0) < q:
                self.log["ship_rejected"].append({"orderId": o["id"], "reason": "exceeds_hold", "sku": s,
                                                  "qty": q, "remaining": o["remaining"].get(s, 0)})
                return
        for s, q in req.items():
            st = self.sku(s)
            st["committed"] -= q
            st["shipped"] += q
            o["remaining"][s] -= q
            o["shipped"][s] += q
        if all(v == 0 for v in o["remaining"].values()):
            o["state"] = "shipped"

    def on_OrderCancelled(self, t, p, part, off):
        o = self.orders.get(p["orderId"])
        if o is None or o["state"] not in ("held", "paid"):
            self.log["noops"].append((p["orderId"], "OrderCancelled:" + ("unknown" if o is None else o["state"])))
            return
        if o["state"] == "held":
            for s, q in o["remaining"].items():
                st = self.sku(s)
                st["held"] -= q
                st["available"] += q
                o["remaining"][s] = 0
            o["state"] = "cancelled"
            return
        pol = self.policy_at(t)
        any_shipped = any(v > 0 for v in o["shipped"].values())
        if pol["partialCancel"] == "release_none" and any_shipped:
            o["state"] = "cancelled"
            o["stranded"] = sum(o["remaining"].values())
            return
        for s, q in o["remaining"].items():
            st = self.sku(s)
            st["committed"] -= q
            st["available"] += q
            o["remaining"][s] = 0
        o["state"] = "cancelled"

    # -- outputs
    def stock_csv(self):
        b = io.StringIO()
        w = csv.writer(b, lineterminator="\n")
        w.writerow(["sku", "available", "held", "committed", "shipped"])
        for s in sorted(self.stock):
            v = self.stock[s]
            if v["received"] == 0 and v["adjusted"] == 0:
                continue        # only SKUs that ever had stock (an order for an unknown SKU makes no row)
            w.writerow([s, v["available"], v["held"], v["committed"], v["shipped"]])
        return b.getvalue()

    def stranded(self):
        return sum(o.get("stranded", 0) for o in self.orders.values() if o["state"] == "cancelled")

    def order_states(self):
        return {oid: o["state"] for oid, o in sorted(self.orders.items())}

    def summary(self):
        st = self.order_states()
        return {"orders": len(st), "rejected": sum(1 for v in st.values() if v == "rejected"),
                "expired_holds": len(self.log["expired"]), "late_payments": len(self.log["late"]),
                "rereserved": len(self.log["rereserved"]), "refund_flagged": len(self.log["refund_flagged"]),
                "units_shipped": sum(v["shipped"] for v in self.stock.values()),
                "units_committed_end": sum(v["committed"] for v in self.stock.values()),
                "duplicates_skipped": self.log["duplicates"], "invalid": len(self.log["invalid"])}


def replay(texts, policies=None, until=None, **kw):
    return Replayer(policies, **kw).run(texts, until)


# ----------------------------------------------------------------------------------------------- fixtures
def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def jdump(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


def make_receipts(rng):
    """s1: receipts for the brake set and the chain on partitions 0/1, a third SKU's receipts on partition 2 in a
    second file, price changes on the same topic, one tombstone, kcat's end-of-topic lines (stderr redirected)."""
    tp = Topic(rng)
    ev = Ev(rng)
    base = utc_ms(2026, 11, 17, 6, 40)
    rows = [  # (ms, sku, qty, asn, rome?)
        (base, "BRK-220", 24, "ASN-2026-11-0398", True),
        (base + 95000, "CHN-12S-126", 60, "ASN-2026-11-0398", True),
        (utc_ms(2026, 11, 18, 7, 12, 4, 311), "BRK-220", 12, "ASN-2026-11-0405", True),
        (utc_ms(2026, 11, 18, 7, 13, 51, 87), "CHN-12S-126", 40, "ASN-2026-11-0405", True),
        (utc_ms(2026, 11, 19, 13, 2, 40, 7), "CHN-12S-126", 25, "ASN-2026-11-0409", True),
        # the --at cut-off traps: 08:30 Rome (= 07:30Z) counts before 09:00 Rome; 08:30Z (= 09:30 Rome) does not
        (utc_ms(2026, 11, 20, 7, 30, 0, 0), "BRK-220", 18, "ASN-2026-11-0412", True),
        (utc_ms(2026, 11, 20, 8, 30, 0, 0), "CHN-12S-126", 30, "ASN-2026-11-0413", False),
        (utc_ms(2026, 11, 20, 9, 47, 12, 520), "BRK-220", 6, "ASN-2026-11-0414", True),
        (utc_ms(2026, 11, 21, 6, 55, 0, 140), "CHN-12S-126", 15, "ASN-2026-11-0418", True),
        (utc_ms(2026, 11, 21, 6, 58, 30, 902), "BRK-220", 10, "ASN-2026-11-0418", True),
    ]
    for ms, sku, q, asn, rome in rows:
        tp.produce(sku, ev.received(ms, sku, q, asn, rome), partition=0 if sku == "BRK-220" else 1)
    for i in range(6):
        sku = ["BRK-220", "CHN-12S-126"][i % 2]
        tp.produce(sku, ev.price(utc_ms(2026, 11, 17 + i // 2, 9, 0, 12 + i), sku, SKUS[sku][1] - 100 * i),
                   partition=0 if sku == "BRK-220" else 1)
    tp.produce("CHN-12S-126-OLD", None, partition=1, at=utc_ms(2026, 11, 19, 15, 0, 0))   # ops deleted a key
    # partition 2: tyres, a second file
    p2 = [(utc_ms(2026, 11, 17, 6, 52, 10, 1), 40), (utc_ms(2026, 11, 19, 7, 5, 33, 412), 20),
          (utc_ms(2026, 11, 20, 7, 45, 0, 0), 16)]
    for ms, q in p2:
        tp.produce("TYR-700x28-FLD", ev.received(ms, "TYR-700x28-FLD", q, "ASN-2026-11-04%02d" % (ms % 97), True),
                   partition=2)
    a = tp.dump(interleave=True, only={0, 1}, trailer=reached_end)
    b = tp.dump(interleave=False, only={2}, trailer=reached_end)
    return a, b


def make_race(rng):
    tp, ev = Topic(rng), Ev(rng)
    t0 = utc_ms(2026, 11, 24, 19, 58, 0, 0)
    tp.produce("BRK-220", ev.received(t0, "BRK-220", 3, "ASN-2026-11-0431"))
    tp.produce("CHN-12S-126", ev.received(t0 + 4000, "CHN-12S-126", 5, "ASN-2026-11-0431"))
    t = utc_ms(2026, 11, 24, 20, 0, 0, 120)
    orders = [
        ("ORD-2611-003301", [("BRK-220", 2)], 0),          # gets 2
        ("ORD-2611-003302", [("BRK-220", 2)], 180),        # 180 ms later: only 1 left -> rejected
        ("ORD-2611-003303", [("BRK-220", 1)], 2410),       # takes the last one
        ("ORD-2611-003304", [("CHN-12S-126", 1), ("BRK-220", 1)], 5032),  # BRK line short -> whole order rejected
        ("ORD-2611-003305", [("CHN-12S-126", 2)], 7114),   # chain fine (the rejected order took nothing)
        ("ORD-2611-003306", [("LGT-USB-800", 1)], 9980),   # never received -> rejected, available 0
    ]
    for oid, lines, d in orders:
        tp.produce(oid, ev.hold(t + d, oid, lines))
    tp.produce("ORD-2611-003301", ev.paid(t + 61000, "ORD-2611-003301", amount([("BRK-220", 2)])))
    return tp.dump(interleave=False)


def make_malformed(rng):
    """s2 zod: 8 messages, 3 invalid (qty as string, qty 0, missing orderId)."""
    tp, ev = Topic(rng), Ev(rng)
    t = utc_ms(2026, 11, 25, 10, 14, 0, 0)
    tp.produce("CST-11-34", ev.received(t, "CST-11-34", 8, "ASN-2026-11-0440"))
    good1 = ev.hold(t + 30000, "ORD-2611-003410", [("CST-11-34", 2)])
    bad_str = ev.hold(t + 41000, "ORD-2611-003411", [("CST-11-34", 1)])
    bad_str["lines"][0]["qty"] = "2"
    bad_zero = ev.hold(t + 52000, "ORD-2611-003412", [("CST-11-34", 1)])
    bad_zero["lines"][0]["qty"] = 0
    bad_noid = ev.paid(t + 64000, "ORD-2611-003410", amount([("CST-11-34", 2)]))
    del bad_noid["orderId"]
    good2 = ev.hold(t + 75000, "ORD-2611-003413", [("CST-11-34", 3)])
    good3 = ev.paid(t + 90000, "ORD-2611-003410", amount([("CST-11-34", 2)]))
    for p in (good1, bad_str, bad_zero, bad_noid, good2, good3):
        tp.produce(p.get("orderId", "ORD-2611-003410"), p)
    tp.produce("CST-11-34", ev.price(t + 99000, "CST-11-34", 5490))
    return tp.dump(interleave=False)


def make_expiry(rng):
    tp, ev = Topic(rng), Ev(rng)
    t0 = utc_ms(2026, 11, 26, 12, 0, 0, 0)
    tp.produce("TYR-700x28-FLD", ev.received(t0, "TYR-700x28-FLD", 10, "ASN-2026-11-0452"))
    tp.produce("TUB-29-PRS", ev.received(t0 + 2000, "TUB-29-PRS", 30, "ASN-2026-11-0452"))
    h = utc_ms(2026, 11, 26, 12, 5, 0, 0)
    spec = [  # order, lines, hold offset ms, pay offset ms (None = never)
        ("ORD-2611-003501", [("TYR-700x28-FLD", 2)], 0, 9 * 60000 + 3500),          # pays in time
        ("ORD-2611-003502", [("TYR-700x28-FLD", 4)], 41000, None),                 # never pays -> expires 12:20:41
        ("ORD-2611-003503", [("TYR-700x28-FLD", 2), ("TUB-29-PRS", 2)], 95000, 15 * 60000),   # pays AT deadline: late
        ("ORD-2611-003504", [("TYR-700x28-FLD", 1)], 130000, 15 * 60000 - 1),       # 1 ms before deadline: in time
        ("ORD-2611-003505", [("TUB-29-PRS", 6)], 200000, None),                     # expires
    ]
    for oid, lines, d, pay in spec:
        tp.produce(oid, ev.hold(h + d, oid, lines))
        if pay is not None:
            tp.produce(oid, ev.paid(h + d + pay, oid, amount(lines)))
    # the sweeper ticks every minute; it sent some twice after a restart (same minute, new eventId)
    for m in range(1, 31):
        tm = utc_ms(2026, 11, 26, 12, 0, 0, 0) + m * 60000 + 250
        tp.produce("hold-sweeper", ev.tick(tm), partition=0)
        if m in (21, 22, 23):
            tp.produce("hold-sweeper", ev.tick(tm + 40), partition=0)
    # someone grabs the expired tyres at 12:24
    tp.produce("ORD-2611-003506", ev.hold(utc_ms(2026, 11, 26, 12, 24, 10, 5), "ORD-2611-003506",
                                          [("TYR-700x28-FLD", 5)]))
    return tp.dump(interleave=False)


def make_partial(rng):
    tp, ev = Topic(rng), Ev(rng)
    t0 = utc_ms(2026, 11, 27, 8, 0, 0, 0)
    tp.produce("CST-11-34", ev.received(t0, "CST-11-34", 12, "ASN-2026-11-0466"))
    tp.produce("PED-SPD-CLP", ev.received(t0 + 1500, "PED-SPD-CLP", 6, "ASN-2026-11-0466"))
    tp.produce("BAR-TAPE-BLK", ev.received(t0 + 3100, "BAR-TAPE-BLK", 20, "ASN-2026-11-0466"))
    T = lambda h, m, s=0, ms=0: utc_ms(2026, 11, 27, h, m, s, ms)
    seq = [
        # P1: the incident pattern - 3 reserved, 2 shipped, rest cancelled -> 1 back on the shelf
        (T(9, 1, 3, 411), "hold", "ORD-2611-003601", [("CST-11-34", 3)]),
        (T(9, 4, 50, 12), "pay", "ORD-2611-003601", [("CST-11-34", 3)]),
        (T(14, 30, 0, 518), "ship", "ORD-2611-003601", [("CST-11-34", 2)]),
        (T(16, 12, 7, 90), "cancel", "ORD-2611-003601", "partial_oos"),
        # P2: ship more than held -> shipment rejected, nothing moves
        (T(9, 10, 0, 7), "hold", "ORD-2611-003602", [("PED-SPD-CLP", 2)]),
        (T(9, 11, 30, 300), "pay", "ORD-2611-003602", [("PED-SPD-CLP", 2)]),
        (T(14, 31, 2, 41), "ship", "ORD-2611-003602", [("PED-SPD-CLP", 3)]),
        # P3: unpaid hold shipped -> rejected (not paid), later expires
        (T(9, 20, 0, 0), "hold", "ORD-2611-003603", [("BAR-TAPE-BLK", 4)]),
        (T(9, 26, 0, 0), "ship", "ORD-2611-003603", [("BAR-TAPE-BLK", 4)]),
        # P4: fully shipped then cancelled -> no-op
        (T(10, 2, 0, 9), "hold", "ORD-2611-003604", [("CST-11-34", 2)]),
        (T(10, 3, 0, 9), "pay", "ORD-2611-003604", [("CST-11-34", 2)]),
        (T(14, 33, 0, 9), "ship", "ORD-2611-003604", [("CST-11-34", 2)]),
        (T(17, 0, 0, 9), "cancel", "ORD-2611-003604", "customer_request"),
        # P5: two lines, one line shipped, then cancelled -> the other line is released
        (T(10, 40, 0, 0), "hold", "ORD-2611-003605", [("PED-SPD-CLP", 1), ("BAR-TAPE-BLK", 3)]),
        (T(10, 41, 12, 0), "pay", "ORD-2611-003605", [("PED-SPD-CLP", 1), ("BAR-TAPE-BLK", 3)]),
        (T(14, 35, 0, 0), "ship", "ORD-2611-003605", [("BAR-TAPE-BLK", 3)]),
        (T(15, 2, 0, 0), "cancel", "ORD-2611-003605", "customer_request"),
        # P6: unpaid hold cancelled -> everything back
        (T(11, 0, 0, 0), "hold", "ORD-2611-003606", [("CST-11-34", 4)]),
        (T(11, 6, 0, 0), "cancel", "ORD-2611-003606", "customer_request"),
        # P7: paid, two partial shipments, still open at the end (1 committed)
        (T(11, 30, 0, 0), "hold", "ORD-2611-003607", [("CST-11-34", 3)]),
        (T(11, 31, 0, 0), "pay", "ORD-2611-003607", [("CST-11-34", 3)]),
        (T(14, 36, 0, 0), "ship", "ORD-2611-003607", [("CST-11-34", 1)]),
        (T(16, 50, 0, 0), "ship", "ORD-2611-003607", [("CST-11-34", 1)]),
    ]
    for ms, kind, oid, x in seq:
        p = {"hold": lambda: ev.hold(ms, oid, x), "pay": lambda: ev.paid(ms, oid, amount(x)),
             "ship": lambda: ev.shipped(ms, oid, x), "cancel": lambda: ev.cancelled(ms, oid, x)}[kind]()
        tp.produce(oid, p)
    for m in range(0, 10 * 60, 5):   # sweeper every 5 minutes 09:00-19:00
        tp.produce("hold-sweeper", ev.tick(T(9, 0) + m * 60000 + 200), partition=0)
    return tp.dump(interleave=False)


def make_late(rng):
    tp, ev = Topic(rng), Ev(rng)
    T = lambda h, m, s=0, ms=0: utc_ms(2026, 11, 26, h, m, s, ms)
    tp.produce("LGT-USB-800", ev.received(T(7, 0), "LGT-USB-800", 4, "ASN-2026-11-0458"))
    tp.produce("BRK-220", ev.received(T(7, 0, 3), "BRK-220", 2, "ASN-2026-11-0458"))
    tp.produce("TUB-29-PRS", ev.received(T(7, 0, 9), "TUB-29-PRS", 10, "ASN-2026-11-0458"))
    seq = [
        # L1: expires 18:15, pays 18:31 (bank transfer app); stock still there -> re-reserved
        (T(18, 0, 0, 312), "hold", "ORD-2611-003701", [("LGT-USB-800", 1)]),
        (T(18, 31, 7, 4), "pay", "ORD-2611-003701", [("LGT-USB-800", 1)]),
        # L2: brake set, expires 18:17; the other cart takes both at 18:20; L2 pays 18:26 -> refund flag
        (T(18, 2, 0, 0), "hold", "ORD-2611-003702", [("BRK-220", 2)]),
        (T(18, 20, 0, 0), "hold", "ORD-2611-003703", [("BRK-220", 2)]),
        (T(18, 21, 0, 0), "pay", "ORD-2611-003703", [("BRK-220", 2)]),
        (T(18, 26, 40, 0), "pay", "ORD-2611-003702", [("BRK-220", 2)]),
        # L3: two lines; after expiry only 1 light is left (L5 bought 2, L1 re-reserved 1) but tubes are fine
        # -> all-or-nothing -> refund flag
        (T(18, 5, 0, 0), "hold", "ORD-2611-003704", [("LGT-USB-800", 3), ("TUB-29-PRS", 2)]),
        (T(18, 22, 0, 0), "hold", "ORD-2611-003705", [("LGT-USB-800", 2)]),
        (T(18, 25, 3, 0), "pay", "ORD-2611-003705", [("LGT-USB-800", 2)]),
        (T(18, 40, 0, 0), "pay", "ORD-2611-003704", [("LGT-USB-800", 3), ("TUB-29-PRS", 2)]),
        # L4: normal in-time order
        (T(18, 30, 0, 0), "hold", "ORD-2611-003706", [("TUB-29-PRS", 4)]),
        (T(18, 33, 0, 0), "pay", "ORD-2611-003706", [("TUB-29-PRS", 4)]),
    ]
    for ms, kind, oid, x in seq:
        p = {"hold": lambda: ev.hold(ms, oid, x), "pay": lambda: ev.paid(ms, oid, amount(x))}[kind]()
        tp.produce(oid, p)
    for m in range(0, 61, 1):
        tp.produce("hold-sweeper", ev.tick(T(18, 0) + m * 60000 + 500), partition=0)
    return tp.dump(interleave=False)


def gen_traffic(rng, ev, tp, start, minutes, n_orders, stock, prefix, first_no, restock=(), pay_mix=None,
                shipping=None):
    """A flash-sale stream. Returns the list of produced (key, payload) for later redelivery games."""
    skus = list(stock)
    weights = [stock[s] for s in skus]
    for s in skus:
        tp.produce(s, ev.received(start - rng.randint(600000, 1800000), s, stock[s], "ASN-%s-%04d" % (
            iso_z(start)[:7], rng.randint(500, 900))))
    for ms, s, q in restock:
        tp.produce(s, ev.received(ms, s, q, "ASN-%s-%04d" % (iso_z(ms)[:7], rng.randint(500, 900))))
    produced = []
    used = set()
    # arrivals: 60 % in the first quarter (the newsletter), the rest spread
    times = []
    for i in range(n_orders):
        if rng.random() < 0.6:
            off = int(rng.random() ** 1.7 * minutes * 60000 * 0.25)
        else:
            off = int(rng.random() * minutes * 60000)
        times.append(start + off)
    times.sort()
    pay_mix = pay_mix or [(0.70, 40, 540), (0.13, 540, 1140), (0.07, 1200, 2400), (0.10, None, None)]
    for i, t in enumerate(times):
        while t in used:
            t += 1
        used.add(t)
        oid = "%s-%06d" % (prefix, first_no + i)
        nl = 1 if rng.random() < 0.75 else 2
        lines = []
        for s in rng.sample(skus, nl) if nl <= len(skus) else skus:
            s = rng.choices(skus, weights)[0] if not lines else s
            if any(x[0] == s for x in lines):
                continue
            lines.append((s, 1 if rng.random() < 0.8 else 2))
        p = ev.hold(t, oid, lines)
        tp.produce(oid, p)
        produced.append((oid, p))
        r = rng.random()
        acc = 0
        pay_at = None
        for share, lo, hi in pay_mix:
            acc += share
            if r < acc:
                if lo is not None:
                    pay_at = t + rng.randint(lo * 1000, hi * 1000)
                break
        if pay_at is not None:
            while pay_at in used:
                pay_at += 1
            used.add(pay_at)
            pp = ev.paid(pay_at, oid, amount(lines))
            tp.produce(oid, pp)
            produced.append((oid, pp))
            if rng.random() < 0.05:
                c = pay_at + rng.randint(120000, 3000000)
                pc = ev.cancelled(c, oid, rng.choice(["customer_request", "fraud_check"]))
                tp.produce(oid, pc)
                produced.append((oid, pc))
            elif shipping and rng.random() < shipping[2]:
                sh = shipping[0] + rng.randint(0, shipping[1])
                if sh > pay_at:
                    ps = ev.shipped(sh, oid, lines)
                    tp.produce(oid, ps)
                    produced.append((oid, ps))
        elif rng.random() < 0.3:
            c = t + rng.randint(60000, 800000)
            pc = ev.cancelled(c, oid, "customer_request")
            tp.produce(oid, pc)
            produced.append((oid, pc))
    m = 0
    while m <= minutes + 45:
        tp.produce("hold-sweeper", ev.tick(start + m * 60000 + 300), partition=0)
        m += 1
    return produced


def prune_rejected(tp, produced=None, policies=None, keep=3):
    """Customers whose hold was rejected never reach the payment page: drop their follow-up events, except for
    `keep` of them (the payment page was already open: those payments are real and end up refund-flagged)."""
    r = replay([("x", tp.dump(interleave=False))], policies)
    rej = [x["orderId"] for x in r.log["rejections"]]
    kept = set()
    for o in rej:
        if len(kept) >= keep:
            break
        if any(m[3] and m[3].get("orderId") == o and m[3]["type"] == "PaymentCaptured" for m in tp.msgs):
            kept.add(o)
    drop = set(rej) - kept
    tp.msgs = [m for m in tp.msgs if not (m[3] and m[3].get("orderId") in drop and m[3]["type"] != "HoldRequested")]
    if produced is not None:
        produced[:] = [(o, p) for o, p in produced if not (o in drop and p["type"] != "HoldRequested")]


def make_bf(rng):
    tp, ev = Topic(rng), Ev(rng)
    start = utc_ms(2026, 11, 27, 23, 0, 0, 0)   # Black Friday 00:00 Rome
    stock = {"BRK-220": 170, "CHN-12S-126": 330, "TYR-700x28-FLD": 230, "CST-11-34": 105, "LGT-USB-800": 150,
             "PED-SPD-CLP": 85}
    restock = [(start + 95 * 60000 + 12345, "CST-11-34", 40), (start + 130 * 60000 + 777, "BRK-220", 30)]
    produced = gen_traffic(rng, ev, tp, start, 180, 1450, stock, "ORD-2611", 8000, restock,
                           shipping=(start + 150 * 60000, 40 * 60000, 0.25))
    prune_rejected(tp, produced, [dict(DEFAULT_POLICY, holdMinutes=15, latePayment="rereserve_or_refund",
                                       effectiveFrom="1970-01-01T00:00:00Z")])
    # the two restock receipts are re-delivered in s7 too
    produced += [(m[2], m[3]) for m in tp.msgs if m[3] and m[3]["type"] == "StockReceived"
                 and ms_of(m[3]["occurredAt"]) > start]
    return tp, ev, produced


def make_redelivered(rng, tp, ev, produced):
    """Consumer re-deliveries: same envelope payload (same eventId) re-appended later in its partition, plus
    upstream retries with a NEW eventId: cancellations, payments (webhook retry) and cart hold retries."""
    extra = 0
    picks = set(rng.sample(range(len(produced)), 160))
    picks |= {i for i, (k, p) in enumerate(produced) if p["type"] == "StockReceived"}
    for i in sorted(picks):
        oid, p = produced[i]
        tp.produce(oid, p, headers=["redelivery", "1"], lag=rng.randint(30000, 900000))
        extra += 1
    by_type = {}
    for oid, p in produced:
        by_type.setdefault(p["type"], []).append((oid, p))
    for typ, n in (("OrderCancelled", 20), ("PaymentCaptured", 30), ("HoldRequested", 20)):
        for oid, p in rng.sample(by_type[typ], n):
            q = dict(p)
            q["eventId"] = ev.uuid()
            q["occurredAt"] = iso_z(ms_of(p["occurredAt"]) + rng.randint(5000, 90000))
            tp.produce(oid, q, headers=["retry-of", p["eventId"]])
            extra += 1
    return tp.dump(interleave=True, trailer=reached_end), extra


def make_cycle_counts(rng):
    tp, ev = Topic(rng), Ev(rng)
    T = lambda d, h, m, s=0: utc_ms(2026, 12, d, h, m, s, 0)
    tp.produce("PED-SPD-CLP", ev.received(T(2, 7, 0), "PED-SPD-CLP", 20, "ASN-2026-12-0102"))
    tp.produce("BAR-TAPE-BLK", ev.received(T(2, 7, 0, 4), "BAR-TAPE-BLK", 30, "ASN-2026-12-0102"))
    tp.produce("ORD-2612-000210", ev.hold(T(2, 9, 0), "ORD-2612-000210", [("PED-SPD-CLP", 4)]))
    tp.produce("ORD-2612-000210", ev.paid(T(2, 9, 3), "ORD-2612-000210", amount([("PED-SPD-CLP", 4)])))
    tp.produce("PED-SPD-CLP", ev.adjusted(T(2, 10, 15), "PED-SPD-CLP", -2, "damaged"))
    tp.produce("BAR-TAPE-BLK", ev.adjusted(T(2, 10, 16), "BAR-TAPE-BLK", 3, "cycle_count"))
    tp.produce("ORD-2612-000211", ev.hold(T(2, 11, 0), "ORD-2612-000211", [("BAR-TAPE-BLK", 25)]))
    # cycle count finds 10 fewer tapes but only 8 are free (25 held) -> refused, never negative
    tp.produce("BAR-TAPE-BLK", ev.adjusted(T(2, 11, 5), "BAR-TAPE-BLK", -10, "cycle_count"))
    tp.produce("PED-SPD-CLP", ev.adjusted(T(2, 12, 0), "PED-SPD-CLP", -14, "cycle_count"))
    tp.produce("ORD-2612-000212", ev.hold(T(2, 12, 30), "ORD-2612-000212", [("PED-SPD-CLP", 1)]))
    for m in range(0, 6 * 60, 15):
        tp.produce("hold-sweeper", ev.tick(T(2, 9, 0) + m * 60000 + 100), partition=0)
    return tp.dump(interleave=False)


def make_adjust_violation(rng):
    tp, ev = Topic(rng), Ev(rng)
    T = lambda h, m, s=0: utc_ms(2026, 12, 4, h, m, s, 0)
    tp.produce("LGT-USB-800", ev.received(T(7, 0), "LGT-USB-800", 6, "ASN-2026-12-0131"))
    tp.produce("ORD-2612-000480", ev.hold(T(8, 0), "ORD-2612-000480", [("LGT-USB-800", 4)]))
    tp.produce("ORD-2612-000480", ev.paid(T(8, 2), "ORD-2612-000480", amount([("LGT-USB-800", 4)])))
    tp.produce("LGT-USB-800", ev.adjusted(T(9, 0), "LGT-USB-800", -4, "damaged"))   # only 2 free -> refuse
    tp.produce("LGT-USB-800", ev.adjusted(T(9, 30), "LGT-USB-800", -1, "damaged"))  # fine
    return tp.dump(interleave=False)


def make_history(rng):
    """s9: 2026-11-15 .. 2026-12-10 with three policy versions."""
    tp, ev = Topic(rng), Ev(rng)
    pols = [
        {"version": "2026-09", "effectiveFrom": "2026-09-01T00:00:00+02:00", "holdMinutes": 15,
         "latePayment": "rereserve_or_refund", "partialCancel": "release_remainder",
         "note": "baseline after the summer sale"},
        {"version": "2026-11-bf", "effectiveFrom": "2026-11-20T00:00:00+01:00", "holdMinutes": 10,
         "latePayment": "refund", "partialCancel": "release_remainder",
         "note": "Black Friday week: short holds, no re-reserve on late payment"},
        {"version": "2026-12", "effectiveFrom": "2026-12-01T06:00:00Z", "holdMinutes": 20,
         "latePayment": "rereserve_or_refund", "partialCancel": "release_remainder",
         "note": "December: longer holds for bank-app payments"},
    ]
    stock = {"BRK-220": 60, "CHN-12S-126": 90, "TUB-29-PRS": 150, "LGT-USB-800": 40, "BAR-TAPE-BLK": 70}
    produced = []
    no = 1
    for day in range(15, 41):   # 15 Nov .. 10 Dec
        d = dt.date(2026, 11, 1) + dt.timedelta(days=day - 1)
        start = utc_ms(d.year, d.month, d.day, 17, 0, 0, 0)
        st = {s: max(4, v // 8 + rng.randint(-2, 6)) for s, v in stock.items()}
        produced += gen_traffic(rng, ev, tp, start, 120, 55, st, "ORD-%02d%02d" % (d.year % 100, d.month), no * 1)
        no += 55
    prune_rejected(tp, None, pols)
    # planted boundary orders
    b = utc_ms(2026, 11, 19, 22, 55, 0, 0)  # 23:55 Rome on 19 Nov: created under 2026-09 (15 min)
    tp.produce("BRK-220", ev.received(b - 60000, "BRK-220", 2, "ASN-2026-11-0601"))
    tp.produce("ORD-2611-009001", ev.hold(b, "ORD-2611-009001", [("BRK-220", 1)]))
    tp.produce("ORD-2611-009001", ev.paid(b + 13 * 60000, "ORD-2611-009001", amount([("BRK-220", 1)])))  # in time (15)
    b2 = utc_ms(2026, 11, 19, 23, 1, 0, 0)  # 00:01 Rome on 20 Nov: 10 min hold, paid after 12 min -> late, refund
    tp.produce("ORD-2611-009002", ev.hold(b2, "ORD-2611-009002", [("BRK-220", 1)]))
    tp.produce("ORD-2611-009002", ev.paid(b2 + 12 * 60000, "ORD-2611-009002", amount([("BRK-220", 1)])))
    b3 = utc_ms(2026, 12, 1, 5, 52, 0, 0)   # created under 2026-11-bf (10 min), expires 06:02, paid 06:07 under 2026-12
    tp.produce("LGT-USB-800", ev.received(b3 - 120000, "LGT-USB-800", 3, "ASN-2026-12-0001"))
    tp.produce("ORD-2612-009003", ev.hold(b3, "ORD-2612-009003", [("LGT-USB-800", 1)]))
    tp.produce("ORD-2612-009003", ev.paid(b3 + 15 * 60000, "ORD-2612-009003", amount([("LGT-USB-800", 1)])))
    for m in range(0, 60):
        tp.produce("hold-sweeper", ev.tick(utc_ms(2026, 11, 19, 22, 50, 0, 0) + m * 60000 + 300), partition=0)
        tp.produce("hold-sweeper", ev.tick(utc_ms(2026, 12, 1, 5, 40, 0, 0) + m * 60000 + 300), partition=0)
    return tp.dump(interleave=True, trailer=reached_end), pols


def make_incident(rng):
    """s10: 3 Dec, one afternoon of traffic under the legacy policy with exactly one partially shipped and then
    cancelled order (ORD-2612-001477): its remaining unit stays stranded under partialCancel=release_none."""
    tp, ev = Topic(rng), Ev(rng)
    start = utc_ms(2026, 12, 3, 13, 0, 0, 0)
    stock = {"CHN-12S-126": 30, "TUB-29-PRS": 60, "BAR-TAPE-BLK": 25, "PED-SPD-CLP": 12}
    # gen_traffic ships only whole orders, so no other order is ever partially shipped
    gen_traffic(rng, ev, tp, start, 150, 120, stock, "ORD-2612", 1300,
                shipping=(start + 100 * 60000, 40 * 60000, 0.3))
    prune_rejected(tp, None, [dict(DEFAULT_POLICY, partialCancel="release_none", effectiveFrom="1970-01-01T00:00:00Z")])
    oid = "ORD-2612-001477"
    t = start + 47 * 60000 + 3311
    tp.produce("CST-11-34", ev.received(start - 900000, "CST-11-34", 10, "ASN-2026-12-0144"))
    tp.produce("CST-11-34", ev.received(start + 70 * 60000, "CST-11-34", 4, "ASN-2026-12-0151"))
    tp.produce(oid, ev.hold(t, oid, [("CST-11-34", 3)]))
    tp.produce(oid, ev.paid(t + 4 * 60000 + 120, oid, amount([("CST-11-34", 3)])))
    tp.produce(oid, ev.shipped(start + 118 * 60000, oid, [("CST-11-34", 2)]))
    tp.produce(oid, ev.cancelled(start + 141 * 60000 + 5, oid, "partial_oos"))
    return tp.dump(interleave=True, trailer=reached_end), oid


# ----------------------------------------------------------------------------------------------- shrink truth
def stranded_under(lines, pol):
    return replay([("x", "\n".join(lines))], [pol]).stranded()


def ddmin_one_minimal(lines, pol):
    """Greedy 1-minimal reduction (reference only; QA checks size and the property, not this exact subset)."""
    cur = list(lines)
    changed = True
    while changed:
        changed = False
        for i in range(len(cur)):
            cand = cur[:i] + cur[i + 1:]
            if stranded_under(cand, pol) > 0:
                cur = cand
                changed = True
                break
    return cur


# ----------------------------------------------------------------------------------------------- notes
SCHEMA_NOTE = """# order-events — what is on the topic (schema v3)

Team wiki copy, last edited 2026-10-02. Topic `order-events`, 3 partitions, key = orderId for order events, sku for
stock events, `hold-sweeper` for the sweeper ticks. Every message value is a JSON object with `type`, `schemaVersion`,
`eventId` (uuid, set by the producer, kept on retries of the same send) and `occurredAt` (business time, ISO-8601;
inventory-svc writes local time with +01:00/+02:00, everybody else writes Z).

The Kafka timestamp (`ts` in a kcat dump) is when the broker got the message. It is NOT business time: redelivered
or retried messages get a later ts.

| type | producer | fields |
|---|---|---|
| StockReceived | inventory-svc | sku, qty (>0), warehouse, asn |
| StockAdjusted | inventory-svc | sku, delta (≠0, negative = damaged / cycle count short), reason, warehouse |
| PriceChanged | catalog-svc | sku, priceCents, currency (not stock-relevant) |
| HoldRequested | order-svc | orderId, cartId, customerRef, lines[{sku, qty, unitPriceCents}] |
| PaymentCaptured | payments-svc | orderId, amountCents, currency, pspRef |
| Shipped | order-svc | orderId, shipmentId, carrier, lines[{sku, qty}] (can be partial) |
| OrderCancelled | order-svc | orderId, reason (customer_request, fraud_check, partial_oos) |
| HoldSweepTick | hold-sweeper | sweeper (fires every minute; after a restart it may fire twice) |

Compaction is off, but ops deleted a few keys by hand in November (tombstones: value null).
"""

KCAT_NOTE = """How I pulled the dumps (bench laptop, VPN to the staging cluster's mirror topic)

kcat -C -b kafka-mirror-01:9092 -t order-events -p 0 -p 1 -o s@1763361600000 -o e@1763769600000 -J -e > receipts.jsonl 2>&1
kcat -C -b kafka-mirror-01:9092 -t order-events -p 2 -o s@1763361600000 -o e@1763769600000 -J -e > receipts_p2.jsonl 2>&1
  (forgot partition 2 the first time; 2>&1 so the "Reached end" lines are in the files, sorry)

Black Friday: kcat -C -b kafka-mirror-01:9092 -t order-events -o s@1764284400000 -o e@1764302400000 -J -e > bf2026.jsonl
  -> filtered to the flash-sale SKUs with jq afterwards
The redelivered one is the same window pulled from the consumer's dead-letter replay topic, which the consumer
re-processed on the 28th; see the incident thread.

Remember: kcat prints partitions in fetch batches, so the file is NOT in time order.
"""

TICKET = """SUP-48211  Oversold on Black Friday: BRK-220 and CST-11-34
Opened by: customer care (Giulia R.)  Priority: high

We sold 9 brake sets and 4 cassettes we did not have. Several customers got "payment received" mails and then a
cancellation. Warehouse says the holds "never expired" on some carts. Others say the consumer replayed the
dead-letter topic on the 28th and counted things twice. Can engineering tell us what really happened?

-- comment (Chiara): I will replay the dumps offline with the old and the new hold policy before we touch prod.
"""


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2611)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    R = os.path.join(a.out, "replay-data")
    E = os.path.join(R, "events")
    P = os.path.join(R, "policies")
    truth = {}

    def rng(k):
        return random.Random(a.seed * 1000 + k)

    # s1
    rec, rec2 = make_receipts(rng(1))
    w(os.path.join(E, "receipts.jsonl"), rec)
    w(os.path.join(E, "receipts_p2.jsonl"), rec2)
    r1 = replay([("receipts.jsonl", rec)])
    r1b = replay([("receipts.jsonl", rec), ("receipts_p2.jsonl", rec2)])
    cut = ms_of("2026-11-20T09:00:00+01:00")
    at = Replayer()
    for t, part, off, p in at.load([("a", rec), ("b", rec2)]):
        if t <= cut:
            at.step(t, part, off, p)
    w(os.path.join(a.truth, "s1_stock_receipts.csv"), r1.stock_csv())
    w(os.path.join(a.truth, "s1_stock_both.csv"), r1b.stock_csv())
    w(os.path.join(a.truth, "s1_stock_at_0900.csv"), at.stock_csv())
    truth["s1"] = {"available_receipts": {s: v["available"] for s, v in r1.stock.items()},
                   "available_both": {s: v["available"] for s, v in r1b.stock.items()},
                   "available_at_2026-11-20T09:00:00+01:00": {s: v["available"] for s, v in at.stock.items()},
                   "tombstones": r1.log["tombstones"], "non_json_lines": r1.log["non_json"],
                   "ignored_price_changes": r1.log["ignored_types"], "stock_events": r1.log["events"]}
    # s2
    race = make_race(rng(2))
    w(os.path.join(E, "race.jsonl"), race)
    r2 = replay([("race.jsonl", race)])
    w(os.path.join(a.truth, "s2_stock_race.csv"), r2.stock_csv())
    mal = make_malformed(rng(3))
    w(os.path.join(E, "malformed_sample.jsonl"), mal)
    r2m = replay([("m", mal)])
    w(os.path.join(a.truth, "s2_stock_malformed.csv"), r2m.stock_csv())
    truth["s2"] = {"rejections": r2.log["rejections"], "states": r2.order_states(),
                   "invalid": r2m.log["invalid"], "malformed_states": r2m.order_states()}
    # s3
    exp = make_expiry(rng(4))
    w(os.path.join(E, "expiry.jsonl"), exp)
    r3 = replay([("e", exp)])
    w(os.path.join(a.truth, "s3_stock_expiry.csv"), r3.stock_csv())
    r3u = Replayer()
    cut3 = ms_of("2026-11-26T12:21:00Z")
    for t, part, off, p in r3u.load([("e", exp)]):
        if t <= cut3:
            r3u.step(t, part, off, p)
    r3u.expire_until(cut3)
    w(os.path.join(a.truth, "s3_stock_until_1221.csv"), r3u.stock_csv())
    truth["s3"] = {"states": r3.order_states(), "expired": r3.log["expired"], "late": r3.log["late"],
                   "deadlines": {o: iso_z(v["deadline"]) for o, v in r3.orders.items() if v["deadline"]}}
    # s4
    par = make_partial(rng(5))
    w(os.path.join(E, "partial.jsonl"), par)
    r4 = replay([("p", par)])
    w(os.path.join(a.truth, "s4_stock_partial.csv"), r4.stock_csv())
    truth["s4"] = {"states": r4.order_states(), "ship_rejected": r4.log["ship_rejected"],
                   "noops": r4.log["noops"],
                   "remaining": {o: v["remaining"] for o, v in r4.orders.items()}}
    # s5
    policy = {"version": "2026-11", "holdMinutes": 15, "latePayment": "rereserve_or_refund",
              "partialCancel": "release_remainder",
              "comment": "late payment: put the hold back if every line is still in stock, else flag for refund"}
    w(os.path.join(R, "policy.json"), jdump(policy))
    late = make_late(rng(6))
    w(os.path.join(E, "late_pay.jsonl"), late)
    r5 = replay([("l", late)], [dict(policy, effectiveFrom="1970-01-01T00:00:00Z")])
    w(os.path.join(a.truth, "s5_stock_late.csv"), r5.stock_csv())
    pol_ref = {"version": "2026-11-refund-only", "holdMinutes": 15, "latePayment": "refund",
               "partialCancel": "release_remainder"}
    w(os.path.join(a.check_inputs, "policy_refund_only.json"), jdump(pol_ref))
    r5b = replay([("l", late)], [dict(pol_ref, effectiveFrom="1970-01-01T00:00:00Z")])
    w(os.path.join(a.truth, "s5_stock_late_refund_only.csv"), r5b.stock_csv())
    truth["s5"] = {"states": r5.order_states(), "rereserved": r5.log["rereserved"],
                   "refund_flagged": r5.log["refund_flagged"], "refund_only_flagged": r5b.log["refund_flagged"]}
    # s6
    tp, ev, produced = make_bf(rng(7))
    bf = tp.dump(interleave=True, trailer=reached_end)
    w(os.path.join(E, "bf2026.jsonl"), bf)
    h10 = {"version": "hold10", "holdMinutes": 10, "latePayment": "rereserve_or_refund",
           "partialCancel": "release_remainder"}
    h20 = dict(h10, version="hold20", holdMinutes=20)
    w(os.path.join(P, "hold10.json"), jdump(h10))
    w(os.path.join(P, "hold20.json"), jdump(h20))
    s6 = {}
    for name, pol in (("hold10", h10), ("hold20", h20)):
        rp = replay([("bf", bf)], [dict(pol, effectiveFrom="1970-01-01T00:00:00Z")])
        w(os.path.join(a.truth, "s6_stock_%s.csv" % name), rp.stock_csv())
        s6[name] = rp.summary()
        s6[name]["rejected_orders"] = sorted(o for o, s in rp.order_states().items() if s == "rejected")
    # file-order replay (the trap): what a naive replay in dump order would say
    naive = Replayer([dict(h10, effectiveFrom="1970-01-01T00:00:00Z")])
    recs = []
    for line in bf.splitlines():
        if line.startswith("{"):
            env = json.loads(line)
            if env["payload"]:
                p = json.loads(env["payload"])
                recs.append((ms_of(p["occurredAt"]), env["partition"], env["offset"], p))
    for t, part, off, p in recs:
        naive.step(t, part, off, p)
    s6["naive_file_order_hold10_rejected"] = naive.summary()["rejected"]
    # availability timeline every 15 min, hold10 vs hold20 (the value after everything up to the boundary)
    tl = {}
    for name, pol in (("hold10", h10), ("hold20", h20)):
        rp = Replayer([dict(pol, effectiveFrom="1970-01-01T00:00:00Z")])
        evs = rp.load([("bf", bf)])
        start = utc_ms(2026, 11, 27, 23, 0, 0, 0)
        bounds = [start + k * 15 * 60000 for k in range(1, 13)]
        out, i = [], 0
        for bnd in bounds:
            while i < len(evs) and evs[i][0] <= bnd:
                rp.step(*evs[i])
                i += 1
            rp.expire_until(bnd)
            out.append({"at": iso_z(bnd), **{s: rp.stock[s]["available"] for s in sorted(rp.stock)}})
        tl[name] = out
    s6["timeline_15min"] = tl
    truth["s6"] = s6
    # s7
    red, extra = make_redelivered(rng(8), tp, ev, produced)
    w(os.path.join(E, "bf2026_redelivered.jsonl"), red)
    r7 = replay([("r", red)], [dict(h10, effectiveFrom="1970-01-01T00:00:00Z")])
    w(os.path.join(a.truth, "s7_stock_redelivered_hold10.csv"), r7.stock_csv())
    r7n = replay([("r", red)], [dict(h10, effectiveFrom="1970-01-01T00:00:00Z")], dedupe=False)
    clean = open(os.path.join(a.truth, "s6_stock_hold10.csv")).read()
    assert r7.stock_csv() == clean, "redelivered stream must replay to the clean hold10 state"
    truth["s7"] = {"same_eventId_duplicates": r7.log["duplicates"], "extra_messages": extra,
                   "noops_new_eventId": len(r7.log["noops"]) - len(replay([("bf", bf)], [dict(
                       h10, effectiveFrom="1970-01-01T00:00:00Z")]).log["noops"]),
                   "no_dedupe_received": {k: v["received"] for k, v in sorted(r7n.stock.items())},
                   "received": {k: v["received"] for k, v in sorted(r7.stock.items())},
                   "no_dedupe_summary": r7n.summary(), "summary": r7.summary()}
    # s8
    cyc = make_cycle_counts(rng(9))
    w(os.path.join(E, "cycle_counts.jsonl"), cyc)
    r8 = replay([("c", cyc)])
    w(os.path.join(a.truth, "s8_stock_cycle_counts.csv"), r8.stock_csv())
    vio = make_adjust_violation(rng(10))
    w(os.path.join(a.check_inputs, "adjust_violation.jsonl"), vio)
    r8v = replay([("v", vio)])
    w(os.path.join(a.truth, "s8_stock_adjust_violation.csv"), r8v.stock_csv())
    truth["s8"] = {"adjust_rejected": r8.log["adjust_rejected"], "violation_rejected": r8v.log["adjust_rejected"],
                   "conservation_ok": r8.conservation_ok() and r8v.conservation_ok()}
    # s9
    hist, pols = make_history(rng(11))
    w(os.path.join(E, "nov_dec_2026.jsonl"), hist)
    for p in pols:
        w(os.path.join(P, "history", "policy-%s.json" % p["version"]), jdump(p))
    r9 = replay([("h", hist)], pols)
    w(os.path.join(a.truth, "s9_stock_history.csv"), r9.stock_csv())
    single = replay([("h", hist)], [dict(pols[-1], effectiveFrom="1970-01-01T00:00:00Z")])
    truth["s9"] = {"states": {o: r9.orders[o]["state"] for o in ("ORD-2611-009001", "ORD-2611-009002",
                                                                  "ORD-2612-009003")},
                   "hold_policy": {o: r9.orders[o]["policy"] for o in ("ORD-2611-009001", "ORD-2611-009002",
                                                                       "ORD-2612-009003")},
                   "summary": r9.summary(), "single_latest_policy_summary": single.summary(),
                   "policy_at": {"2026-11-19T22:59:59Z": "2026-09", "2026-11-19T23:00:00Z": "2026-11-bf",
                                 "2026-12-01T06:59:00+01:00": "2026-12", "2026-12-01T05:59:59Z": "2026-11-bf"}}
    # s10
    inc, oid = make_incident(rng(12))
    w(os.path.join(E, "incident_2026-12-03.jsonl"), inc)
    legacy = {"version": "legacy-2025", "holdMinutes": 15, "latePayment": "refund", "partialCancel": "release_none",
              "comment": "what order-svc did until 2026-12-04 (hotfix 4.18.2)"}
    w(os.path.join(P, "legacy-2025.json"), jdump(legacy))
    L = dict(legacy, effectiveFrom="1970-01-01T00:00:00Z")
    rl = replay([("i", inc)], [L])
    rc = replay([("i", inc)], [dict(policy, effectiveFrom="1970-01-01T00:00:00Z")])
    assert rl.stranded() == 1 and rc.stranded() == 0
    data_lines = [ln for ln in inc.splitlines() if ln.startswith("{") and json.loads(ln)["payload"]]
    mini = ddmin_one_minimal(data_lines, L)
    mini_ids = [json.loads(json.loads(x)["payload"])["eventId"] for x in mini]
    w(os.path.join(a.truth, "s10_stock_incident_legacy.csv"), rl.stock_csv())
    w(os.path.join(a.truth, "s10_stock_incident_current.csv"), rc.stock_csv())
    truth["s10"] = {"stranded_order": oid, "stranded_units": rl.stranded(), "minimal_events": len(mini),
                    "reference_minimal_eventIds": mini_ids,
                    "order_event_types": [json.loads(json.loads(x)["payload"])["type"] for x in mini],
                    "input_messages": len(data_lines)}
    # notes
    N = os.path.join(R, "notes")
    w(os.path.join(N, "order-events-schema.md"), SCHEMA_NOTE)
    w(os.path.join(N, "how-i-dumped.txt"), KCAT_NOTE)
    w(os.path.join(N, "SUP-48211.txt"), TICKET)
    w(os.path.join(a.truth, "holdreplay_truth.json"), jdump(truth))


if __name__ == "__main__":
    main()
