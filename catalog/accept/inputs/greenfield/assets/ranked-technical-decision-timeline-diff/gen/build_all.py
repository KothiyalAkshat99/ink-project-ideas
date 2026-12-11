#!/usr/bin/env python3
"""Build adrtrail fixtures: the Ferrylink platform repo (samples/repos/platform.bundle, ~80 ADRs, all branches) and the
big monorepo (samples/repos/monorepo.bundle, 1,400 ADRs, 20,000 commits), plus truth/adrtrail.json.

python3 -I gen/build_all.py      (needs git >= 2.30 on PATH; Python stdlib only)
Repos are written as git fast-import streams with fixed authors and dates (+0100), so commit ids are reproducible;
bundles are packed single-threaded. Truth comes from the model, then cross-checked against git (log, show).
"""
import sys
sys.dont_write_bytecode = True
import copy, datetime, hashlib, json, os, random, shutil, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import adr as M          # noqa: E402
import content as CT     # noqa: E402

S, T = ROOT / "samples", ROOT / "truth"
PEOPLE = [("Adebayo Ogunleye", "adebayo@ferrylink.example"), ("Ngozi Eze", "ngozi.eze@ferrylink.example"),
          ("Tunde Bakare", "tunde.bakare@ferrylink.example"), ("Halima Yusuf", "halima.yusuf@ferrylink.example"),
          ("Chidi Okafor", "chidi.okafor@ferrylink.example"), ("Funmi Adeyemi", "funmi.adeyemi@ferrylink.example")]
GITENV = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", TZ="UTC", LC_ALL="C")


def git(repo, *a, inp=None):
    return subprocess.run(["git", "-C", str(repo)] + list(a), input=inp, capture_output=True, check=True, env=GITENV).stdout


def day(d, n):
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=n)).isoformat()


def slug(t):
    s = "".join(c.lower() if c.isalnum() else "-" for c in t)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")[:60].strip("-")


# ---------------------------------------------------------------- platform repo
RESERVED = {12, 13, 14, 19, 31, 57, 99, 120, 140, 141}
AFFECT_ADRS = {31, 40, 52, 59, 64, 72}


