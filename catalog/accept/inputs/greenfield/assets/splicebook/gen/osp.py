"""QA-side reference model for splicebook (stdlib only). Never shipped to the persona.

Reads the persona's CSV lists (closure models, closures, cables, splitters, splices, OLT ports, customers), the
contractor's legacy splice sheets and the crews' work-order CSVs, and computes what the hidden checks compare
against: import refusals, validation findings, upstream/downstream traces, paper loss budgets, semantic three-way
merges with invariant checks, ribbon (mass fusion) splices and GIS feature counts.

Fibre colours follow the TIA-598 order (1 blue ... 12 aqua); units 13-24 repeat the colours with a stripe.
"""
import copy
import csv
import os
import re

COL = ["BL", "OR", "GR", "BR", "SL", "WH", "RD", "BK", "YL", "VI", "RS", "AQ"]
FULL = {"BLUE": "BL", "ORANGE": "OR", "GREEN": "GR", "BROWN": "BR", "SLATE": "SL", "WHITE": "WH", "RED": "RD",
        "BLACK": "BK", "YELLOW": "YL", "VIOLET": "VI", "ROSE": "RS", "AQUA": "AQ"}
ALIAS = {"PK": "RS", "PINK": "RS", "GY": "SL", "GREY": "SL", "GRAY": "SL", "TQ": "AQ", "TURQUOISE": "AQ"}
CO = "KLC"


def colour_no(tok):
    """TIA-598 position 1..24 of a colour token (stripe suffix = +12), a plain number, or None."""
    t = (tok or "").strip().upper()
    if not t:
        return None
    stripe = False
    for suf in ("/S", "-S", "*", " STRIPE"):
        if t.endswith(suf):
            t, stripe = t[: -len(suf)].strip(), True
            break
    if t.startswith("R") and t[1:].isdigit():
        return int(t[1:])
    if t.isdigit():
        return int(t)
    t = FULL.get(t, ALIAS.get(t, t))
    if t in COL:
        return COL.index(t) + 1 + (12 if stripe else 0)
    return None


def colour_name(n):
    base = COL[(n - 1) % 12]
    return base + ("/S" if n > 12 else "")


def read_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        lines = f.read().splitlines()
    # skip comment lines but keep line numbers
    data = [(i + 1, ln) for i, ln in enumerate(lines) if ln.strip() and not ln.lstrip().startswith("#")]
    if not data:
        return rows
    hdr = next(csv.reader([data[0][1]]))
    hdr = [h.strip() for h in hdr]
    for lineno, ln in data[1:]:
        vals = next(csv.reader([ln]))
        rows.append((lineno, dict(zip(hdr, [v.strip() for v in vals]))))
    return rows


