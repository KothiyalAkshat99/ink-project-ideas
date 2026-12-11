#!/usr/bin/env python3
"""Generate Annika's logic/ folder (student proofs, notation sheet, rule summary, course plan, Moodle downloads)
and the truth the hidden checks use. Stdlib only; deterministic for a given --seed.

Usage: python3 -I gen/fitchgen.py --seed 1517 --out samples --truth truth --check-inputs check_inputs

Rule names follow the open textbook "forall x: Calgary" (P.D. Magnus, Tim Button, Robert Trueman, Richard Zach;
CC BY 4.0). The notation sheet and rule summary are written in our own words. All students are invented.
"""
import argparse, csv, io, json, os, random, sys, zipfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitchref as F  # noqa: E402

ZIP_DT = (2026, 3, 2, 9, 14, 0)

# ------------------------------------------------------------------ proofs as data
# each proof: list of (depth, formula, justification); a bar follows PR blocks and every AS automatically
PROBLEMS = {
    "2.1": (["A → B", "B → C"], "A → C"),
    "2.2": (["A ∧ B"], "B ∧ A"),
    "2.3": (["A → (B ∧ C)", "¬C"], "¬A"),
    "2.4": (["A ∨ B", "A → C", "B → C"], "C"),
    "2.5": (["¬(A ∨ B)"], "¬A"),
    "2.6": (["A ↔ B", "¬B"], "¬A"),
    "2.7": (["(A ∧ B) → C"], "A → (B → C)"),
    "2.8": (["¬¬A"], "A"),
    "2.9": (["A ∧ ¬A"], "B"),
    "3.1": (["A → B"], "¬B → ¬A"),
    "3.2": (["A ∨ B", "¬A"], "B"),
    "3.3": (["A → B", "A → C"], "A → (B ∧ C)"),
    "3.4": (["(A ∨ B) → C"], "A → C"),
    "3.5": (["A ↔ B"], "B ↔ A"),
    "4.1": (["A → B", "¬B"], "¬A"),
    "4.2": (["A ∨ B", "¬A"], "B"),
    "4.3": (["¬(A ∧ B)", "A"], "¬B"),
    "4.4": ([], "A ∨ ¬A"),
    "4.5": (["¬¬(A → B)", "A"], "B"),
    "4.6": (["¬(A ∨ B)"], "¬A ∧ ¬B"),
    "5.1": (["(A → B) ∧ (B → C)", "A"], "C"),
    "5.2": (["A ∨ (B ∧ C)"], "A ∨ B"),
    "5.3": (["¬A ∨ B", "A"], "B"),
    "5.4": (["A → B", "¬A → B"], "B"),
    "6.1": (["∀x(Fx → Gx)", "Fa"], "Ga"),
    "6.2": (["∀x(Fx → Gx)", "∀xFx"], "∀xGx"),
    "6.3": (["∃xFx", "∀x(Fx → Gx)"], "∃xGx"),
    "6.4": (["Fa", "a = b"], "Fb"),
    "6.5": (["∀xRxx"], "∃yRay"),
    "6.6": (["∀x(Fx ∧ Gx)"], "∀xFx"),
    "6.7": (["∃x(Fx ∧ Gx)"], "∃xFx"),
    "6.8": (["Fa"], "∀xFx"),
    "6.9": (["∃xFx"], "Fa"),
    "7.1": (["(A ∧ B) ∨ (A ∧ C)"], "A ∧ (B ∨ C)"),
    "7.2": (["A → (B → C)"], "(A ∧ B) → C"),
    "7.3": (["¬A → ¬B", "B"], "A"),
    "7.4": (["A ↔ B", "B ↔ C"], "A ↔ C"),
    "7.5": (["∀x(Fx → Gx)", "∃x¬Gx"], "∃x¬Fx"),
}

