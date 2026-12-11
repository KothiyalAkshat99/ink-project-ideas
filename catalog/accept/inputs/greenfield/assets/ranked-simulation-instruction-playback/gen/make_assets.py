"""Generate hintlog assets: the step map of a fictional infusion-pump priming simulation (module v3, revisions 3a/3b,
variants A/B), xAPI 1.0.3 statement exports from an LRS (newest first, pseudonymous actors, Finnish local offsets
across the October DST change, lost statements, skips, repeat hints), hint groups, and a year export at staging.
Truth comes from the generator's own attempt records.

python3 -I gen/make_assets.py --out .      (stdlib only; deterministic)
"""
import argparse
import csv
import datetime as dt
import json
import math
import random
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)
HEL = ZoneInfo("Europe/Helsinki")
BASE = "https://sim.hospital.example/xapi"
MOD = f"{BASE}/module/infusion-priming"
EXT = f"{BASE}/ext"
V = {"attempted": "http://adlnet.gov/expapi/verbs/attempted",
     "interacted": "http://adlnet.gov/expapi/verbs/interacted",
     "asked": "http://adlnet.gov/expapi/verbs/asked",
     "answered": "http://adlnet.gov/expapi/verbs/answered",
     "skipped": "http://id.tincanapi.com/verb/skipped",
     "completed": "http://adlnet.gov/expapi/verbs/completed"}


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


# ------------------------------------------------------------------ module v3 step map
STEPS = [
    (1, "Check the order and patient ID", False, [], "Scan the wristband and compare it with the order."),
    (2, "Spike the bag", True, ["h2a"], "Close the roller clamp, then spike the bag without touching the spike."),
    (3, "Prime the line", True, ["h3a", "h3b"], "Open the clamp and let fluid fill the line to the end cap."),
    (4, "Load the cassette and clear the air-in-line alarm", True, ["h4a", "h4b"],
     "Load the cassette until it clicks. If the air-in-line alarm sounds, back-prime and restart."),
    (5, "Program rate and VTBI", True, ["h5a", "h5b"], "Enter the rate in mL/h and the volume to be infused."),
    (6, "Set up the secondary infusion", True, ["h6a"], "Hang the secondary bag above the primary."),
    (7, "Start and verify flow", True, ["h7a"], "Start the infusion and watch the drip chamber for one minute."),
    (8, "Document", False, [], "Record pump settings in the patient record."),
]
REV3B = {3: "Open the clamp and let fluid fill the line to the end cap. Tap the line: air left here is what sets off "
            "the air-in-line alarm at the next step.",
         4: "Load the cassette until it clicks. If the alarm still sounds, back-prime from the lowest port and restart."}
HINTS = {"h2a": "Keep the spike sterile: hold it by the guard.", "h3a": "Roller clamp must be open to prime.",
         "h3b": "Tap out bubbles before closing the clamp.", "h4a": "Air in line: back-prime from the lowest port.",
         "h4b": "Cassette door: push until both latches click.", "h5a": "Rate is in mL/h, not mg/h.",
         "h5b": "VTBI is the bag volume minus the overfill you keep.", "h6a": "Secondary bag must hang higher.",
         "h7a": "Bubbles below the cassette: stop and back-prime."}
step_iri = {n: f"{MOD}/step/{n}" for n, *_ in STEPS}
order = [n for n, *_ in STEPS]
mod = {"id": MOD, "title": "Infusion pump priming", "version": 3,
       "revisions": {"3a": {"published": "2026-09-01"}, "3b": {"published": "2026-10-15",
                                                            "note": "rolled out ward by ward until 2026-10-22"}},
       "variants": {"A": {"description": "pump and line not primed", "start": step_iri[1]},
                    "B": {"description": "line already primed by pharmacy", "start": step_iri[1],
                          "skip": [step_iri[2], step_iri[3]]}},
       "steps": []}