def platform_model(rng):
    adrs = {}
    dates = {}
    for i in range(1, 41):
        dates[i] = day("2019-03-04", (i - 1) * 35)
    for i in range(41, 81):
        dates[i] = day("2023-01-09", (i - 41) * 32)
    dates[31] = "2021-11-08"
    dates[44] = "2023-02-06"
    dates[77] = "2026-06-02"
    nid = [0]
    def new_aid():
        nid[0] += 1
        while nid[0] in RESERVED:
            nid[0] += 1
        return nid[0]
    generic_aids = []
    for i in range(1, 81):
        title, ctx, opts, chosen, why, cons = CT.TOPICS[i - 1]
        a = {"num": i, "fmt": "nygard" if i <= 40 else "madr", "slug": slug(title), "title": title, "date": dates[i], "status": "proposed",
             "superseded_by": None, "supersedes": None, "depends": [], "context": ctx, "options": opts, "chosen": chosen,
             "decision": ("We will use %s, because %s." % (chosen, why)) if i <= 40 else why + ".", "consequences": list(cons),
             "assumptions": [], "verify": [], "fence": False, "crlf": i == 9,
             "deciders": sorted(rng.sample([p[0] for p in PEOPLE], 2))}
        if i not in (31, 40, 52, 59, 64, 72, 76, 77, 1, 41):
            for tx in rng.sample(CT.GENERIC_ASSUMPTIONS, rng.choice([0, 1, 1, 2])):
                aid = new_aid()
                needs = [rng.choice(generic_aids)] if generic_aids and rng.random() < 0.25 else []
                a["assumptions"].append({"aid": aid, "text": tx % rng.choice([2, 3, 5, 8, 10, 20, 30, 45, 60, 90]),
                                         "needs": needs, "link": None})
                generic_aids.append(aid)
            if i > 3 and rng.random() < 0.18:
                cand = [n for n in range(2, i) if n not in AFFECT_ADRS]
                a["depends"] = sorted(rng.sample(cand, 1))
        adrs[i] = a
    # designed ADRs
    A31 = adrs[31]
    A31["assumptions"] = [
        {"aid": 12, "text": "Postgres handles our write load: 4,000 writes/s at p99 < 40 ms.", "needs": [], "link": "bench/2021-03-pg-writes.json", "ltext": "bench"},
        {"aid": 13, "text": "Read replicas lag under 2 s at peak.", "needs": [], "link": None},
        {"aid": 14, "text": "Ledger tables stay under 2 TB until 2024.", "needs": [], "link": None}]
    adrs[40]["assumptions"] = [{"aid": 31, "text": "Failover of the ledger primary completes within the 15-minute RTO", "needs": [12], "link": "incidents/2022-08-failover-drill.md"}]
    adrs[52]["assumptions"] = [{"aid": 12, "text": "Postgres handles our write load (see ADR-0031)", "needs": [], "link": "bench/2021-03-pg-writes.json", "lstyle": "abs", "ltext": "bench-2021"}]
    adrs[52]["verify"] = [{"vid": 5, "text": "Write budget per service agreed with each team", "link": None, "done": False}]
    adrs[59]["depends"] = [52]
    adrs[72]["depends"] = [59]
    adrs[64]["assumptions"] = [{"aid": 57, "text": "A full ledger restore fits inside the failover window", "needs": [31], "link": "incidents/2024-02-restore-drill.md"}]
    adrs[64]["verify"] = [{"vid": 7, "text": "Restore drill repeated on the 2024 data volume", "link": "incidents/2024-02-restore-drill.md", "done": False},
                          {"vid": 8, "text": "Backup encryption keys stored outside the primary region", "link": None, "done": True},
                          {"vid": 9, "text": "Restore timing broken down per table", "link": "bench/2022-11-restore-timing.json", "done": False}]
    adrs[76]["context"] = ("Merchant growth doubled ledger writes since the first benchmark. ADR-0031 and ADR-0052 rest on A-12; this "
                           "record only sets the yearly re-run, it does not restate A-12.")
    adrs[76]["assumptions"] = [{"aid": 120, "text": "Ledger writes grow under 60 % a year", "needs": [], "link": "bench/2021-03-pg-writes.json#throughput", "ltext": "bench"}]
    adrs[35]["verify"] = [{"vid": 3, "text": "Checkout p99 under 800 ms at 2x the 2021 peak", "link": "loadtests/2022-q3.csv", "done": False},
                          {"vid": 4, "text": "Load generator runs outside the cluster under test", "link": None, "done": True}]
    adrs[18]["assumptions"] = [{"aid": new_aid(), "text": "Cached FX reads answer in under 5 ms at p99", "needs": [], "link": "bench/2020-09-fx-cache.json", "ltext": "bench"}]
    adrs[77]["verify"] = [{"vid": 11, "text": "Per-account ordering kept across a broker restart", "link": "bench/2026-05-kafka-proto.json", "done": False}]
    adrs[77]["assumptions"] = []
    adrs[58]["status"] = "proposed"
    # a few generic assumptions link evidence that exists
    return adrs


EVIDENCE = {
    "bench/2020-09-fx-cache-latency.json": ("2020-09-14", '{"benchmark": "fx-cache", "p50_ms": 0.9, "p99_ms": 3.7, "rps": 12000}\n'),
    "bench/2021-03-pg-writes.json": ("2021-03-22", '{"benchmark": "pg-writes", "postgres": "13.2", "writes_per_sec": 4200, "p99_ms": 38, "instance": "db-16x"}\n'),
    "incidents/2022-08-failover-drill.md": ("2022-08-30", "# Failover drill 2022-08\n\nPromoted the ledger replica in 11 min 40 s. No data loss.\n"),
    "loadtests/2022-q3.csv": ("2022-09-19", "scenario,rps,p50_ms,p99_ms\ncheckout,850,210,640\nrefund,120,180,410\n"),
    "bench/2022-11-restore-timing.json": ("2022-11-07", '{"benchmark": "restore", "minutes_total": 52, "largest_table": "postings"}\n'),
    "incidents/2024-02-restore-drill.md": ("2024-02-19", "# Restore drill 2024-02\n\nFull ledger restore took 47 min on 1.6 TB.\n"),
    "bench/2026-05-kafka-proto.json": ("2026-05-25", '{"benchmark": "kafka-proto", "events_per_sec": 21000, "p99_ms": 14}\n'),
}