GOOD = {
    "2.1": [(0, "A → B", "PR"), (0, "B → C", "PR"), (1, "A", "AS"), (1, "B", "→E 1, 3"), (1, "C", "→E 2, 4"),
            (0, "A → C", "→I 3–5")],
    "2.2": [(0, "A ∧ B", "PR"), (0, "A", "∧E 1"), (0, "B", "∧E 1"), (0, "B ∧ A", "∧I 3, 2")],
    "2.3": [(0, "A → (B ∧ C)", "PR"), (0, "¬C", "PR"), (1, "A", "AS"), (1, "B ∧ C", "→E 1, 3"), (1, "C", "∧E 4"),
            (1, "⊥", "¬E 5, 2"), (0, "¬A", "¬I 3–6")],
    "2.4": [(0, "A ∨ B", "PR"), (0, "A → C", "PR"), (0, "B → C", "PR"), (1, "A", "AS"), (1, "C", "→E 2, 4"),
            (1, "B", "AS"), (1, "C", "→E 3, 6"), (0, "C", "∨E 1, 4–5, 6–7")],
    "2.5": [(0, "¬(A ∨ B)", "PR"), (1, "A", "AS"), (1, "A ∨ B", "∨I 2"), (1, "⊥", "¬E 3, 1"), (0, "¬A", "¬I 2–4")],
    "2.6": [(0, "A ↔ B", "PR"), (0, "¬B", "PR"), (1, "A", "AS"), (1, "B", "↔E 1, 3"), (1, "⊥", "¬E 4, 2"),
            (0, "¬A", "¬I 3–5")],
    "2.7": [(0, "(A ∧ B) → C", "PR"), (1, "A", "AS"), (2, "B", "AS"), (2, "A ∧ B", "∧I 2, 3"), (2, "C", "→E 1, 4"),
            (1, "B → C", "→I 3–5"), (0, "A → (B → C)", "→I 2–6")],
    "2.8": [(0, "¬¬A", "PR"), (1, "¬A", "AS"), (1, "⊥", "¬E 2, 1"), (0, "A", "IP 2–3")],
    "2.9": [(0, "A ∧ ¬A", "PR"), (0, "A", "∧E 1"), (0, "¬A", "∧E 1"), (0, "⊥", "¬E 2, 3"), (0, "B", "X 4")],
    "3.1": [(0, "A → B", "PR"), (1, "¬B", "AS"), (2, "A", "AS"), (2, "B", "→E 1, 3"), (2, "⊥", "¬E 4, 2"),
            (1, "¬A", "¬I 3–5"), (0, "¬B → ¬A", "→I 2–6")],
    "3.2": [(0, "A ∨ B", "PR"), (0, "¬A", "PR"), (1, "A", "AS"), (1, "⊥", "¬E 3, 2"), (1, "B", "X 4"),
            (1, "B", "AS"), (1, "B", "R 6"), (0, "B", "∨E 1, 3–5, 6–7")],
    "3.3": [(0, "A → B", "PR"), (0, "A → C", "PR"), (1, "A", "AS"), (1, "B", "→E 1, 3"), (1, "C", "→E 2, 3"),
            (1, "B ∧ C", "∧I 4, 5"), (0, "A → (B ∧ C)", "→I 3–6")],
    "3.4": [(0, "(A ∨ B) → C", "PR"), (1, "A", "AS"), (1, "A ∨ B", "∨I 2"), (1, "C", "→E 1, 3"), (0, "A → C", "→I 2–4")],
    "3.5": [(0, "A ↔ B", "PR"), (1, "B", "AS"), (1, "A", "↔E 1, 2"), (1, "A", "AS"), (1, "B", "↔E 1, 4"),
            (0, "B ↔ A", "↔I 2–3, 4–5")],
    "4.1": [(0, "A → B", "PR"), (0, "¬B", "PR"), (0, "¬A", "MT 1, 2")],
    "4.2": [(0, "A ∨ B", "PR"), (0, "¬A", "PR"), (0, "B", "DS 1, 2")],
    "4.3": [(0, "¬(A ∧ B)", "PR"), (0, "A", "PR"), (0, "¬A ∨ ¬B", "DeM 1"), (1, "¬A", "AS"), (1, "⊥", "¬E 2, 4"),
            (1, "¬B", "X 5"), (1, "¬B", "AS"), (1, "¬B", "R 7"), (0, "¬B", "∨E 3, 4–6, 7–8")],
    "4.4": [(1, "A", "AS"), (1, "A ∨ ¬A", "∨I 1"), (1, "¬A", "AS"), (1, "A ∨ ¬A", "∨I 3"), (0, "A ∨ ¬A", "LEM 1–2, 3–4")],
    "4.5": [(0, "¬¬(A → B)", "PR"), (0, "A", "PR"), (0, "A → B", "DNE 1"), (0, "B", "→E 3, 2")],
    "4.6": [(0, "¬(A ∨ B)", "PR"), (0, "¬A ∧ ¬B", "DeM 1")],
    "5.1": [(0, "(A → B) ∧ (B → C)", "PR"), (0, "A", "PR"), (0, "A → B", "∧E 1"), (0, "B → C", "∧E 1"),
            (0, "B", "→E 3, 2"), (0, "C", "→E 4, 5")],
    "5.2": [(0, "A ∨ (B ∧ C)", "PR"), (1, "A", "AS"), (1, "A ∨ B", "∨I 2"), (1, "B ∧ C", "AS"), (1, "B", "∧E 4"),
            (1, "A ∨ B", "∨I 5"), (0, "A ∨ B", "∨E 1, 2–3, 4–6")],
    "5.3": [(0, "¬A ∨ B", "PR"), (0, "A", "PR"), (1, "¬A", "AS"), (1, "⊥", "¬E 2, 3"), (0, "¬¬A", "¬I 3–4"),
            (0, "B", "DS 1, 5")],
    "5.4": [(0, "A → B", "PR"), (0, "¬A → B", "PR"), (1, "A", "AS"), (1, "B", "→E 1, 3"), (1, "¬A", "AS"),
            (1, "B", "→E 2, 5"), (0, "B", "LEM 3–4, 5–6")],
    "6.1": [(0, "∀x(Fx → Gx)", "PR"), (0, "Fa", "PR"), (0, "Fa → Ga", "∀E 1"), (0, "Ga", "→E 3, 2")],
    "6.2": [(0, "∀x(Fx → Gx)", "PR"), (0, "∀xFx", "PR"), (0, "Fa → Ga", "∀E 1"), (0, "Fa", "∀E 2"),
            (0, "Ga", "→E 3, 4"), (0, "∀xGx", "∀I 5")],
    "6.3": [(0, "∃xFx", "PR"), (0, "∀x(Fx → Gx)", "PR"), (1, "Fa", "AS"), (1, "Fa → Ga", "∀E 2"), (1, "Ga", "→E 4, 3"),
            (1, "∃xGx", "∃I 5"), (0, "∃xGx", "∃E 1, 3–6")],
    "6.4": [(0, "Fa", "PR"), (0, "a = b", "PR"), (0, "Fb", "=E 2, 1")],
    "6.5": [(0, "∀xRxx", "PR"), (0, "Raa", "∀E 1"), (0, "∃yRay", "∃I 2")],
    "6.6": [(0, "∀x(Fx ∧ Gx)", "PR"), (0, "Fa ∧ Ga", "∀E 1"), (0, "Fa", "∧E 2"), (0, "∀xFx", "∀I 3")],
    "6.7": [(0, "∃x(Fx ∧ Gx)", "PR"), (1, "Fb ∧ Gb", "AS"), (1, "Fb", "∧E 2"), (1, "∃xFx", "∃I 3"),
            (0, "∃xFx", "∃E 1, 2–4")],
    "7.1": [(0, "(A ∧ B) ∨ (A ∧ C)", "PR"), (1, "A ∧ B", "AS"), (1, "A", "∧E 2"), (1, "B", "∧E 2"),
            (1, "B ∨ C", "∨I 4"), (1, "A ∧ (B ∨ C)", "∧I 3, 5"), (1, "A ∧ C", "AS"), (1, "A", "∧E 7"),
            (1, "C", "∧E 7"), (1, "B ∨ C", "∨I 9"), (1, "A ∧ (B ∨ C)", "∧I 8, 10"),
            (0, "A ∧ (B ∨ C)", "∨E 1, 2–6, 7–11")],
    "7.2": [(0, "A → (B → C)", "PR"), (1, "A ∧ B", "AS"), (1, "A", "∧E 2"), (1, "B", "∧E 2"), (1, "B → C", "→E 1, 3"),
            (1, "C", "→E 5, 4"), (0, "(A ∧ B) → C", "→I 2–6")],
    "7.3": [(0, "¬A → ¬B", "PR"), (0, "B", "PR"), (1, "¬A", "AS"), (1, "¬B", "→E 1, 3"), (1, "⊥", "¬E 2, 4"),
            (0, "A", "IP 3–5")],
    "7.4": [(0, "A ↔ B", "PR"), (0, "B ↔ C", "PR"), (1, "A", "AS"), (1, "B", "↔E 1, 3"), (1, "C", "↔E 2, 4"),
            (1, "C", "AS"), (1, "B", "↔E 2, 6"), (1, "A", "↔E 1, 7"), (0, "A ↔ C", "↔I 3–5, 6–8")],
    "7.5": [(0, "∀x(Fx → Gx)", "PR"), (0, "∃x¬Gx", "PR"), (1, "¬Ga", "AS"), (1, "Fa → Ga", "∀E 1"),
            (1, "¬Fa", "MT 4, 3"), (1, "∃x¬Fx", "∃I 5"), (0, "∃x¬Fx", "∃E 2, 3–6")],
}

FIRST = ["Erik", "Sara", "Johan", "Maja", "Linnea", "Oskar", "Elin", "Viktor", "Alva", "Hugo", "Ebba", "Axel", "Wilma",
         "Filip", "Klara", "Isak", "Agnes", "Anton", "Saga", "Ludvig", "Nora", "Emil", "Tilda", "Arvid", "Matilda",
         "Theo", "Ines", "Leo", "Amira", "Noah", "Yasmin", "Kevin", "Mira", "Jonas", "Lova", "Adam", "Freja", "Samir",
         "Signe", "Elias", "Hanna", "Omar", "Stella", "Malte", "Edith", "Ali", "Vera", "Gustav", "Ronja", "Nils"]