r0 = random.Random(3)
for n, title, cp, hs, text in r0.sample(STEPS, len(STEPS)):
    nxt = step_iri[n + 1] if n < 8 else None
    mod["steps"].append({"id": step_iri[n], "title": title, "checkpoint": cp, "next": nxt,
                         "hints": [{"id": f"{MOD}/hint/{h}", "text": HINTS[h]} for h in hs],
                         "instruction": {"3a": text, "3b": REV3B.get(n, text)}})
w(S / "module" / "module-v3.json", json.dumps(mod, indent=2, ensure_ascii=False) + "\n")
wcsv(T / "s1_steps.csv", ["order", "step", "title", "checkpoint", "hints"],
     [[i + 1, step_iri[n], t, "yes" if cp else "no", " ".join(f"{MOD}/hint/{h}" for h in hs)]
      for i, (n, t, cp, hs, _) in enumerate(STEPS)])
GROUPS = {"air_management": ["h3b", "h4a", "h7a"], "units_and_rates": ["h5a", "h5b"], "cassette": ["h4b"],
          "bag_setup": ["h2a", "h6a"], "priming": ["h3a"]}
w(S / "module" / "hint-groups.yaml", "# Hints that teach the same prerequisite (clinical educators, 2026-10-28)\n"
  + "".join(f"{g}:\n" + "".join(f"  - {MOD}/hint/{h}\n" for h in hs) for g, hs in GROUPS.items()))
GROUP_OF = {h: g for g, hs in GROUPS.items() for h in hs}
HINT_OF = {n: hs for n, _, _, hs, _ in STEPS}

# behaviour: chance of at least one hint per step, by revision
P_HINT = {"3a": {2: .12, 3: .30, 4: .46, 5: .25, 6: .10, 7: .18},
          "3b": {2: .12, 3: .38, 4: .24, 5: .25, 6: .10, 7: .12}}
P_FAIL = {2: .08, 3: .15, 4: .22, 5: .18, 6: .06, 7: .10}


def make_attempt(rnd, learner, start, rev, variant, lose=False, skip=False):
    """returns attempt record + statements (with seq)"""
    reg = str(uuid.UUID(int=rnd.getrandbits(128)))
    st = []
    t = start
    seq = 0

    def add(verb, obj, result=None, extra=None, no_rev=False):
        nonlocal seq, t
        seq += 1
        ext = {f"{EXT}/seq": seq, f"{EXT}/variant": variant}
        if not no_rev:
            ext[f"{EXT}/revision"] = rev
        s = {"id": str(uuid.UUID(int=rnd.getrandbits(128))),
             "actor": {"objectType": "Agent", "account": {"homePage": "https://lrs.hospital.example", "name": learner}},
             "verb": {"id": V[verb], "display": {"en-US": verb}},
             "object": {"objectType": "Activity", "id": obj},
             "context": {"registration": reg, "extensions": ext},
             "timestamp": t.astimezone(HEL).isoformat(timespec="milliseconds")}
        if result:
            s["result"] = result
        if extra:
            s["context"]["extensions"].update(extra)
        st.append(s)
        return s

    rec = {"attempt": reg, "learner": learner, "revision": rev, "variant": variant, "start": start, "steps": {},
           "lost": [], "completed": False, "seconds": None, "hint_stmts": []}
    add("attempted", MOD)
    steps = [n for n in order if not (variant == "B" and n in (2, 3))]
    dropped = False
    lose_step = rnd.choice([s for s in steps if s in (3, 5, 6)]) if lose else None
    skip_step = rnd.choice([s for s in steps if s in (6, 7)]) if skip else None
    total = 0.0
    for n in steps:
        t += dt.timedelta(seconds=rnd.randint(5, 20))
        add("interacted", step_iri[n], no_rev=(rnd.random() < 0.04))
        info = {"hints": 0, "fails": 0, "outcome": "passed", "hint_ids": [], "seconds": 0.0}
        rec["steps"][n] = info
        if n == skip_step:
            t += dt.timedelta(seconds=rnd.randint(3, 9))
            add("skipped", step_iri[n])
            info["outcome"] = "skipped"
            continue
        ph = P_HINT[rev].get(n, 0) * (0.5 if variant == "B" and n == 4 else 1.0)
        if rnd.random() < ph:
            k = 1 + (rnd.random() < 0.35) + (rnd.random() < 0.15)
            for _ in range(k):
                h = rnd.choice(HINT_OF[n])
                t += dt.timedelta(seconds=rnd.randint(10, 60))
                s = add("asked", f"{MOD}/hint/{h}")
                info["hints"] += 1
                info["hint_ids"].append(h)
                rec["hint_stmts"].append((n, s["id"]))
        if n in P_FAIL and rnd.random() < P_FAIL[n]:
            d = rnd.uniform(20, 90)
            t += dt.timedelta(seconds=d)
            add("answered", step_iri[n], {"success": False, "duration": f"PT{d:.1f}S"})
            info["fails"] += 1
            info["seconds"] += round(d, 1)
            if rnd.random() < 0.06:
                dropped = True
                info["outcome"] = "failed"
                break
        d = rnd.uniform(15, 150)
        t += dt.timedelta(seconds=d)
        dur = f"PT{int(d // 60)}M{d % 60:.1f}S" if d >= 60 else f"PT{d:.1f}S"
        s = add("answered", step_iri[n], {"success": True, "duration": dur})
        info["seconds"] += round(d, 1)
        if n == lose_step:
            st.remove(s)
            rec["lost"].append(s["context"]["extensions"][f"{EXT}/seq"])
            info["outcome"] = "missing"
        total += 0
    if not dropped:
        t += dt.timedelta(seconds=rnd.randint(5, 30))
        secs = round((t - start).total_seconds(), 1)
        add("completed", MOD, {"success": True, "completion": True,
                               "duration": f"PT{int(secs // 3600)}H{int(secs % 3600 // 60)}M{secs % 60:.1f}S"})
        rec["completed"] = True
        rec["seconds"] = secs
    for n in steps:
        rec["steps"].setdefault(n, {"hints": 0, "fails": 0, "outcome": "not_reached", "hint_ids": [], "seconds": 0.0})
    return rec, st