def platform(tmp, rng):
    adrs = platform_model(rng)
    sh = M.Stream(tmp / "platform.fi")
    W = {}   # path -> current text on main
    events = []   # (date, order, kind, payload)
    o = [0]
    def ev(d, kind, **p):
        o[0] += 1
        events.append((d, o[0], kind, p))
    ev("2019-02-25", "files", who=0, msg="Initial commit", files={"README.md": "# platform\n\nFerrylink payments platform services.\n",
       "docs/adr/template.md": "# N. Title\n\nDate: YYYY-MM-DD\n\n## Status\n\nProposed\n\n## Context\n\n## Decision\n\n## Consequences\n\n## Assumptions\n\n- **A-0** what this decision relies on\n",
       "docs/adr/README.md": "# Architecture decision records\n\nOne file per decision: NNNN-title.md. Nygard format until ADR-0040, MADR from ADR-0041.\n"})
    for p, (d, txt) in EVIDENCE.items():
        ev(d, "files", who=4, msg="evidence: add %s" % p, files={p: txt})
    # adr lifecycle
    for n, a in adrs.items():
        ev(a["date"], "adr_new", n=n)
        if n in (58, 77, 80):
            continue
        ev(day(a["date"], 14 if n != 31 else 70), "accept", n=n)
    # specials
    ev("2022-06-20", "a31_rev3")
    ev("2023-05-09", "files", who=0, msg="bench: re-run pg writes on db-32x", files={"bench/2021-03-pg-writes.json": '{"benchmark": "pg-writes", "postgres": "14.7", "writes_per_sec": 3100, "p99_ms": 61, "instance": "db-32x", "note": "re-run 2023-05 on current schema"}\n'})
    ev("2024-01-15", "a31_rev4")
    ev("2024-04-10", "deprecate44")
    ev("2025-03-03", "moves")
    ev("2025-08-12", "files", who=4, msg="bench: drop old restore timing", files={}, delete=["bench/2022-11-restore-timing.json"])
    for n in rng.sample([k for k in adrs if k not in (31, 44, 77, 5, 27)], 12):
        ev(day(adrs[n]["date"], rng.randint(40, 400)), "touch", n=n)
    ev("2026-08-14", "files", who=0, msg="bench: pg writes after the merchant migration", files={"bench/2026-08-pg-writes.json": '{"benchmark": "pg-writes", "postgres": "16.3", "writes_per_sec": 2600, "p99_ms": 94, "instance": "db-32x", "verdict": "below the 4,000 writes/s in A-12"}\n'})
    # filler
    svcs = ["ledger", "payouts", "gateway", "risk", "fx", "webhooks", "settlement", "portal"]
    for k in range(520):
        d = day("2019-03-01", rng.randint(0, 2740))
        ev(d, "code", svc=rng.choice(svcs), k=k, who=rng.randrange(6))
    events.sort(key=lambda e: (e[0], e[1]))
    hour = {}
    mark = None
    marks = {}
    hist = []   # (mark, date, kind, n)
    def commit(d, who, msg, ops, ref="refs/heads/main", frm=None):
        hour[d] = hour.get(d, 8) + 1
        return sh.commit(ref, PEOPLE[who], M.epoch(d, min(hour[d], 22), 7 * hour[d] % 60), msg, ops, frm)
    def put(path, text):
        W[path] = text
        return ("M", path, text)
    code = {}
    for d, _, kind, p in events:
        ops = []
        if kind == "files":
            ops = [put(k, v) for k, v in p["files"].items()] + [("D", x) for x in p.get("delete", [])]
            for x in p.get("delete", []):
                W.pop(x, None)
            mark = commit(d, p["who"], p["msg"], ops)
        elif kind == "adr_new":
            a = adrs[p["n"]]
            if p["n"] == 31:
                a["date"] = d
            mark = commit(d, rng.randrange(6), "adr: propose %04d %s" % (a["num"], a["title"].lower()), [put(M.fname(a), M.render(a, adrs))])
            hist.append((mark, d, "new", p["n"]))
            if p["n"] == 41:
                put("docs/adr/madr-template.md", "---\nstatus: proposed\ndate: YYYY-MM-DD\ndeciders: []\n---\n\n# Title\n\n## Context and Problem Statement\n\n## Considered Options\n\n## Decision Outcome\n\n## Assumptions\n")
                mark = commit(d, 0, "adr: add MADR template", [("M", "docs/adr/madr-template.md", W["docs/adr/madr-template.md"])])
            if p["n"] == 77:
                base77 = mark
        elif kind == "accept":
            n = p["n"]
            a = adrs[n]
            a["status"] = "accepted"
            if a["fmt"] == "madr":
                a["date"] = d
            msg = "adr: accept %04d" % n
            if n == 31:
                # rev2: cosmetic rewording of A-12 with the acceptance
                a["assumptions"][0] = {"aid": 12, "text": "postgres handles our write-load — 4,000 writes/s at p99 < 40 ms.", "needs": [],
                                       "link": "bench/2021-03-pg-writes.json", "lstyle": "abs", "ltext": "bench-2021"}
                msg = "adr: accept 0031 after review (wording)"
            ops = [put(M.fname(a), None)]
            sup = {27: 5, 44: 27}.get(n)
            if sup:
                adrs[sup]["status"] = "superseded"
                adrs[sup]["superseded_by"] = n
                a["supersedes"] = sup
                if adrs[sup]["fmt"] == "madr":
                    adrs[sup]["date"] = d
                msg += ", supersedes %04d" % sup
                ops.append(put(M.fname(adrs[sup]), M.render(adrs[sup], adrs)))
            ops[0] = put(M.fname(a), M.render(a, adrs))
            mark = commit(d, rng.randrange(6), msg, ops)
            hist.append((mark, d, "accept", n))
            if n == 31:
                marks["a31_accept"] = mark
        elif kind == "a31_rev3":
            a = adrs[31]
            a["assumptions"][1] = {"aid": 13, "text": "Read replicas lag under 200 ms at peak.", "needs": [], "link": None}
            a["assumptions"].append({"aid": 19, "text": "Serializable transactions retry under 1 % of ledger writes.", "needs": [], "link": None})
            a["fence"] = True
            mark = commit(d, 1, "adr: 0031 tighten replica lag, add retry assumption", [put(M.fname(a), M.render(a, adrs))])
            hist.append((mark, d, "edit", 31))
        elif kind == "a31_rev4":
            a = adrs[31]
            a["assumptions"] = [x for x in a["assumptions"] if x["aid"] != 14]
            a["fence"] = False
            a["consequences"].append("Release-note template moved to docs/release-notes.md")
            mark = commit(d, 0, "adr: 0031 drop table-size assumption (partitioned since ADR-0034)",
                          [put(M.fname(a), M.render(a, adrs)), put("docs/release-notes.md", "# Release notes template\n\n## Assumptions\n\n- **A-99** <what this change relies on>\n")])
            hist.append((mark, d, "edit", 31))
        elif kind == "deprecate44":
            a = adrs[44]
            a["status"] = "deprecated"
            a["date"] = d
            a["consequences"].append("Withdrawn 2024-04: the Kafka migration was stopped; RabbitMQ quorum queues stay (see ADR-0077 for the next attempt)")
            mark = commit(d, 0, "adr: withdraw 0044 (kafka migration stopped)", [put(M.fname(a), M.render(a, adrs))])
            hist.append((mark, d, "deprecate", 44))
        elif kind == "moves":
            ops = []
            for old, new in (("loadtests/2022-q3.csv", "perf/loadtests/2022-q3.csv"), ("incidents/2024-02-restore-drill.md", "incidents/2024/2024-02-restore-drill.md")):
                ops.append(("R", old, new))
                W[new] = W.pop(old)
            mark = commit(d, 4, "repo: move load tests under perf/, incidents by year", ops)
            marks["moves"] = mark
        elif kind == "touch":
            a = adrs[p["n"]]
            a["consequences"].append(rng.choice(["Runbook linked from the service README", "Owner moved to the platform team", "Dashboards updated", "Alert thresholds reviewed"]))
            mark = commit(d, rng.randrange(6), "adr: %04d note follow-up" % p["n"], [put(M.fname(a), M.render(a, adrs))])
            hist.append((mark, d, "edit", p["n"]))
        elif kind == "code":
            f = "services/%s/%s.go" % (p["svc"], rng.choice(["handler", "store", "config", "metrics"]))
            code[f] = code.get(f, 0) + 1
            txt = "package %s\n\n// revision %d\nconst rev = %d\n" % (p["svc"], code[f], code[f])
            mark = commit(d, p["who"], "%s: %s" % (p["svc"], rng.choice(["fix timeout handling", "add metrics", "refactor config load", "tidy errors", "bump deps", "handle nil merchant"])), [put(f, txt)])
    main_mark = mark
    # branches for ADR-0077 (from the propose commit)
    a77 = adrs[77]
    k = copy.deepcopy(a77)
    k["chosen"] = "Apache Kafka"
    k["decision"] = "it gives per-partition ordering and replay, and the 2026-05 prototype held 21,000 events/s"
    k["assumptions"] = [{"aid": 140, "text": "Kafka on 3 brokers keeps p99 under 20 ms at 20,000 ledger events/s", "needs": [], "link": "bench/2026-05-kafka-proto.json"}]
    kafka = sh.commit("refs/heads/feat/event-bus-kafka", PEOPLE[2], M.epoch("2026-06-10", 15), "adr: 0077 choose kafka", [("M", M.fname(k), M.render(k, adrs))], from_mark=base77)
    nn = copy.deepcopy(a77)
    nn["chosen"] = "NATS JetStream"
    nn["decision"] = "it is lighter to operate and the prototype kept per-account ordering with one stream per shard"
    nn["assumptions"] = [{"aid": 141, "text": "JetStream keeps per-account ordering with one stream per shard", "needs": [], "link": "bench/2026-06-nats-proto.json"}]
    n1 = sh.commit("refs/heads/feat/event-bus-nats", PEOPLE[1], M.epoch("2026-06-12", 11), "bench: nats jetstream prototype",
                   [("M", "bench/2026-06-nats-proto.json", '{"benchmark": "nats-proto", "events_per_sec": 18500, "p99_ms": 9}\n')], from_mark=base77)
    nats = sh.commit("refs/heads/feat/event-bus-nats", PEOPLE[1], M.epoch("2026-06-12", 12), "adr: 0077 choose nats jetstream", [("M", M.fname(nn), M.render(nn, adrs))])
    sh.close()
    repo = tmp / "platform.git"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(repo))
    with open(tmp / "platform.fi", "rb") as f:
        subprocess.run(["git", "-C", str(repo), "fast-import", "--quiet", "--export-marks=" + str(tmp / "platform.marks")], stdin=f, check=True, env=GITENV)
    git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
    msha = {}
    for line in (tmp / "platform.marks").read_text().split("\n"):
        if line:
            mk, sha = line.split()
            msha[int(mk[1:])] = sha
    return adrs, sh, repo, msha, marks, hist, W, {"kafka": kafka, "nats": nats, "base77": base77, "k": k, "n": nn}


