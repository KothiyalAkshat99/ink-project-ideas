"""Reference restricted-fund allocator (Decimal; independent of the tool). Rules as stated in the asks:

- GL amount of a row = Debit - Credit (USD, 2 decimals). Dates in the export are dd/MM/yyyy.
- an allocation (gl row, award, line, percent) is refused when: the row's date is outside the award period
  (inclusive) -> the award's period clause; the account's category is not the line's category or not allowed by the
  award -> the award's allowable clause; (from s8) a Bill / Spend Money row has no receipt -> 'receipt'.
- split rows (several plan rows for one GL row): each share = amount x percent / 100 rounded DOWN to the cent, then
  the leftover cents go one at a time to the shares with the largest discarded remainders (ties: plan order).
  Shares of one GL row may not add up to more than 100 %.
- indirect per allocation = direct x rate if the line's category is in the award's base, rounded half away from zero
  to the cent; it is charged to the IDC line with the same status.
- status: direct strictly above the award's approval threshold -> draft until approved; otherwise approved.
- balances per line: budget, opening (spent to 30 Jun 2026), approved, draft, remaining = budget - opening - approved - draft
  (drafts are committed money; the funder report counts approved only).
"""
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
import datetime

C2 = D("0.01")


def d(s):
    return D(str(s)).quantize(C2)


def date_of(s):
    dd, mm, yy = s.split("/")
    return datetime.date(int(yy), int(mm), int(dd))


def split(amount, pcts):
    raw = [amount * D(str(p)) / D(100) for p in pcts]
    down = [r.quantize(C2, rounding=ROUND_DOWN) if r >= 0 else -((-r).quantize(C2, rounding=ROUND_DOWN)) for r in raw]
    target = (amount * sum(D(str(p)) for p in pcts) / D(100)).quantize(C2, rounding=ROUND_HALF_UP)
    left = int(((target - sum(down)) / C2).to_integral_value())
    order = sorted(range(len(raw)), key=lambda i: (-(abs(raw[i] - down[i])), i))
    step = C2 if left >= 0 else -C2
    for k in range(abs(left)):
        down[order[k % len(order)]] += step
    return down


class Ledger:
    def __init__(self, awards, accounts, gl, opening, receipts=None, receipt_rule=False):
        self.aw = awards
        self.acc = accounts
        self.gl = gl
        self.opening = opening
        self.receipts = receipts or set()
        self.receipt_rule = receipt_rule
        self.allocs = []
        self.refused = []

    def line(self, award, code):
        return next((l for l in self.aw[award]["budget_lines"] if l["line"] == code), None)

    def check(self, row, award, code):
        a = self.aw[award]
        reasons = []
        dt = date_of(row["Date"])
        if not (a["period"]["start"] <= dt <= a["period"]["end"]):
            reasons.append(a["period_clause"])
        ln = self.line(award, code)
        cat = self.acc[row["AccountCode"]][1]
        if ln is None or ln["category"] != cat or row["AccountCode"] not in ln["accounts"]:
            reasons.append(a["allowable_clause"])
        if self.receipt_rule and row["Source"] in ("Bill", "Spend Money") and row["JournalNumber"] not in self.receipts:
            reasons.append("receipt")
        return reasons

    def apply(self, plan):
        groups = {}
        for p in plan:
            groups.setdefault(p["gl_journal"], []).append(p)
        for j, ps in groups.items():
            row = self.gl[j]
            amt = d(row["Debit"] or 0) - d(row["Credit"] or 0)
            if sum(D(str(p["percent"])) for p in ps) > 100:
                for p in ps:
                    self.refused.append((j, p["award"], p["line"], "over 100%"))
                continue
            shares = split(amt, [p["percent"] for p in ps])
            for p, sh in zip(ps, shares):
                why = self.check(row, p["award"], p["line"])
                if why:
                    self.refused.append((j, p["award"], p["line"], ",".join(why)))
                    continue
                self.add(j, p["award"], p["line"], sh, row)

    def add(self, j, award, code, direct, row, corrects=None, status=None):
        a = self.aw[award]
        ln = self.line(award, code)
        base_ok = ln["category"] not in a["indirect"]["exclude_categories"]
        if a["indirect"]["base"] == "SALARIES":
            base_ok = ln["category"] == "personnel"
        idc = (direct * D(str(a["indirect"]["rate"]))).quantize(C2, rounding=ROUND_HALF_UP) if base_ok else D("0.00")
        st = status or ("draft" if direct > d(a["approval"]["threshold"]) else "approved")
        al = {"id": "ALC-%04d" % (len(self.allocs) + 1), "gl": j, "award": award, "line": code, "direct": direct, "idc": idc,
              "status": st, "date": row["Date"], "account": row["AccountCode"], "corrects": corrects}
        self.allocs.append(al)
        return al

    def approve(self, pairs):
        n = 0
        for al in self.allocs:
            if (al["gl"], al["award"]) in pairs and al["status"] == "draft":
                al["status"] = "approved"
                n += 1
        return n

    def balances(self, award, exclude=lambda al: False):
        out = {}
        for ln in self.aw[award]["budget_lines"]:
            out[ln["line"]] = {"budget": d(ln["budget"]), "opening": d(self.opening.get((award, ln["line"]), 0)),
                               "approved": D("0.00"), "draft": D("0.00")}
        for al in self.allocs:
            if al["award"] != award or exclude(al):
                continue
            out[al["line"]][al["status"]] += al["direct"]
            out["IDC"][al["status"]] += al["idc"]
        for v in out.values():
            v["remaining"] = v["budget"] - v["opening"] - v["approved"] - v["draft"]
        return out