def cohort(seed, n_attempts, month_start, days, rollout=True, learners=None, pin=None):
    rnd = random.Random(seed)
    learners = learners or [f"rn-{rnd.randrange(16 ** 6):06x}" for _ in range(int(n_attempts * 0.72))]
    recs, stmts = [], []
    for i in range(n_attempts):
        lr = learners[i % len(learners)] if i >= len(learners) else learners[i]
        day = rnd.uniform(0, days)
        start = (month_start + dt.timedelta(days=day)).replace(microsecond=0)
        # revision: wards got 3b between 15 and 22 October; date alone does not decide it
        d = start.astimezone(HEL).date()
        if d < dt.date(d.year, 10, 15):
            rev = "3a"
        elif d > dt.date(d.year, 10, 22):
            rev = "3b"
        else:
            rev = "3b" if rnd.random() < 0.5 else "3a"
        if not rollout:
            rev = rnd.choice(["3a", "3b"])
        var = "B" if rnd.random() < 0.3 else "A"
        rec, st = make_attempt(rnd, lr, start, rev, var, lose=rnd.random() < 0.05, skip=rnd.random() < 0.06)
        recs.append(rec)
        stmts += st
    if pin:
        for lr, starts, rev, var in pin:
            for s0 in starts:
                rec, st = make_attempt(rnd, lr, s0, rev, var)
                recs.append(rec)
                stmts += st
    return recs, stmts