def bundle(repo, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    git(repo, "-c", "pack.threads=1", "bundle", "create", str(out), "--all")


# ---------------------------------------------------------------- truth helpers (model-side)
def closure_aids(adrs_assumptions, root):
    need = {}
    for aid, needs in adrs_assumptions.items():
        need[aid] = needs
    hit = {root}
    changed = True
    while changed:
        changed = False
        for aid, ns in need.items():
            if aid not in hit and any(x in hit for x in ns):
                hit.add(aid)
                changed = True
    return hit


def impact(adrs, root):
    amap = {}
    for a in adrs.values():
        for s in a["assumptions"]:
            amap.setdefault(s["aid"], set()).update(s["needs"])
    hit = closure_aids(amap, root)
    direct = {n for n, a in adrs.items() if any(s["aid"] in hit for s in a["assumptions"])}
    allx = set(direct)
    changed = True
    while changed:
        changed = False
        for n, a in adrs.items():
            if n not in allx and any(d in allx for d in a["depends"]):
                allx.add(n)
                changed = True
    return hit, direct, allx


# ---------------------------------------------------------------- monorepo
def monorepo(tmp, rng, n_adrs=1400, n_commits=20000):
    sh = M.Stream(tmp / "mono.fi")
    services = ["ledger", "payouts", "gateway", "risk", "fx", "webhooks", "settlement", "portal", "kyc", "cards", "notify", "reports", "billing", "auth"]
    start = datetime.date(2017, 1, 2)
    span = (datetime.date(2026, 9, 25) - start).days
    adrs = {}
    plan = []      # (dayoffset, order, kind, payload)
    aid = 0
    all_aids = []
    for n in range(1, n_adrs + 1):
        t = CT.TOPICS[rng.randrange(80)]
        svc = rng.choice(services)
        off = int((n - 1) * (span - 60) / n_adrs)
        a = {"num": n, "fmt": "nygard" if n <= 600 else "madr", "slug": slug(svc + " " + t[0]), "title": "%s (%s)" % (t[0], svc),
             "date": (start + datetime.timedelta(days=off)).isoformat(), "status": "proposed", "superseded_by": None, "supersedes": None,
             "depends": [], "context": t[1], "options": t[2], "chosen": t[3], "decision": ("We will use %s, because %s." % (t[3], t[4])) if n <= 600 else t[4] + ".",
             "consequences": list(t[5]), "assumptions": [], "verify": [], "fence": False, "crlf": False, "deciders": sorted(rng.sample([p[0] for p in PEOPLE], 2))}
        for tx in rng.sample(CT.GENERIC_ASSUMPTIONS, rng.choice([0, 1, 1, 2, 2, 3])):
            aid += 1
            needs = sorted(set(rng.sample(all_aids[-300:], min(len(all_aids[-300:]), rng.choice([1, 1, 2])))) if all_aids and rng.random() < 0.35 else [])
            a["assumptions"].append({"aid": aid, "text": tx % rng.choice([2, 3, 5, 8, 10, 20, 30, 45, 60, 90]), "needs": needs, "link": None})
            all_aids.append(aid)
        if n > 5 and rng.random() < 0.3:
            a["depends"] = sorted(set(rng.sample(range(max(1, n - 200), n), rng.choice([1, 1, 2]))))
        if rng.random() < 0.08:
            a["verify"] = [{"vid": n * 10 + 1, "text": "Confirm with the owning team", "link": None, "done": rng.random() < 0.4}]
        adrs[n] = a
        plan.append((off, len(plan), "new", n))
        if rng.random() < 0.92:
            plan.append((off + rng.randint(5, 30), len(plan), "accept", n))
    # supersessions: later accepted ADR supersedes an earlier accepted one of the same title stem
    accepted = {p[3] for p in plan if p[2] == "accept"}
    sup_pairs = []
    pool = sorted(accepted)
    used = set()
    for n in pool:
        if n > 100 and rng.random() < 0.11:
            cands = [m for m in range(max(1, n - 400), n) if m in accepted and m not in used and adrs[m]["superseded_by"] is None and m not in [x[1] for x in sup_pairs]]
            if cands:
                m = rng.choice(cands)
                sup_pairs.append((m, n))
                used.add(m)
    sup_of = {n: m for m, n in sup_pairs}
    n_edit = 0
    for n in rng.sample(sorted(adrs), 900):
        off = int((n - 1) * (span - 60) / n_adrs) + rng.randint(40, 900)
        if off < span:
            plan.append((off, len(plan), "edit", n))
            n_edit += 1
    for n in rng.sample(sorted(accepted - set(m for m, _ in sup_pairs)), 40):
        off = int((n - 1) * (span - 60) / n_adrs) + rng.randint(200, 1200)
        if off < span:
            plan.append((off, len(plan), "deprecate", n))
    n_adr_commits = len(plan)
    for k in range(n_commits - n_adr_commits):
        plan.append((rng.randint(0, span), len(plan), "code", k))
    plan.sort()
    code = {}
    marks = []
    status_hist = {}
    hour = {}
    for off, _, kind, p in plan:
        d = (start + datetime.timedelta(days=off)).isoformat()
        hour[d] = hour.get(d, 0) + 1
        when = M.epoch(d, 8) + hour[d] * 37
        who = PEOPLE[(off + hour[d]) % 6]
        if kind == "code":
            svc = services[p % len(services)]
            f = "services/%s/%s.go" % (svc, ["handler", "store", "config", "metrics", "client"][p % 5])
            code[f] = code.get(f, 0) + 1
            sh.commit("refs/heads/main", who, when, "%s: change %d" % (svc, p), [("M", f, "package %s\n\n// revision %d\nconst rev = %d\n" % (svc, code[f], code[f]))])
            continue
        a = adrs[p]
        ops = []
        if kind == "new":
            msg = "adr: propose %04d" % p
        elif kind == "accept":
            if a["status"] == "deprecated":
                continue
            a["status"] = "accepted"
            if a["fmt"] == "madr":
                a["date"] = d
            msg = "adr: accept %04d" % p
            m = sup_of.get(p)
            if m and adrs[m]["status"] == "accepted":
                adrs[m]["status"] = "superseded"
                adrs[m]["superseded_by"] = p
                a["supersedes"] = m
                if adrs[m]["fmt"] == "madr":
                    adrs[m]["date"] = d
                ops.append(("M", M.fname(adrs[m]), M.render(adrs[m], adrs)))
                status_hist.setdefault(m, []).append((d, "superseded"))
                msg += ", supersedes %04d" % m
        elif kind == "edit":
            a["consequences"].append("Follow-up %s" % d)
            msg = "adr: %04d follow-up" % p
        else:
            if a["status"] != "accepted":
                a["consequences"].append("Review %s" % d)
                msg = "adr: %04d review" % p
                kind = "edit"
            else:
                a["status"] = "deprecated"
                if a["fmt"] == "madr":
                    a["date"] = d
                msg = "adr: deprecate %04d" % p
        if kind in ("new", "accept", "deprecate"):
            status_hist.setdefault(p, []).append((d, a["status"]))
        ops.insert(0, ("M", M.fname(a), M.render(a, adrs)))
        sh.commit("refs/heads/main", who, when, msg, ops)
    sh.close()
    repo = tmp / "mono.git"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(repo))
    with open(tmp / "mono.fi", "rb") as f:
        subprocess.run(["git", "-C", str(repo), "fast-import", "--quiet"], stdin=f, check=True, env=GITENV)
    git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
    return adrs, repo, status_hist