class Net:
    def __init__(self):
        self.models, self.closures, self.cables, self.splitters = {}, {}, {}, {}
        self.splices = {}          # (closure, tray, slot) -> splice dict
        self.olt = {}              # (cable, n) -> port
        self.customers = {}        # account -> dict
        self.notes = {}
        self.refused = []          # (file, line, reason)
        self.history = []          # merged ops (for tray-move rebasing)

    # ---------------- loading ----------------
    def load(self, folder):
        rel = os.path.basename(folder.rstrip("/"))
        p = lambda n: os.path.join(folder, n)
        if os.path.exists(p("closure_models.csv")):
            for _, r in read_csv(p("closure_models.csv")):
                self.models[r["model"]] = {"trays": int(r["trays"]), "slots": int(r["slots_per_tray"]),
                                           "tray_type": r.get("tray_type", "single") or "single"}
        if os.path.exists(p("closures.csv")):
            for _, r in read_csv(p("closures.csv")):
                m = self.models.get(r["model"], {"trays": 0, "slots": 0})
                self.closures[r["closure"]] = {"id": r["closure"], "model": r["model"], "kind": r.get("kind", ""),
                                               "lat": float(r["lat"]), "lon": float(r["lon"]),
                                               "trays": m["trays"], "slots": m["slots"],
                                               "location": r.get("location", "")}
        for fn in ("cables.csv", "ribbon_cables.csv"):
            if os.path.exists(p(fn)):
                for _, r in read_csv(p(fn)):
                    ribbon = "ribbons" in r
                    units = int(r.get("ribbons") or r.get("tubes") or 0)
                    per = int(r.get("fibres_per_ribbon") or r.get("fibres_per_tube") or 0)
                    self.cables[r["cable"]] = {"id": r["cable"], "kind": r["kind"], "fibres": int(r["fibres"]),
                                               "units": units, "per": per, "ribbon": ribbon,
                                               "a": r["from"], "b": r["to"], "len": float(r["length_m"])}
        if os.path.exists(p("splitters.csv")):
            for _, r in read_csv(p("splitters.csv")):
                n = int(r["ratio"].split("x")[1])
                self.splitters[r["splitter"]] = {"id": r["splitter"], "closure": r["closure"], "n": n,
                                                 "ratio": r["ratio"]}
        if os.path.exists(p("olt_ports.csv")):
            for _, r in read_csv(p("olt_ports.csv")):
                self.olt[(r["cable"], int(r["fibre"]))] = r["port"]
        if os.path.exists(p("customers.csv")):
            for _, r in read_csv(p("customers.csv")):
                self.customers[r["account"]] = dict(r)
        if os.path.exists(p("splices.csv")):
            for lineno, r in read_csv(p("splices.csv")):
                self.add_splice_row(r, (rel + "/splices.csv", lineno))

    def parse_side(self, cab, tube, fib, single=True):
        """-> (list of ends, error). End = ('C', cable, n) or ('S', splitter, port)."""
        cab = cab.strip()
        if cab in self.splitters:
            f = fib.strip().upper()
            if f == "IN":
                return [("S", cab, 0)], None
            if f.isdigit() and 1 <= int(f) <= self.splitters[cab]["n"]:
                return [("S", cab, int(f))], None
            return None, "no such splitter port %s on %s" % (fib, cab)
        if cab not in self.cables:
            return None, "unknown cable %s" % cab
        c = self.cables[cab]
        if c["units"] == 0:  # drop
            pos = colour_no(fib)
            if pos is None:
                return None, "bad colour %r" % fib
            if pos > c["fibres"]:
                return None, "no fibre %s in %s" % (fib, cab)
            return [("C", cab, pos)], None
        unit = colour_no(tube)
        if unit is None:
            return None, "bad colour %r" % tube
        if unit > c["units"]:
            return None, "no %s %s in %s (%d %s)" % ("ribbon" if c["ribbon"] else "tube", tube, cab, c["units"],
                                                    "ribbons" if c["ribbon"] else "tubes")
        f = fib.strip().upper()
        if f == "ALL":
            poss = list(range(1, c["per"] + 1))
        elif re.fullmatch(r"\d+\s*-\s*\d+", f):
            a, b = [int(x) for x in f.split("-")]
            poss = list(range(a, b + 1))
        else:
            pos = colour_no(fib)
            if pos is None:
                return None, "bad colour %r" % fib
            poss = [pos]
        for pos in poss:
            if pos < 1 or pos > c["per"]:
                return None, "no fibre %s in %s %s" % (fib, "ribbon" if c["ribbon"] else "tube", tube)
        return [("C", cab, (unit - 1) * c["per"] + pos) for pos in poss], None

    def add_splice_row(self, r, src):
        a, ea = self.parse_side(r["a_cable"], r.get("a_tube", ""), r["a_fibre"])
        b, eb = self.parse_side(r["b_cable"], r.get("b_tube", ""), r["b_fibre"])
        err = ea or eb
        if not err and len(a) != len(b):
            err = "fibre counts differ (%d vs %d)" % (len(a), len(b))
        if err:
            self.refused.append((src[0], src[1], err))
            return None
        loss = r.get("loss_db", "").strip()
        sp = {"closure": r["closure"], "tray": int(r["tray"]), "slot": int(r["slot"]), "a": a, "b": b,
              "method": (r.get("method") or "fusion").strip().lower(), "loss": float(loss) if loss else None,
              "src": src}
        key = (sp["closure"], sp["tray"], sp["slot"])
        if key in self.splices:
            sp["dup_slot"] = True
            key = key + (src[1],)
        self.splices[key] = sp
        self._gen = getattr(self, "_gen", 0) + 1
        return sp

    # ---------------- validation ----------------
    def ends_at(self):
        """(closure, end) -> list of splice keys (cached until the splices change)"""
        sig = (id(self.splices), len(self.splices), getattr(self, "_gen", 0))
        if getattr(self, "_idx_sig", None) == sig:
            return self._idx
        idx = {}
        for k, sp in self.splices.items():
            for e in sp["a"] + sp["b"]:
                idx.setdefault((sp["closure"], e), []).append(k)
        self._idx_sig, self._idx = sig, idx
        return idx

    def validate(self):
        out = []
        for cid, c in sorted(self.cables.items()):
            if c["units"] and c["units"] * c["per"] != c["fibres"]:
                out.append(("COUNT_MISMATCH", cid, "%s says %d fibres but %d x %d" % (cid, c["fibres"], c["units"], c["per"])))
        for k, sp in sorted(self.splices.items(), key=lambda kv: str(kv[0])):
            cl = self.closures.get(sp["closure"])
            if cl is None:
                out.append(("UNKNOWN_CLOSURE", sp["closure"], str(k)))
                continue
            for e in sp["a"] + sp["b"]:
                if e[0] == "C":
                    c = self.cables[e[1]]
                    if sp["closure"] not in (c["a"], c["b"]):
                        out.append(("CABLE_NOT_AT_CLOSURE", sp["closure"], "%s does not enter %s" % (e[1], sp["closure"])))
                        break
                elif self.splitters[e[1]]["closure"] != sp["closure"]:
                    out.append(("SPLITTER_ELSEWHERE", sp["closure"], e[1]))
            if sp["tray"] > cl["trays"]:
                out.append(("NO_SUCH_TRAY", sp["closure"], "tray %d of %d" % (sp["tray"], cl["trays"])))
            elif sp["slot"] > cl["slots"]:
                out.append(("TRAY_OVER", sp["closure"], "tray %d slot %d of %d" % (sp["tray"], sp["slot"], cl["slots"])))
            if sp.get("dup_slot"):
                out.append(("SLOT_TWICE", sp["closure"], "tray %d slot %d" % (sp["tray"], sp["slot"])))
        seen = set()
        for (cl, e), ks in sorted(self.ends_at().items(), key=lambda kv: str(kv[0])):
            if len(ks) > 1 and (cl, e) not in seen:
                seen.add((cl, e))
                out.append(("END_TWICE", cl, "%s %s used in %d splices" % (e[1], e[2], len(ks))))
        return out

    # ---------------- trace ----------------
    def other_end(self, cab, at):
        c = self.cables[cab]
        return c["b"] if at == c["a"] else c["a"]

    def partner(self, idx, closure, end):
        ks = idx.get((closure, end), [])
        if len(ks) != 1:
            return None, None
        sp = self.splices[ks[0]]
        if end in sp["a"]:
            return sp["b"][sp["a"].index(end)], sp
        return sp["a"][sp["b"].index(end)], sp

    def trace_up(self, account):
        cu = self.customers[account]
        drop, at = cu["drop"], cu["closure"]
        idx = self.ends_at()
        path = {"closures": [], "splices": [], "metres": self.cables[drop]["len"], "splitters": [], "cables": [drop]}
        end = ("C", drop, 1)
        while True:
            path["closures"].append(at)
            p, sp = self.partner(idx, at, end)
            if p is None:
                return dict(path, ok=False, stop=at, stop_end=end)
            path["splices"].append(sp)
            if p[0] == "S":
                spl = self.splitters[p[1]]
                path["splitters"].append(spl["ratio"])
                end = ("S", p[1], 0)
                p2, sp2 = self.partner(idx, at, end)
                if p2 is None:
                    return dict(path, ok=False, stop=at, stop_end=end)
                path["splices"].append(sp2)
                p = p2
            cab, n = p[1], p[2]
            path["cables"].append(cab)
            path["metres"] += self.cables[cab]["len"]
            nxt = self.other_end(cab, at)
            if nxt == CO:
                port = self.olt.get((cab, n))
                return dict(path, ok=port is not None, port=port, co_fibre=(cab, n))
            at, end = nxt, ("C", cab, n)

    def trace_down(self, cab, n):
        """accounts reached from the CO end of (cab, n)"""
        idx = self.ends_at()
        drops = {c["drop"]: a for a, c in self.customers.items()}
        out, stack = [], [(self.other_end(cab, CO), ("C", cab, n))]
        while stack:
            at, end = stack.pop()
            p, sp = self.partner(idx, at, end)
            if p is None:
                continue
            if p[0] == "S":
                for k in range(1, self.splitters[p[1]]["n"] + 1):
                    stack.append((at, ("S", p[1], k)))
                continue
            if p[1] in drops and self.customers[drops[p[1]]]["closure"] == at:
                out.append(drops[p[1]])
                continue
            stack.append((self.other_end(p[1], at), ("C", p[1], p[2])))
        return sorted(out)

    def connected_accounts(self):
        idx = self.ends_at()
        return sorted(a for a, c in self.customers.items() if (c["closure"], ("C", c["drop"], 1)) in idx)

    def dead_accounts(self):
        return [a for a in self.connected_accounts() if not self.trace_up(a)["ok"]]

    # ---------------- edits / merge ----------------
    def apply_op(self, op):
        """op: dict from a work-order row. Returns error text or None (no invariant checking here)."""
        self._gen = getattr(self, "_gen", 0) + 1
        k = op["op"]
        cl = op["closure"]
        if k == "splice":
            a, ea = self.parse_side(op["a_cable"], op.get("a_tube", ""), op["a_fibre"])
            b, eb = self.parse_side(op["b_cable"], op.get("b_tube", ""), op["b_fibre"])
            if ea or eb:
                return ea or eb
            key = (cl, int(op["tray"]), int(op["slot"]))
            if key in self.splices:
                return "slot taken"
            loss = (op.get("loss_db") or "").strip()
            self.splices[key] = {"closure": cl, "tray": key[1], "slot": key[2], "a": a, "b": b,
                                 "method": (op.get("method") or "fusion").lower() or "fusion",
                                 "loss": float(loss) if loss else None, "src": ("wo", 0)}
        elif k == "cut":
            key = (cl, int(op["tray"]), int(op["slot"]))
            if key not in self.splices:
                return "nothing to cut"
            del self.splices[key]
        elif k == "move_tray":
            t, u = int(op["tray"]), int(op["to_tray"])
            for key in [x for x in self.splices if x[0] == cl and x[1] == t]:
                sp = self.splices.pop(key)
                sp["tray"] = u
                self.splices[(cl, u, key[2])] = sp
        elif k == "note":
            self.notes.setdefault(cl, []).append(op.get("note", ""))
        return None

    def invariant_problems(self):
        probs = set()
        for f in self.validate():
            if f[0] in ("END_TWICE", "NO_SUCH_TRAY", "TRAY_OVER", "SLOT_TWICE", "CABLE_NOT_AT_CLOSURE"):
                probs.add(f)
        for a in self.dead_accounts():
            probs.add(("DEAD_CIRCUIT", self.customers[a]["closure"], a))
        return probs