def lrs_page(stmts):
    # the LRS returns newest first by stored time
    for s in stmts:
        s["stored"] = (dt.datetime.fromisoformat(s["timestamp"]).astimezone(dt.timezone.utc)
                       + dt.timedelta(milliseconds=350)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    return sorted(stmts, key=lambda s: (s["stored"], s["id"]), reverse=True)


UTC = dt.timezone.utc
OCT = dt.datetime(2026, 10, 1, 5, 0, tzinfo=UTC)
# a learner whose two attempts straddle the DST change at 04:00 EEST -> 03:00 EET on 25 Oct 2026
DST_LEARNER = "rn-7c41d0"
pin = [(DST_LEARNER, [dt.datetime(2026, 10, 25, 0, 38, tzinfo=UTC), dt.datetime(2026, 10, 25, 1, 5, tzinfo=UTC)], "3b", "A"),
       ("rn-2b90e4", [dt.datetime(2026, 10, 9, 11, 0, tzinfo=UTC), dt.datetime(2026, 10, 27, 12, 30, tzinfo=UTC)], "3a", "A")]
recs, stmts = cohort(11, 296, OCT, 30.5, pin=pin)
# make the second pinned learner's second attempt variant B (mixed variants)
mixed = [r for r in recs if r["learner"] == "rn-2b90e4"]
recs = [r for r in recs if r["learner"] != "rn-2b90e4"]
stmts = [s for s in stmts if s["actor"]["account"]["name"] != "rn-2b90e4"]
rnd_m = random.Random(99)
for s0, var, rev in ((dt.datetime(2026, 10, 9, 11, 0, tzinfo=UTC), "A", "3a"), (dt.datetime(2026, 10, 27, 12, 30, tzinfo=UTC), "B", "3b")):
    rec, st = make_attempt(rnd_m, "rn-2b90e4", s0, rev, var)
    recs.append(rec)
    stmts += st
page = lrs_page(stmts)
w(S / "lrs" / "statements-2026-10.json", json.dumps({"statements": page, "more": ""}, separators=(",", ":")) + "\n")


def secs_fmt(x):
    return "" if x is None else f"{x:.1f}"


recs.sort(key=lambda r: (r["start"], r["attempt"]))
wcsv(T / "s2_attempts.csv", ["attempt", "learner", "completed", "hints", "fails", "seconds"],
     sorted([r["attempt"], r["learner"], "yes" if r["completed"] else "no", sum(x["hints"] for x in r["steps"].values()),
             sum(x["fails"] for x in r["steps"].values()), secs_fmt(r["seconds"])] for r in recs))
wcsv(T / "s3_revisions.csv", ["attempt", "revision"], sorted([r["attempt"], r["revision"]] for r in recs))
TR = {"attempts": len(recs), "statements": len(page),
      "s3_3a": sum(r["revision"] == "3a" for r in recs), "s3_3b": sum(r["revision"] == "3b" for r in recs)}
# date-based guess would be wrong for:
TR["s3_wrong_by_date"] = sum(1 for r in recs if (r["start"].astimezone(HEL).date() >= dt.date(2026, 10, 15)) != (r["revision"] == "3b"))
assert TR["s3_wrong_by_date"] > 5

# s4: the DST learner's two attempts in true order
dl = sorted([r for r in recs if r["learner"] == DST_LEARNER], key=lambda r: r["start"])
assert dl[0]["start"].astimezone(HEL).isoformat() > dl[1]["start"].astimezone(HEL).isoformat(), "plant: string order is wrong"
steps_a = [n for n in order]
wcsv(T / "s4_compare_dst.csv", ["step", "hints_first", "hints_second"],
     [[step_iri[n], dl[0]["steps"][n]["hints"], dl[1]["steps"][n]["hints"]] for n in steps_a])
TR["s4_first_attempt"] = dl[0]["attempt"]

# s5: full traces + gaps
rows = []
for r in recs:
    for n in order:
        if n in r["steps"]:
            x = r["steps"][n]
            rows.append([r["attempt"], step_iri[n], x["outcome"], x["hints"], x["fails"]])
wcsv(T / "s5_traces.csv", ["attempt", "step", "outcome", "hints", "fails"], sorted(rows))
wcsv(T / "s5_gaps.csv", ["attempt", "missing_seq"], sorted([r["attempt"], q] for r in recs for q in r["lost"]))
assert any(r["lost"] for r in recs) and any(x["outcome"] == "skipped" for r in recs for x in r["steps"].values())

# s6: hint groups (all attempts): learners asking, requests, repeats (requests beyond a learner's first in the group)
per = {}
for r in recs:
    for n, x in r["steps"].items():
        for h in x["hint_ids"]:
            per.setdefault(GROUP_OF[h], {}).setdefault(r["learner"], 0)
            per[GROUP_OF[h]][r["learner"]] += 1
wcsv(T / "s6_groups.csv", ["group", "learners", "requests", "repeats"],
     [[g, len(per.get(g, {})), sum(per.get(g, {}).values()), sum(v - 1 for v in per.get(g, {}).values())] for g in GROUPS])

# s7: cohorts by revision x variant
cnt = {}
for r in recs:
    cnt[(r["revision"], r["variant"])] = cnt.get((r["revision"], r["variant"]), 0) + 1
wcsv(T / "s7_cohorts.csv", ["revision", "variant", "attempts"], [[a, b, c] for (a, b), c in sorted(cnt.items())])


# s8: step 4 hint need, variant A, attempts that reached step 4 (anything recorded at step 4)
def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, c - h, c + h


st8 = {}
for rev in ("3a", "3b"):
    reach = [r for r in recs if r["variant"] == "A" and r["revision"] == rev and r["steps"][4]["outcome"] != "not_reached"]
    k = sum(1 for r in reach if r["steps"][4]["hints"] > 0)
    st8[rev] = (k, len(reach)) + wilson(k, len(reach))
p1, l1, u1 = st8["3b"][2:]
p2, l2, u2 = st8["3a"][2:]
d = p1 - p2
lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
wcsv(T / "s8_step4.csv", ["cohort", "needing_hint", "reached", "proportion", "low95", "high95"],
     [[rev, *[round(x, 4) if isinstance(x, float) else x for x in st8[rev]]] for rev in ("3a", "3b")]
     + [["3b-3a", "", "", round(d, 4), round(lo, 4), round(hi, 4)]])
TR["s8_diff"] = round(d, 4)
assert hi < 0, (d, lo, hi)
# s9: evidence for the 3b count: the first step-4 hint statement of each attempt needing one
ev = []
for r in recs:
    if r["variant"] == "A" and r["revision"] == "3b" and r["steps"][4]["hints"] > 0:
        ev.append([r["attempt"], [sid for n, sid in r["hint_stmts"] if n == 4][0]])
wcsv(T / "s9_evidence_3b.csv", ["attempt", "statement"], sorted(ev))

# check-only: a second export (another hospital site, November), small, for traces and revisions
crec, cst = cohort(21, 40, dt.datetime(2026, 11, 2, 6, 0, tzinfo=UTC), 20, rollout=False)
w(C / "statements-site2-2026-11.json", json.dumps({"statements": lrs_page(cst), "more": ""}, separators=(",", ":")) + "\n")
wcsv(T / "s3_revisions_site2.csv", ["attempt", "revision"], sorted([r["attempt"], r["revision"]] for r in crec))
wcsv(T / "s5_traces_site2.csv", ["attempt", "step", "outcome", "hints", "fails"],
     sorted([r["attempt"], step_iri[n], r["steps"][n]["outcome"], r["steps"][n]["hints"], r["steps"][n]["fails"]]
            for r in crec for n in order if n in r["steps"]))

# year export at staging: 40 LRS pages, ~300k statements
ydir = S / "lrs" / "year-2026"
ydir.mkdir(parents=True, exist_ok=True)
yrecs, ystm = cohort(31, 12000, dt.datetime(2026, 1, 1, 6, 0, tzinfo=UTC), 364)
ypage = lrs_page(ystm)
per_page = math.ceil(len(ypage) / 40)
for i in range(40):
    chunk = ypage[i * per_page:(i + 1) * per_page]
    more = f"/xapi/statements?more=page{i + 2:02d}" if i < 39 else ""
    w(ydir / f"page{i + 1:02d}.json", json.dumps({"statements": chunk, "more": more}, separators=(",", ":")) + "\n")
TR["s9_year_statements"] = len(ypage)
TR["s9_year_attempts"] = len(yrecs)
TR["s9_year_completed"] = sum(r["completed"] for r in yrecs)
w(T / "truth.json", json.dumps(TR, indent=1) + "\n")
print("ok", TR, st8, (d, lo, hi))