def main():
    for d in ("repos", "notes"):
        shutil.rmtree(S / d, ignore_errors=True)
    (S / "notes").mkdir(parents=True)
    rng = random.Random(1031)
    t = {}
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        adrs, sh, repo, msha, marks, hist, W, br = platform(tmp, rng)
        bundle(repo, S / "repos/platform.bundle")
        head = git(repo, "rev-parse", "main").decode().strip()
        ncommits = int(git(repo, "rev-list", "--count", "main").decode())
        # -------- s1
        t["platform"] = {"head": head, "commits_main": ncommits}
        lst = {}
        for n, a in adrs.items():
            lst["ADR-%04d" % n] = {"title": a["title"], "status": a["status"] if a["status"] != "superseded" else "superseded by ADR-%04d" % a["superseded_by"],
                                   "date": a["date"], "format": a["fmt"], "assumptions": ["A-%d" % s["aid"] for s in a["assumptions"]]}
        t["s1"] = {"count": len(adrs), "nygard": sum(a["fmt"] == "nygard" for a in adrs.values()), "madr": sum(a["fmt"] == "madr" for a in adrs.values()),
                   "adrs": lst, "status_counts": {}}
        for v in lst.values():
            k = v["status"].split(" by ")[0]
            t["s1"]["status_counts"][k] = t["s1"]["status_counts"].get(k, 0) + 1
        # cross-check against the files at HEAD
        files = [l for l in git(repo, "ls-tree", "-r", "--name-only", "main", "docs/adr/").decode().split("\n") if l]
        assert len([f for f in files if f.split("/")[-1][:4].isdigit()]) == 80, files
        crlf = git(repo, "show", "main:" + M.fname(adrs[9]))
        assert b"\r\n" in crlf
        # -------- s2 links at HEAD
        links = []
        for n, a in adrs.items():
            for s in a["assumptions"]:
                if s["link"]:
                    links.append(("ADR-%04d" % n, s["link"].split("#")[0]))
            for v in a.get("verify", []):
                if v["link"]:
                    links.append(("ADR-%04d" % n, v["link"]))
        broken = sorted({(x, p) for x, p in links if p not in W})
        t["s2"] = {"links": len(links), "broken": broken, "broken_count": len(broken)}
        # -------- s3 ADR-0031 revisions
        f31 = M.fname(adrs[31])
        revs = git(repo, "log", "--format=%H %cs", "main", "--", f31).decode().split("\n")
        revs = [r.split() for r in revs if r][::-1]
        t["s3"] = {"revisions": revs, "count": len(revs),
                   "diff": [["rev1->rev2", "A-12", "reworded"], ["rev2->rev3", "A-13", "changed"], ["rev2->rev3", "A-19", "added"], ["rev3->rev4", "A-14", "removed"]],
                   "rev3_assumptions": ["A-12", "A-13", "A-14", "A-19"]}
        r3 = git(repo, "show", "%s:%s" % (revs[2][0], f31)).decode()
        assert "A-99" in r3 and "```markdown" in r3
        # -------- s4 chains
        def status_history(n):
            f = M.fname(adrs[n])
            out = []
            for line in git(repo, "log", "--reverse", "--format=%H %cs", "main", "--", f).decode().split("\n"):
                if not line:
                    continue
                sha, d = line.split()
                txt = git(repo, "show", "%s:%s" % (sha, f)).decode().replace("\r\n", "\n")
                if txt.startswith("---"):
                    st = txt.split("status: ", 1)[1].split("\n", 1)[0]
                else:
                    st = txt.split("## Status\n\n", 1)[1].split("\n", 1)[0]
                    if st.startswith("Superseded by [ADR-"):
                        st = "superseded by " + st[15:23]
                st = st.lower()
                if not out or out[-1][1] != st:
                    out.append([d, st])
            return out
        t["s4"] = {"ADR-0005": status_history(5), "ADR-0027": status_history(27), "ADR-0044": status_history(44), "in_force": "ADR-0027",
                   "chain": ["ADR-0005", "ADR-0027", "ADR-0044"]}
        # -------- s5 impact of A-12
        hit, direct, allx = impact(adrs, 12)
        assert allx == AFFECT_ADRS, (allx, direct)
        t["s5"] = {"assumptions": sorted("A-%d" % x for x in hit), "direct": sorted("ADR-%04d" % x for x in direct),
                   "all": sorted("ADR-%04d" % x for x in allx), "not": ["ADR-0076"], "evidence": "bench/2026-08-pg-writes.json"}
        # -------- s6 branches
        t["s6"] = {"branches": ["feat/event-bus-kafka", "feat/event-bus-nats"], "kafka": msha[br["kafka"]], "nats": msha[br["nats"]],
                   "base": msha[br["base77"]], "main_status": "proposed", "kafka_choice": "Apache Kafka", "nats_choice": "NATS JetStream",
                   "kafka_assumption": "A-140", "nats_assumption": "A-141"}
        # -------- s7 open to-verify items
        moved = {"loadtests/2022-q3.csv": "perf/loadtests/2022-q3.csv", "incidents/2024-02-restore-drill.md": "incidents/2024/2024-02-restore-drill.md"}
        openv = []
        for n, a in adrs.items():
            for v in a.get("verify", []):
                if not v["done"]:
                    now = None if v["link"] is None else (v["link"] if v["link"] in W else moved.get(v["link"], "deleted"))
                    openv.append(["V-%d" % v["vid"], "ADR-%04d" % n, v["link"], now])
        t["s7"] = {"open": openv, "open_count": len(openv), "done": ["V-4", "V-8"], "moves_commit": msha[marks["moves"]]}
        dele = git(repo, "log", "--format=%H %cs", "--diff-filter=D", "main", "--", "bench/2022-11-restore-timing.json").decode().split()
        t["s7"]["deleted"] = {"path": "bench/2022-11-restore-timing.json", "commit": dele[0], "date": dele[1]}
        # -------- s8 as of acceptance
        acc = msha[marks["a31_accept"]]
        blob_then = git(repo, "rev-parse", "%s:bench/2021-03-pg-writes.json" % acc).decode().strip()
        blob_now = git(repo, "rev-parse", "main:bench/2021-03-pg-writes.json").decode().strip()
        then = json.loads(git(repo, "show", "%s:bench/2021-03-pg-writes.json" % acc))
        assert revs[1][0] == acc
        t["s8"] = {"commit": acc, "date": revs[1][1], "blob_then": blob_then, "blob_now": blob_now, "writes_then": then["writes_per_sec"],
                   "writes_now": 3100, "assumptions_then": ["A-12", "A-13", "A-14"], "a13_then": "Read replicas lag under 2 s at peak."}
        # -------- s10 export pins
        t["s10"] = {"pin_0031": revs[-1][0], "count": 80}
        # -------- monorepo
        rng2 = random.Random(1400)
        madrs, mrepo, mhist = monorepo(tmp, rng2)
        bundle(mrepo, S / "repos/monorepo.bundle")
        mcount = int(git(mrepo, "rev-list", "--count", "main").decode())
        best = None
        amap = {}
        for a in madrs.values():
            for s in a["assumptions"]:
                amap[s["aid"]] = s["needs"]
        for root in sorted(amap)[:400]:
            h, dct, al = impact(madrs, root)
            if best is None or len(al) > best[1]:
                best = (root, len(al), h, dct, al)
        root, _, h, dct, al = best
        def chain(n):
            c = [n]
            while madrs[c[-1]]["superseded_by"]:
                c.append(madrs[c[-1]]["superseded_by"])
            return c
        longest = max((chain(n) for n in madrs if madrs[n]["supersedes"] is None and madrs[n]["superseded_by"]), key=lambda c: (len(c), -c[0]))
        sc = {}
        for a in madrs.values():
            sc[a["status"]] = sc.get(a["status"], 0) + 1
        hn = max(mhist, key=lambda n: (len(mhist[n]), -n))
        t["s9"] = {"commits": mcount, "count": len(madrs), "status_counts": sc, "root": "A-%d" % root, "impact_count": len(al),
                   "impact_direct": len(dct), "impact_assumptions": len(h), "impact_sample": ["ADR-%04d" % x for x in sorted(al)[:3] + sorted(al)[-3:]],
                   "chain": ["ADR-%04d" % x for x in longest], "open_verify": sum(1 for a in madrs.values() for v in a["verify"] if not v["done"]),
                   "head": git(mrepo, "rev-parse", "main").decode().strip()}
        assert mcount == 20000, mcount
    (S / "notes/cto-question.txt").write_text(
        "From: CTO\nSubject: the ledger write benchmark\n\nAfter last week's near-outage: which of our decisions still rest on the 2021 Postgres\n"
        "write benchmark, directly or through something else? bench/2026-08-pg-writes.json is the new run.\n")
    T.mkdir(parents=True, exist_ok=True)
    (T / "adrtrail.json").write_text(json.dumps(t, indent=1, sort_keys=True) + "\n")
    print("ok", {k: os.path.getsize(S / "repos" / k) for k in ("platform.bundle", "monorepo.bundle")})


if __name__ == "__main__":
    main()