def read_wo(path):
    return [dict(r, _line=ln) for ln, r in read_csv(path)]


def merge(office, base, ops, semantic=True):
    """Three-way merge of one changeset (ops made on a copy of `base`) into `office`, op by op.
    semantic=False: record level only (s5): an op conflicts when the office changed the same tray/slot since the copy.
    semantic=True (s6): also hold an op that breaks a network invariant the office did not already break; ops on a
    tray the office moved since the copy follow the move.
    Returns (new_office, applied [(closure, op)], held [(closure, op, reason)])."""
    applied, held = [], []
    cur = office
    for op0 in ops:
        op = dict(op0)
        cl = op["closure"]
        if semantic:
            for h in cur.history:
                if h["op"] == "move_tray" and h["closure"] == cl and op.get("tray") not in (None, "") \
                        and int(op["tray"]) == int(h["tray"]):
                    op["tray"] = h["to_tray"]
        reason = None
        if op["op"] in ("splice", "cut"):
            key = (cl, int(op["tray"]), int(op["slot"]))
            bkey = (cl, int(op0["tray"]), int(op0["slot"]))
            cs, bs = cur.splices.get(key), base.splices.get(bkey)
            if op["op"] == "splice":
                a, _ = cur.parse_side(op["a_cable"], op.get("a_tube", ""), op["a_fibre"])
                b, _ = cur.parse_side(op["b_cable"], op.get("b_tube", ""), op["b_fibre"])
                if cs and cs["a"] == a and cs["b"] == b:
                    applied.append((cl, op))          # the same change is already in the office
                    continue
            sig = lambda x: (x["a"], x["b"]) if x else None
            if sig(cs) != sig(bs):
                reason = "tray %s slot %s changed in the office since the copy" % (key[1], key[2])
        trial = copy.deepcopy(cur)
        before = trial.invariant_problems() if semantic else set()
        if reason is None:
            reason = trial.apply_op(op)
        if reason is None and semantic:
            new = trial.invariant_problems() - before
            if new:
                reason = "; ".join(sorted("%s %s %s" % x for x in new))
        if reason:
            held.append((cl, op, reason))
        else:
            trial.history.append(op)
            cur = trial
            applied.append((cl, op))
    return cur, applied, held


def load(*folders):
    n = Net()
    for f in folders:
        n.load(f)
    return n


def loss_budget(net, path, rules):
    km = path["metres"] / 1000.0
    out = {}
    for lam in ("1310", "1490"):
        tot = km * rules["fibre_db_per_km." + lam]
        for sp in path["splices"]:
            dflt = rules["mass_fusion_splice_db"] if sp["method"] == "mass" else rules["fusion_splice_db"]
            tot += sp["loss"] if (sp["loss"] is not None and sp["loss"] >= 0) else dflt
        for r in path["splitters"]:
            tot += rules["splitter_db." + r]
        tot += rules["connector_db"] * rules["connectors_per_circuit"]
        out[lam] = round(tot, 3)
    out["margin"] = round(rules["budget_db"] - max(out["1310"], out["1490"]), 3)
    out["flag"] = out["margin"] < rules["min_margin_db"]
    return out


def read_rules(path):
    rules = {}
    for ln in open(path, encoding="utf-8"):
        ln = ln.split("#")[0].strip()
        if "=" in ln:
            k, v = ln.split("=", 1)
            rules[k.strip()] = float(v.split()[0])
    return rules