LAST = ["Johansson", "Lindberg", "Nyström", "Holm", "Ekström", "Berg", "Sandberg", "Öberg", "Wallin", "Åkesson",
        "Lundqvist", "Hedlund", "Karimi", "Persson", "Engström", "Forsberg", "Danielsson", "Sjöberg", "Mohammadi",
        "Björk", "Nilsson", "Strand", "Falk", "Lindgren", "Axelsson", "Hassan", "Blom", "Söderberg", "Ali", "Nordin"]


def render(lines, problem=None, name=None, style=None, rng=None):
    """Proof lines -> student text. style keys: ascii, tabs, gap, numdot, nobar_space, crlf, bom, header, mp."""
    st = style or {}
    out = []
    if st.get("header", True) and problem:
        prem, concl = PROBLEMS[problem]
        out.append(f"Problem {problem}")
        if name:
            out.append(f"Name: {name}")
        if st.get("ascii"):
            prem, concl = [asciify(x, st) for x in prem], asciify(concl, st)
        out.append("Premises: " + ", ".join(prem) if prem else "Premises: (none)")
        out.append("Conclusion: " + concl)
        out.append("")
    width = max(len(f) + 2 * d for d, f, _ in lines) + 4
    prev_depth = 0
    for i, (d, f, j) in enumerate(lines, 1):
        ftxt, jtxt = f, j
        if st.get("ascii"):
            ftxt = asciify(ftxt, st)
            jtxt = asciify_rule(jtxt, st)
        if st.get("mp") and jtxt.startswith(("→E", "->E")):
            jtxt = "MP" + jtxt[2:] if jtxt.startswith("→E") else "MP" + jtxt[3:]
        if st.get("hyphen_ranges"):
            jtxt = jtxt.replace("–", "-")
        num = f"{i}." if st.get("numdot") else f"{i}"
        bars = ("|" * (d + 1)) if st.get("tight_bars") else ("| " * (d + 1)).rstrip()
        body = f"{num:<3} {bars} {ftxt}"
        if st.get("tabs"):
            body = body + "\t" + jtxt
        else:
            body = body.ljust(width + 6) + jtxt if not st.get("gap") else body + " " * st["gap"] + jtxt
        out.append(body.rstrip())
        nxt = lines[i][0] if i < len(lines) else None
        is_last_pr = j == "PR" and (i == len(lines) or lines[i][2] != "PR")
        if is_last_pr or j == "AS":
            out.append("    " + ("| " * d) + "|---")
        prev_depth = d
    text = "\n".join(out) + "\n"
    if st.get("crlf"):
        text = text.replace("\n", "\r\n")
    data = text.encode("cp1252") if st.get("cp1252") else text.encode("utf-8")
    if st.get("bom"):
        data = b"\xef\xbb\xbf" + data
    return data


def asciify(f, st):
    f = f.replace("↔", "<->").replace("→", "->" if not st.get("gt") else ">").replace("∧", "&" if not st.get("caret") else "^")
    f = f.replace("∨", "v").replace("⊥", "#")
    if not st.get("keep_not"):
        f = f.replace("¬", "~" if not st.get("minus") else "-")
    return f


def asciify_rule(j, st):
    head, _, rest = j.partition(" ")
    head = head.replace("↔", "<->").replace("→", "->").replace("∧", "&").replace("∨", "v").replace("¬", "~")
    if st.get("lower"):
        head = head.lower() if head not in ("PR", "AS") else head.lower()
    return (head + " " + rest.replace("–", "-")).strip()


def verdict_of(data, problem, allowed=None):
    text = F.decode(data)
    prem, concl = PROBLEMS[problem]
    prob = {"premises": [F.show(F.parse_formula(p)) for p in prem], "conclusion": F.show(F.parse_formula(concl))}
    return F.verdict(text, prob, allowed)


def summary(v):
    if v["parse_error"]:
        return {"valid": False, "first_bad": None, "kind": "parse", "msg": v["parse_error"]["msg"],
                "parse_file_line": v["parse_error"]["file_line"]}
    return {"valid": v["valid"], "first_bad": v["first_bad"], "kind": v["kind"], "msg": v["msg"],
            "bad_lines": v["bad_lines"], "subproofs": [f"{a}-{b}" for a, b in v["subproofs"]]}


def mutate(lines, idx, new):
    out = list(lines)
    out[idx - 1] = new
    return out


def allowed_for(week):
    a = list(F.BASIC)
    if week >= 5:
        a += F.DERIVED
    if week >= 8:
        a += F.FOL
    if week < 3:
        a = [r for r in a if r not in ("↔I", "↔E", "¬I", "¬E", "X", "IP")]
    return a + ["PR", "AS"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1517)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    out = Path(a.out) / "logic"
    tr = Path(a.truth)
    ci = Path(a.check_inputs)
    for p in (out, tr, ci):
        p.mkdir(parents=True, exist_ok=True)
    T = {}          # truth/checks.json
    rows = []       # truth/verdicts.csv: set,file,problem,week,valid,first_bad,kind

    def write(rel, data, base=out):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return p

    def record(setname, rel, data, problem, week=None, base=out, expect=None):
        v = verdict_of(data, problem, allowed_for(week) if week else None)
        s = summary(v)
        if expect is not None:
            got = (s["valid"], s["first_bad"], s["kind"])
            assert got == expect, (rel, got, expect, s)
        rows.append([setname, rel, problem, week or "", s["valid"], s["first_bad"] or "", s["kind"] or ""])
        T.setdefault("verdicts", {})[rel] = s
        return v

    for p, lines in GOOD.items():   # every model proof must check
        v = verdict_of(render(lines, p), p, None)
        assert v["valid"], (p, summary(v))

    names = [f"{f} {l}" for f in FIRST for l in LAST if f != l]
    rng.shuffle(names)
    used = iter(names)

    # ------------------------------------------------------------- notation sheet + rule summary (s1, s2)
    write("notation.txt", NOTATION)
    write("rules_ch15.txt", RULES)

    # ------------------------------------------------------------- s1: ps2 parse
    s1 = [("2.1", "ps2/2.1_erik_lindberg.txt", "Erik Lindberg", {}),
          ("2.3", "ps2/2.3_sara_holm.txt", "Sara Holm", {"gap": 6}),
          ("2.4", "ps2/2.4_johan_wallin.txt", "Johan Wallin", {}),
          ("2.7", "ps2/2.7_maja_ekstrom.txt", "Maja Ekström", {"tight_bars": True}),
          ("2.5", "ps2/2.5_linnea_berg.txt", "Linnea Berg", {})]
    for prob, rel, nm, st in s1:
        data = render(GOOD[prob], prob, nm, st)
        write(rel, data)
        record("ps2", rel, data, prob, 3, expect=(True, None, None))
    amb = list(GOOD["2.7"])
    amb[6] = (0, "A → B → C", "→I 2–6")
    data = render(amb, "2.7", "Oskar Sandberg")
    write("ps2/2.7_oskar_sandberg.txt", data)
    v = record("ps2", "ps2/2.7_oskar_sandberg.txt", data, "2.7")
    T["s1.ambiguous_file_line"] = v["parse_error"]["file_line"]
    T["s1.parse_2_7"] = {"subproofs": ["2-6", "3-5"], "depths": [0, 1, 2, 2, 2, 1, 0],
                         "line7": "A → (B → C)", "line1": "(A ∧ B) → C"}
    T["s1.parse_2_4"] = {"subproofs": ["4-5", "6-7"], "line8_cites": "1, 4–5, 6–7"}

    # ------------------------------------------------------------- s2: batch2, first bad line
    b2 = [
        ("2.1", "a", [(0, "A → B", "PR"), (0, "B → C", "PR"), (1, "A", "AS"), (1, "B", "→E 3, 1"), (1, "C", "→E 4, 2"),
                      (0, "A → C", "→I 3–5")], (True, None, None)),
        ("2.2", "b", GOOD["2.2"], (True, None, None)),
        ("2.3", "c", GOOD["2.3"], (True, None, None)),
        ("2.4", "d", mutate(GOOD["2.4"], 8, (0, "C", "∨E 1, 4–5")), (False, 8, "citation")),
        ("2.6", "e", mutate(GOOD["2.6"], 4, (1, "B", "→E 1, 3")), (False, 4, "rule")),
        ("2.5", "f", mutate(GOOD["2.5"], 3, (1, "A ∧ B", "∨I 2")), (False, 3, "rule")),
        ("2.1", "g", mutate(GOOD["2.1"], 6, (0, "C → A", "→I 3–5")), (False, 6, "rule")),
        ("2.8", "h", GOOD["2.8"], (True, None, None)),
        ("2.9", "i", GOOD["2.9"], (True, None, None)),
        ("2.7", "j", GOOD["2.7"][:6], (False, None, "open-subproof")),
        ("2.2", "k", GOOD["2.2"][:3], (False, None, "conclusion")),
        ("2.5", "l", [(0, "¬(A ∨ B)", "PR"), (1, "A", "AS"), (1, "B ∨ A", "∨I 2"), (1, "A ∨ B", "∨I 2"),
                      (1, "⊥", "¬E 1, 4"), (0, "¬A", "¬I 2–5")], (True, None, None)),
    ]
    T["s2"] = {}
    for prob, tag, lines, exp in b2:
        nm = next(used)
        rel = f"ps2_batch2/{prob}_{nm.split()[0].lower()}_{nm.split()[1].lower()}.txt".replace("ö", "o").replace(
            "å", "a").replace("ä", "a").replace("Ö", "O").replace("Å", "A")
        data = render(lines, prob, nm)
        write(rel, data)
        record("ps2_batch2", rel, data, prob, 3, expect=exp)
        T["s2"][tag] = rel
    # hidden variants (check-time only)
    hid = [
        ("2.6", "h_valid_reversed", [(0, "A ↔ B", "PR"), (0, "¬B", "PR"), (1, "A", "AS"), (1, "B", "↔E 3, 1"),
                                     (1, "⊥", "¬E 2, 4"), (0, "¬A", "¬I 3–5")], (True, None, None)),
        ("2.4", "h_valid_r", [(0, "A ∨ B", "PR"), (0, "A → C", "PR"), (0, "B → C", "PR"), (1, "B", "AS"),
                              (1, "C", "→E 3, 4"), (1, "A", "AS"), (1, "C", "→E 2, 6"), (1, "C", "R 7"),
                              (0, "C", "∨E 1, 6–8, 4–5")], (True, None, None)),
        ("2.3", "h_bad_and", mutate(GOOD["2.3"], 5, (1, "B", "∧E 3")), (False, 5, "rule")),
        ("2.9", "h_bad_x", mutate(GOOD["2.9"], 5, (0, "B", "X 3")), (False, 5, "rule")),
    ]
    T["s2_hidden"] = {}
    for prob, tag, lines, exp in hid:
        rel = f"hidden_ps2/{tag}.txt"
        data = render(lines, prob, next(used))
        write(rel, data, ci)
        record("hidden", "check_inputs/" + rel, data, prob, 3, expect=exp)
        T["s2_hidden"][tag] = "check_inputs/" + rel

    # ------------------------------------------------------------- s3: explain + deps
    write("ta_feedback_ps2.txt", TA_FEEDBACK)
    v = verdict_of(render(GOOD["2.7"], "2.7"), "2.7")
    pr = v["proof"]
    T["s3.deps_2_7"] = {str(n): F.depends(pr, n) for n in range(1, 8)}

    # ------------------------------------------------------------- s4: scope errors (ps3)
    sc = [
        ("3.3", "closed_line", GOOD["3.3"][:6] + [(0, "B ∧ C", "∧I 4, 5"), (0, "A → (B ∧ C)", "→I 3–6")], 7, "closed"),
        ("3.1", "closed_line2", mutate(GOOD["3.1"], 7, (0, "¬B → ¬A", "→I 2–6")) + [], None, None),
        ("3.2", "later_line", mutate(GOOD["3.2"], 4, (1, "⊥", "¬E 3, 5")), 4, "later"),
        ("3.4", "later_line2", mutate(GOOD["3.4"], 3, (1, "A ∨ B", "∨I 4")), 3, "later"),
        ("3.3", "self_cite", mutate(GOOD["3.3"], 6, (1, "B ∧ C", "∧I 4, 6")), 6, "itself"),
        ("3.5", "self_range", mutate(GOOD["3.5"], 6, (0, "B ↔ A", "↔I 2–3, 4–6")), 6, "itself"),
        ("3.1", "not_whole", mutate(GOOD["3.1"], 6, (1, "¬A", "¬I 3–4")), 6, "whole"),
        ("3.3", "not_whole2", mutate(GOOD["3.3"], 7, (0, "A → (B ∧ C)", "→I 4–6")), 7, "whole"),
        ("3.1", "inner_closed_range", GOOD["3.1"][:7] + [(0, "A → ⊥", "→I 3–5")], 8, "closed"),
        ("3.2", "closed_from_sibling", mutate(GOOD["3.2"], 7, (1, "B", "R 5")), 7, "closed"),
        ("3.4", "premise_late", [(0, "(A ∨ B) → C", "PR"), (1, "A", "AS"), (1, "A ∨ B", "∨I 2"), (1, "C", "→E 1, 3"),
                                 (0, "A → C", "→I 2–4"), (0, "B", "PR")], 6, "premise"),
        ("3.2", "closed_line3", GOOD["3.2"][:7] + [(0, "B", "R 7")], 8, "closed"),
        ("3.1", "later_line3", mutate(GOOD["3.1"], 4, (2, "B", "→E 1, 5")), 4, "later"),
    ]
    sc = [x for x in sc if x[3] is not None]
    T["s4"] = {}
    for prob, tag, lines, line, word in sc:
        nm = next(used)
        rel = f"ps3_scope/{prob}_{slug(nm)}.txt"
        data = render(lines, prob, nm)
        write(rel, data)
        v = record("ps3_scope", rel, data, prob, 3)
        s = summary(v)
        assert s["first_bad"] == line and not s["valid"], (rel, s)
        T["s4"][tag] = {"file": rel, "line": line, "word": word, "kind": s["kind"], "msg": s["msg"]}
    # hidden scope variants
    hs = [("3.3", "h_closed", GOOD["3.3"] + [(0, "B", "R 4")], 8),
          ("3.5", "h_later", mutate(GOOD["3.5"], 3, (1, "A", "↔E 1, 4")), 3)]
    T["s4_hidden"] = {}
    for prob, tag, lines, line in hs:
        rel = f"hidden_ps3/{tag}.txt"
        data = render(lines, prob, next(used))
        write(rel, data, ci)
        v = record("hidden", "check_inputs/" + rel, data, prob, 3)
        assert summary(v)["first_bad"] == line, (tag, summary(v))
        T["s4_hidden"][tag] = {"file": "check_inputs/" + rel, "line": line}

    # ------------------------------------------------------------- s5: weeks (ps4)
    write("course_plan.txt", COURSE_PLAN)
    T["s5"] = {}
    for prob in ("4.1", "4.2", "4.3", "4.4", "4.5", "4.6"):
        nm = next(used)
        rel = f"ps4/{prob}_{nm.split()[0].lower()}.txt"
        data = render(GOOD[prob], prob, nm)
        write(rel, data)
        v5 = record("ps4", rel, data, prob, 5, expect=(True, None, None))
        v3 = summary(verdict_of(data, prob, allowed_for(3)))
        T["s5"][prob] = {"file": rel, "week3_first_bad": v3["first_bad"], "week3_kind": v3["kind"]}
    bad_mt = [(0, "A → B", "PR"), (0, "¬A", "PR"), (0, "¬B", "MT 1, 2")]
    PROBLEMS["4.7"] = (["A → B", "¬A"], "¬B")
    data = render(bad_mt, "4.7", "Elias Nordin")
    write("ps4/4.7_elias.txt", data)
    record("ps4", "ps4/4.7_elias.txt", data, "4.7", 5, expect=(False, 3, "rule"))

    # ------------------------------------------------------------- s6: resubmissions
    T["s6"] = {}
    rs = []
    # fixed: v1 bad at 4, v2 valid with an extra line (numbers shift)
    v1 = mutate(GOOD["4.3"], 5, (1, "⊥", "¬E 2, 3"))
    rs.append(("4.3", "fixed", v1, GOOD["4.3"]))
    # fixed but a new error later
    v1 = mutate(GOOD["5.2"], 3, (1, "A ∧ B", "∨I 2"))
    v2 = mutate(GOOD["5.2"], 6, (1, "A ∨ B", "∨I 4"))
    rs.append(("5.2", "new_error_later", v1, v2))
    # fixed, but an earlier line broke
    v1 = mutate(GOOD["5.4"], 6, (1, "B", "→E 1, 5"))
    v2 = mutate(GOOD["5.4"], 4, (1, "B", "→E 2, 3"))
    rs.append(("5.4", "broke_earlier", v1, v2))
    # not fixed (same error, wording around it changed)
    v1 = mutate(GOOD["7.3"], 6, (0, "A", "¬I 3–5"))
    v2 = [(0, "¬A → ¬B", "PR"), (0, "B", "PR"), (1, "¬A", "AS"), (1, "¬B", "→E 1, 3"), (1, "B", "R 2"),
          (1, "⊥", "¬E 5, 4"), (0, "A", "¬I 3–6")]
    rs.append(("7.3", "not_fixed", v1, v2))
    # identical apart from spacing
    v1 = mutate(GOOD["7.2"], 6, (1, "C", "→E 5, 3"))
    rs.append(("7.2", "unchanged", v1, v1))
    # first attempt valid, second attempt broke it
    v2 = mutate(GOOD["7.4"], 8, (1, "A", "↔E 2, 7"))
    rs.append(("7.4", "made_worse", GOOD["7.4"], v2))
    for prob, tag, a1, a2 in rs:
        nm = next(used)
        stem = f"ps4_resub/{prob}_{nm.split()[0].lower()}"
        d1 = render(a1, prob, nm)
        d2 = render(a2, prob, nm, {"gap": 5} if tag == "unchanged" else {})
        write(stem + "_attempt1.txt", d1)
        write(stem + "_attempt2.txt", d2)
        s1v = summary(verdict_of(d1, prob, allowed_for(5)))
        s2v = summary(verdict_of(d2, prob, allowed_for(5)))
        T["s6"][tag] = {"a1": stem + "_attempt1.txt", "a2": stem + "_attempt2.txt", "first_bad_1": s1v["first_bad"],
                        "first_bad_2": s2v["first_bad"], "valid_1": s1v["valid"], "valid_2": s2v["valid"]}
    # sanity on the designed statuses
    S = T["s6"]
    assert S["fixed"]["valid_2"] and not S["fixed"]["valid_1"]
    assert S["new_error_later"]["first_bad_2"] > S["new_error_later"]["first_bad_1"]
    assert S["broke_earlier"]["first_bad_2"] < S["broke_earlier"]["first_bad_1"]
    assert S["not_fixed"]["first_bad_1"] == 6 and S["not_fixed"]["first_bad_2"] == 7
    assert S["made_worse"]["valid_1"] and not S["made_worse"]["valid_2"]
    assert S["unchanged"]["first_bad_1"] == S["unchanged"]["first_bad_2"] == 6

    # ------------------------------------------------------------- s7: first-order (ps6)
    T["s7"] = {}
    for prob in ("6.1", "6.2", "6.3", "6.4", "6.5", "6.6", "6.7"):
        nm = next(used)
        rel = f"ps6/{prob}_{nm.split()[0].lower()}.txt"
        data = render(GOOD[prob], prob, nm)
        write(rel, data)
        record("ps6", rel, data, prob, 8, expect=(True, None, None))
        T["s7"][prob] = rel
    fol_bad = [
        ("6.8", "forall_intro_premise", [(0, "Fa", "PR"), (0, "∀xFx", "∀I 1")], (False, 2, "fresh")),
        ("6.9", "exists_elim_conclusion", [(0, "∃xFx", "PR"), (1, "Fa", "AS"), (1, "Fa", "R 2"), (0, "Fa", "∃E 1, 2–3")],
         (False, 4, "fresh")),
        ("6.1", "forall_elim_mixed", [(0, "∀x(Fx → Gx)", "PR"), (0, "Fa", "PR"), (0, "Fa → Gb", "∀E 1"),
                                      (0, "Ga", "→E 3, 2")], (False, 3, "rule")),
        ("6.3", "exists_elim_name_in_premise", [(0, "∃xFx", "PR"), (0, "∀x(Fx → Gx)", "PR"), (0, "Ga", "PR"),
                                                (1, "Fa", "AS"), (1, "Fa → Ga", "∀E 2"), (1, "Ga", "→E 5, 4"),
                                                (1, "∃xGx", "∃I 6"), (0, "∃xGx", "∃E 1, 4–7")], None),
    ]
    PROBLEMS["6.3b"] = (["∃xFx", "∀x(Fx → Gx)", "Ga"], "∃xGx")
    T["s7_bad"] = {}
    for prob, tag, lines, exp in fol_bad:
        nm = next(used)
        if tag == "exists_elim_name_in_premise":
            prob = "6.3b"
            exp = (False, 8, "fresh")
        rel = f"ps6/{prob.replace('b', '')}_{slug(nm)}.txt"
        data = render(lines, prob, nm)
        write(rel, data)
        record("ps6", rel, data, prob, 8, expect=exp)
        T["s7_bad"][tag] = {"file": rel, "line": exp[1], "kind": exp[2]}
    # hidden FOL
    hf = [("7.5", "h_fol_valid", GOOD["7.5"], (True, None, None)),
          ("6.2", "h_fol_bad", mutate(GOOD["6.2"], 6, (0, "∀xGx", "∀I 3")), (False, 6, "rule"))]
    T["s7_hidden"] = {}
    for prob, tag, lines, exp in hf:
        rel = f"hidden_ps6/{tag}.txt"
        data = render(lines, prob, next(used))
        write(rel, data, ci)
        record("hidden", "check_inputs/" + rel, data, prob, 8, expect=exp)
        T["s7_hidden"][tag] = "check_inputs/" + rel

    # ------------------------------------------------------------- s8: messy input
    messy = [
        ("2.3", "ascii_arrows", {"ascii": True}),
        ("2.4", "gt_and_mp", {"ascii": True, "gt": True, "mp": True}),
        ("2.6", "tabs_crlf", {"tabs": True, "crlf": True}),
        ("3.1", "bom_numdot", {"bom": True, "numdot": True}),
        ("3.5", "lowercase_rules", {"ascii": True, "lower": True}),
        ("2.9", "caret_minus", {"ascii": True, "caret": True, "minus": True}),
        ("3.2", "notepad_ansi", {"ascii": True, "keep_not": True, "cp1252": True, "crlf": True}),
        ("2.7", "tight_bars_tabs", {"tight_bars": True, "tabs": True}),
    ]
    T["s8"] = {}
    for prob, tag, st in messy:
        nm = next(used)
        rel = f"ps5_messy/{prob}_{nm.split()[0].lower()}.txt"
        data = render(GOOD[prob], prob, nm, st)
        write(rel, data)
        record("ps5_messy", rel, data, prob, 5, expect=(True, None, None))
        T["s8"][tag] = rel
    bad_messy = mutate(GOOD["2.1"], 5, (1, "C", "→E 1, 4"))
    data = render(bad_messy, "2.1", "Freja Falk", {"ascii": True, "crlf": True})
    write("ps5_messy/2.1_freja.txt", data)
    record("ps5_messy", "ps5_messy/2.1_freja.txt", data, "2.1", 5, expect=(False, 5, "rule"))
    T["s8"]["bad_ascii"] = "ps5_messy/2.1_freja.txt"
    T["s8_symbols"] = {"2.3_line1": "A → (B ∧ C)", "2.4_line1": "A ∨ B", "2.9_line1": "A ∧ ¬A"}

    # ------------------------------------------------------------- s9: Moodle batch (ps5, week 6)
    write("moodle/problems_ps5.txt", PROBLEMS_PS5)
    z, ws, grades = moodle_batch(rng, used, ["5.1", "5.2", "5.3", "5.4"], {"5.1": 2, "5.2": 2, "5.3": 3, "5.4": 3},
                                 n=32, week=6, assignment="PS5", id0=1184200)
    write("moodle/PHIL1-VT26-Problem set 5-submissions.zip", z)
    write("moodle/Grades-PHIL1-VT26-Problem set 5.csv", ws)
    T["s9"] = grades
    R = grades["rows"]
    pick = lambda cond: next(r for r in R if cond(r))
    T["s9_picks"] = {
        "full": pick(lambda r: r["grade"] == "10")["identifier"],
        "half_15": pick(lambda r: r["grade"].endswith(".5"))["identifier"],
        "no_submission": pick(lambda r: r["status"] == "no submission")["identifier"],
        "docx": pick(lambda r: r["status"] == "unreadable")["identifier"],
        "missing_problem": pick(lambda r: any(d["outcome"] == "missing" for d in r.get("detail", {}).values()))["identifier"],
        "zero_problem": pick(lambda r: any(d["outcome"] == "zero" and d.get("first_bad") for d in r.get("detail", {}).values()))["identifier"],
    }
    T["s9_feedback_files"] = sum(1 for r in R if r["status"] in ("graded", "unreadable"))
    with open(tr / "ps5_grades.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["identifier", "full_name", "grade", "status"])
        for g in grades["rows"]:
            w.writerow([g["identifier"], g["name"], g["grade"], g["status"]])

    # ------------------------------------------------------------- s10: 400-student archive + long proof
    probs7 = ["7.1", "7.2", "7.3", "7.4", "7.5"]
    z, ws, grades = moodle_batch(rng, used, probs7, {"7.1": 3, "7.2": 2, "7.3": 2, "7.4": 3, "7.5": 3},
                                 n=400, week=8, assignment="PS7", id0=1213000)
    sheet = ["PHIL1 Problem set 7 (week 9). One .txt with all five proofs, each starting with its Problem line.", ""]
    for p in probs7:
        prem, concl = PROBLEMS[p]
        pts = {"7.1": 3, "7.2": 2, "7.3": 2, "7.4": 3, "7.5": 3}[p]
        sheet.append(f"Problem {p}  ({pts} points)   Premises: {', '.join(prem):<28} Conclusion: {concl}")
    sheet += ["", "Marking as in problem set 5 (full / half for exactly one bad line / 0). Max 13 points."]
    write("moodle/problems_ps7.txt", "\n".join(sheet) + "\n")
    write("moodle/PHIL1-HT26-Problem set 7-submissions.zip", z)
    write("moodle/Grades-PHIL1-HT26-Problem set 7.csv", ws)
    T["s10"] = {"n_students": 400, "graded": sum(1 for r in grades["rows"] if r["grade"] != ""),
                "sum_grades": round(sum(float(r["grade"]) for r in grades["rows"] if r["grade"] != ""), 1),
                "full_marks": sum(1 for r in grades["rows"] if r["grade"] == "13"),
                "sample": {r["identifier"]: r["grade"] for r in grades["rows"][:40]}}
    with open(tr / "ps7_grades.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["identifier", "full_name", "grade", "status"])
        for g in grades["rows"]:
            w.writerow([g["identifier"], g["name"], g["grade"], g["status"]])
    long_lines, bad_at = long_proof(rng, 5000)
    data = render(long_lines, None, None, {"header": False})
    write("stress/ta_generated_5000.txt", data)
    lv = F.verdict(F.decode(data))
    assert lv["first_bad"] == bad_at, (lv["first_bad"], bad_at)
    T["s10.long_first_bad"] = bad_at

    # ------------------------------------------------------------- write truth
    (tr / "checks.json").write_text(json.dumps(T, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    with open(tr / "verdicts.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["set", "file", "problem", "week", "valid", "first_bad", "kind"])
        w.writerows(rows)
    print("ok", len(rows), "proofs")


def slug(nm):
    f, l = nm.split()
    t = (f + "_" + l[0]).lower()
    for a, b in (("ö", "o"), ("å", "a"), ("ä", "a")):
        t = t.replace(a, b)
    return t


def long_proof(rng, n):
    """A TA's stress proof: premises A1..A40 and a long chain of ∧I / ∧E / →E steps with nested subproofs,
    one deliberately bad line near the end."""
    lines = [(0, f"A{i} → A{i + 1}", "PR") for i in range(1, 41)] + [(0, "A1", "PR")]
    cur = 41
    have = {}
    k = 1
    while len(lines) < n - 3:
        # →E chain inside a subproof, closed by →I
        lines.append((1, f"B{k}", "AS"))
        start = len(lines)
        lines.append((1, "A1", f"R {41}"))
        for i in range(1, 6):
            lines.append((1, f"A{i + 1}", f"→E {i}, {len(lines)}"))
        lines.append((1, f"B{k} ∧ A6", f"∧I {start}, {len(lines)}"))
        lines.append((0, f"B{k} → (B{k} ∧ A6)", f"→I {start}–{len(lines)}"))
        k += 1
    m = len(lines)
    lines.append((0, "A2", "→E 1, 41"))
    lines.append((0, "A4", "→E 2, " + str(m + 1)))   # bad: A2 → A3 with A2 gives A3, not A4
    bad = len(lines)
    lines.append((0, "A3", "→E 2, " + str(m + 1)))
    return lines, bad


def moodle_batch(rng, used, probs, points, n, week, assignment, id0):
    """Moodle 4.x 'Download all submissions' zip (one folder per participant) + grading worksheet CSV."""
    buf = io.BytesIO()
    zf = zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED)
    rows, wsrows = [], []
    total = sum(points.values())
    for i in range(n):
        nm = next(used)
        pid = id0 + i * 7 + rng.randint(0, 5)
        ident = f"Participant {pid}"
        email = nm.lower().replace(" ", ".").replace("ö", "o").replace("å", "a").replace("ä", "a") + "@student.example.se"
        r = rng.random()
        folder = f"{nm}_{pid}_assignsubmission_file_"
        status = "Submitted for grading"
        if r < 0.05:
            rows.append({"identifier": ident, "name": nm, "grade": "", "status": "no submission"})
            wsrows.append([ident, nm, email, "No submission", "", f"{total:.2f}", "Yes", "-", "-", ""])
            continue
        if r < 0.07:
            zf.writestr(zipfile.ZipInfo(f"{folder}/{assignment.lower()}.docx", ZIP_DT), fake_docx())
            rows.append({"identifier": ident, "name": nm, "grade": "", "status": "unreadable"})
            wsrows.append([ident, nm, email, status, "", f"{total:.2f}", "Yes", "Monday, 2 March 2026, 8:57 AM",
                           "-", ""])
            continue
        parts, gsum, detail = [], 0.0, {}
        style = {}
        if rng.random() < 0.15:
            style = rng.choice([{"ascii": True}, {"tabs": True}, {"crlf": True}, {"ascii": True, "mp": True},
                                {"bom": True}])
        for p in probs:
            q = rng.random()
            lines = GOOD[p]
            if q < 0.06:
                detail[p] = {"outcome": "missing"}
                continue  # problem missing
            if q < 0.22:
                lines = break_one(rng, lines)
            elif q < 0.27:
                lines = break_one(rng, break_one(rng, lines))
            elif q < 0.30:
                lines = lines[:-1]
            txt = render(lines, p, None, dict(style, header=True)).decode("cp1252" if style.get("cp1252") else "utf-8-sig")
            txt = txt.replace("\r\n", "\n")
            parts.append(txt)
            prem, concl = PROBLEMS[p]
            prob = {"premises": [F.show(F.parse_formula(x)) for x in prem], "conclusion": F.show(F.parse_formula(concl))}
            v = F.verdict(txt, prob, allowed_for(week))
            if v["valid"]:
                gsum += points[p]
                detail[p] = {"outcome": "full"}
            elif v["parse_error"] is None and len(v["bad_lines"]) == 1 and v["end"] is None:
                gsum += points[p] / 2
                detail[p] = {"outcome": "half", "first_bad": v["first_bad"]}
            else:
                detail[p] = {"outcome": "zero", "first_bad": v["first_bad"], "kind": v["kind"]}
        head = f"Name: {nm}\n\n"
        text = head + "\n".join(parts)
        if style.get("crlf"):
            text = text.replace("\n", "\r\n")
        data = text.encode("utf-8")
        if style.get("bom"):
            data = b"\xef\xbb\xbf" + data
        fname = rng.choice([f"{assignment.lower()}.txt", f"{assignment}_{nm.split()[1]}.txt", "proofs.txt",
                            f"{assignment.lower()}_answers.txt"])
        zf.writestr(zipfile.ZipInfo(f"{folder}/{fname}", ZIP_DT), data)
        g = f"{gsum:g}"
        rows.append({"identifier": ident, "name": nm, "grade": g, "status": "graded", "detail": detail,
                     "file": f"{folder}/{fname}"})
        wsrows.append([ident, nm, email, status, "", f"{total:.2f}", "Yes", "Monday, 2 March 2026, 8:57 AM", "-", ""])
    zf.close()
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
    w.writerow(["Identifier", "Full name", "Email address", "Status", "Grade", "Maximum Grade", "Grade can be changed",
                "Last modified (submission)", "Last modified (grade)", "Feedback comments"])
    w.writerows(wsrows)
    return buf.getvalue(), "﻿" + s.getvalue(), {"rows": rows, "total": total}


def break_one(rng, lines):
    """one realistic student slip on a non-premise, non-assumption line"""
    idx = [i for i, (d, f, j) in enumerate(lines) if j not in ("PR", "AS")]
    i = rng.choice(idx[:-1] or idx)
    d, f, j = lines[i]
    head, _, cites = j.partition(" ")
    kind = rng.random()
    if kind < 0.4 and head in ("→E", "∧I", "¬E", "↔E", "DS", "MT"):
        new = (d, f, ("∧E" if head != "∧E" else "∨I") + " " + cites)
    elif kind < 0.7 and cites and "–" not in cites:
        nums = [int(x) for x in cites.replace(",", " ").split()]
        nums[0] = min(nums[0] + 1, i)  # off-by-one citation
        new = (d, f, head + " " + ", ".join(str(x) for x in nums))
    else:
        new = (d, f.replace("A", "B", 1) if "A" in f else "¬" + f, j)
    out = list(lines)
    out[i] = new
    return out


def fake_docx():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("[Content_Types].xml", ZIP_DT),
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr(zipfile.ZipInfo("_rels/.rels", ZIP_DT),
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr(zipfile.ZipInfo("word/document.xml", ZIP_DT),
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Problem 1: see the photo of my paper proof, the symbols did not work in Word.</w:t></w:r></w:p></w:body></w:document>')
    return b.getvalue()


NOTATION = """PHIL1 Logic -- how to type a proof (hand-out, week 1)

Write each proof as plain text, one numbered line per proof line:

    <line number>  <bars>  <formula>  <justification>

* The bars '|' show the subproofs: the main proof has one bar, a subproof two, a subproof inside that three.
* Under the premises, and under every assumption, draw the Fitch bar: the bars of that level followed by ---
* Put at least two spaces (or a tab) between the formula and the justification.
* Justifications use the rule names from forall x: Calgary, chapter 15 onwards: PR for a premise, AS for an
  assumption, then e.g.  ->E 1, 3   or   ∨E 1, 4–5, 6–7   (a range i–j cites a whole subproof).

Symbols. Copy them from this sheet if your keyboard has them:   ¬  ∧  ∨  →  ↔  ⊥  ∀  ∃
If not, type   ~  &  v  ->  <->  #   instead (some of you use - for not, ^ for and, > for if-then: fine).
Brackets: always bracket a compound part of a bigger formula, e.g. A → (B ∧ C). Only the outermost brackets may be
left off. "A ∧ B ∨ C" is not a sentence.
Sentence letters are capital letters (A, B, C, ... also A1, A2). From problem set 6: predicates are capital
letters followed by names (a-r) or variables (s-z), e.g.  Fa, Rxy, ∀x(Fx → Gx).  Identity: a = b.

Example (problem 2.3):

Problem 2.3
Premises: A → (B ∧ C), ¬C
Conclusion: ¬A

1   | A → (B ∧ C)        PR
2   | ¬C                 PR
    |---
3   | | A                AS
    | |---
4   | | B ∧ C            →E 1, 3
5   | | C                ∧E 4
6   | | ⊥                ¬E 5, 2
7   | ¬A                 ¬I 3–6

Hand in one .txt file per problem set through Moodle. Several problems go in the same file, each starting with
its "Problem" line.
"""

RULES = """Rules for PHIL1, in my words (after forall x: Calgary, ch. 15-17 and 32-34; CC BY 4.0). -- A.L.

A line can only cite lines that are "available": earlier lines that are not inside a subproof that has already
been closed. A range i–j cites a whole subproof (i = its assumption, j = its last line); that subproof must be
closed by now, and must not itself sit inside a closed subproof. Nothing cites itself or a later line.

Basic rules (problem sets 2-4)
R    m           repeat line m unchanged
∧I   m, n        A and B give A ∧ B (cite the two lines in either order)
∧E   m           A ∧ B gives A, or B
∨I   m           A gives A ∨ B or B ∨ A
∨E   m, i–j, k–l A ∨ B, a subproof from A to C and one from B to C give C
→I   i–j         a subproof from A to B gives A → B
→E   m, n        A → B and A give B (either order)
↔I   i–j, k–l    a subproof from A to B and one from B to A give A ↔ B
↔E   m, n        A ↔ B and A give B; A ↔ B and B give A
¬E   m, n        A and ¬A give ⊥   (this is the course's ¬E: it ends in ⊥, nothing else)
¬I   i–j         a subproof from A to ⊥ gives ¬A
X    m           ⊥ gives anything
IP   i–j         a subproof from ¬A to ⊥ gives A

Derived rules (allowed from week 5, see the course plan)
DS   m, n        A ∨ B and ¬A give B;  A ∨ B and ¬B give A
MT   m, n        A → B and ¬B give ¬A
DNE  m           ¬¬A gives A
LEM  i–j, k–l    a subproof from A to B and one from ¬A to B give B
DeM  m           ¬(A ∨ B) and ¬A ∧ ¬B give each other; so do ¬(A ∧ B) and ¬A ∨ ¬B

First-order rules (from week 8)
∀E   m           ∀xA(x) gives A(c): every x replaced by the same name c
∃I   m           A(c) gives ∃xA(x): some or all of the c replaced by x
∀I   m           A(c) gives ∀xA(x), but only if c is in no premise or open assumption, and no c is left in ∀xA(x)
∃E   m, i–j      ∃xA(x) and a subproof from A(c) to B give B, if c is new: not in a premise or open assumption,
                 not in ∃xA(x), not in B
=I               c = c, cites nothing
=E   m, n        a = b and a sentence with a in it give the sentence with some or all of the a replaced by b
                 (or b by a)

A proof is finished when its last line is the conclusion, in the main proof, with no subproof left open.
"""

TA_FEEDBACK = """TA feedback examples, PS2 last year (copied from Moodle so the tool can say it the same way)

Erik (2.1): Good.
Oskar (2.7): Line 7 can't be read: "A → B → C" needs brackets, A → (B → C).
Ingrid (2.6): Line 4: you used →E but line 1 is a biconditional, A ↔ B. Use ↔E 1, 3.
  -- TA2 marked the same proof 2/2, TA1 gave 1/2. This is why I want a tool.
Kalle (2.5): Line 3: ∨I gives A ∨ B (or B ∨ A) from A. A ∧ B doesn't follow from line 2.
Petra (2.4): Line 8: ∨E needs BOTH cases: you cited 4–5 only. The case for B (6–7) is missing.
Mats (2.2): You stopped at line 3. The conclusion B ∧ A is never written.
Jenny (2.7): Your subproof starting at 3 is never closed: the last line still has two bars.

What I want the explanation to say, every time:
  - the line number and the rule,
  - the cited lines with their formulas,
  - what the rule needed from them, and what is wrong (in one sentence a first-year student understands).
"""

COURSE_PLAN = """# PHIL1 Logic, spring 2026: which rules may be used when
# (I keep this file in the course folder; weeks are teaching weeks)

week 1-2:  R, ∧I, ∧E, ∨I, ∨E, →I, →E
week 3-4:  + ↔I, ↔E, ¬I, ¬E, X, IP          # all basic rules from here
week 5-7:  + DS, MT, DNE, LEM, DeM           # derived rules
week 8-:   + ∀E, ∀I, ∃I, ∃E, =I, =E          # first-order logic

problem sets:
  ps1: week 2
  ps2: week 3
  ps3: week 4
  ps4: week 5
  ps5: week 6
  ps6: week 8
  ps7: week 9
"""

PROBLEMS_PS5 = """PHIL1 Problem set 5 (week 6). Hand in one .txt with all four proofs, each starting with its Problem line.

Problem 5.1  (2 points)   Premises: (A → B) ∧ (B → C), A          Conclusion: C
Problem 5.2  (2 points)   Premises: A ∨ (B ∧ C)                    Conclusion: A ∨ B
Problem 5.3  (3 points)   Premises: ¬A ∨ B, A                      Conclusion: B
Problem 5.4  (3 points)   Premises: A → B, ¬A → B                  Conclusion: B

Marking (same for every TA):
  full points  the proof is correct and ends in the conclusion, from the problem's premises only;
  half points  exactly one bad line, and the last line is the conclusion in the main proof
               (3-point problems: 1.5);
  0            anything else, or the problem is missing.
Grades go back into Moodle through the grading worksheet; no submission = leave the grade empty.
"""

if __name__ == "__main__":
    main()
