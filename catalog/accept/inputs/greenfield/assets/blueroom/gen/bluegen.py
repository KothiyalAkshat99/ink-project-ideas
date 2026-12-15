"""blueroom asset generator: the detection team's rule sets (v12, v13), scenario packs (v1, v2), the pilot notes and
the format documents the persona wrote, plus fixed check-time worlds (events + labels) in the documented world format
and truth computed by a reference rule evaluator and query engine. Deterministic (random.Random seeds, no clock, no
network). Stdlib only. From the assets folder:
    python3 -I gen/bluegen.py"""
import csv
import io
import json
import os
import random
import re
import shutil
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def csvt(header, rows):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\n")
    wr.writerow(header)
    wr.writerows(rows)
    return b.getvalue()


# ------------------------------------------------------------------------------------------- the fictional company
SITES = ["HAM", "ROT", "GDN"]          # Tidemark Freight: Hamburg-like hub, Rotterdam-like port, Gdansk-like depot (fictional codes)
DEPTS = ["finance", "ops", "it", "sales", "hr", "dispatch"]
FIRST = ["ana", "ben", "cai", "dee", "eli", "fay", "gus", "hal", "ida", "jon", "kim", "lea", "max", "nia", "oto", "pia",
         "raf", "sol", "tom", "uma", "vic", "wes", "yan", "zoe"]
ADMIN_TOOLS = ["psexec.exe", "powershell.exe", "rclone.exe", "wmic.exe"]


def company(rng, n_hosts=60):
    users, hosts = [], []
    for i in range(n_hosts - 6):
        site = SITES[i % 3]
        dept = DEPTS[i % len(DEPTS)]
        u = f"u{1000 + i}"
        users.append(dict(user=u, dept=dept, site=site, name=f"{rng.choice(FIRST)}.{rng.choice(FIRST)}"))
        hosts.append(dict(host=f"{site.lower()}-ws-{i:03d}", kind="workstation", owner=u, site=site, ip=f"10.{SITES.index(site) + 1}.{i // 50}.{10 + i % 50}"))
    for j, (name, kind) in enumerate([("dc01", "dc"), ("dc02", "dc"), ("fs01", "file"), ("mail01", "mail"), ("erp01", "app"), ("jump01", "admin")]):
        hosts.append(dict(host=f"ham-{name}", kind=kind, owner=None, site="HAM", ip=f"10.1.9.{10 + j}"))
    admins = [u["user"] for u in users if u["dept"] == "it"][:3]
    return users, hosts, admins


DOMAINS = ["mail.tidemark-freight.example", "erp.tidemark-freight.example", "updates.vendorsoft.example", "cdn.tilecloud.example",
           "maps.routeplan.example", "news.harbourdaily.example", "login.officesuite.example", "files.sharebox.example"]
PROCS = [("explorer.exe", "outlook.exe", ""), ("explorer.exe", "chrome.exe", "--profile-directory=Default"),
         ("explorer.exe", "excel.exe", ""), ("explorer.exe", "winword.exe", ""), ("services.exe", "svchost.exe", "-k netsvcs"),
         ("explorer.exe", "teams.exe", ""), ("svchost.exe", "taskhostw.exe", "")]


def rhythm(h, weekday):
    base = [1, 1, 1, 1, 1, 2, 4, 9, 14, 15, 14, 12, 10, 13, 14, 13, 11, 8, 5, 3, 2, 2, 1, 1][h]
    return base * (1 if weekday < 5 else .25)


def background(rng, users, hosts, admins, day, per_day, lookalikes=False):
    ev = []
    ws = [h for h in hosts if h["kind"] == "workstation"]
    owner = {h["owner"]: h for h in ws}
    weights = [rhythm(h, day.weekday()) for h in range(24)]
    for _ in range(per_day):
        hr = rng.choices(range(24), weights=weights)[0]
        ts = day + timedelta(hours=hr, seconds=rng.random() * 3600)
        u = rng.choice(users)
        h = owner[u["user"]]
        t = rng.choices(["auth", "dns", "fw", "proc"], weights=[2, 5, 4, 3])[0]
        if t == "auth":
            dc = rng.choice(["ham-dc01", "ham-dc02"])
            ok = rng.random() > .04
            ev.append(dict(ts=ts, type="auth", host=dc, user=u["user"], src_ip=h["ip"], outcome="success" if ok else "failure",
                           method=rng.choice(["kerberos", "kerberos", "kerberos", "ntlm"]), target_host=rng.choice(["ham-fs01", "ham-erp01", "ham-mail01", h["host"]])))
        elif t == "dns":
            ev.append(dict(ts=ts, type="dns", host=h["host"], user=u["user"], query=rng.choice(DOMAINS), qtype="A", answer=f"198.51.100.{rng.randrange(1, 250)}"))
        elif t == "fw":
            ev.append(dict(ts=ts, type="fw", host=h["host"], user=u["user"], src_ip=h["ip"], dst_ip=f"203.0.113.{rng.randrange(1, 250)}",
                           dst_port=rng.choice([443, 443, 443, 80, 53, 993]), action="allow" if rng.random() > .02 else "deny", bytes=rng.randrange(400, 900000)))
        else:
            parent, image, cmd = rng.choice(PROCS)
            ev.append(dict(ts=ts, type="proc", host=h["host"], user=u["user"], parent=parent, image=image, cmd=f"{image} {cmd}".strip(), pid=rng.randrange(1000, 65000)))
    if lookalikes:
        # admins using the same tools the storylines use, legitimately, from the jump host
        for _ in range(12):
            a = rng.choice(admins)
            ts = day + timedelta(hours=rng.randrange(8, 18), seconds=rng.random() * 3600)
            tool = rng.choice(ADMIN_TOOLS)
            tgt = rng.choice(ws)["host"]
            cmd = {"psexec.exe": f"psexec.exe \\\\{tgt} -s ipconfig /all", "powershell.exe": "powershell.exe -File C:\\it\\inventory.ps1",
                   "rclone.exe": "rclone.exe sync D:\\backup remote:it-backup", "wmic.exe": f"wmic.exe /node:{tgt} os get caption"}[tool]
            ev.append(dict(ts=ts, type="proc", host="ham-jump01", user=a, parent="cmd.exe", image=tool, cmd=cmd, pid=rng.randrange(1000, 65000)))
    return ev


# ------------------------------------------------------------------------------------------- scenarios (pack v1/v2)
def storyline(rng, name, users, hosts, day0, pack=1):
    """returns list of (step_no, step_name, event). Mirrors samples/scenarios/<name>.scn."""
    out = []
    ws = [h for h in hosts if h["kind"] == "workstation"]
    owner = {h["owner"]: h for h in ws}
    if name == "phish-to-staging":
        u = rng.choice([x for x in users if x["dept"] == "finance"])
        h = owner[u["user"]]
        t = day0 + timedelta(hours=9, seconds=rng.random() * 7200)
        out.append((1, "phishing attachment", dict(ts=t, type="proc", host=h["host"], user=u["user"], parent="outlook.exe", image="winword.exe",
                                                   cmd=f"WINWORD.EXE /n C:\\Users\\{u['user']}\\Downloads\\Invoice_{rng.randrange(1000, 9999)}.docm", pid=rng.randrange(1000, 65000))))
        t += timedelta(seconds=rng.randrange(20, 90) + rng.random())
        out.append((1, "phishing attachment", dict(ts=t, type="proc", host=h["host"], user=u["user"], parent="winword.exe", image="powershell.exe",
                                                   cmd="powershell.exe -nop -w hidden -enc SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoA", pid=rng.randrange(1000, 65000))))
        t += timedelta(seconds=rng.randrange(5, 30) + rng.random())
        out.append((1, "phishing attachment", dict(ts=t, type="dns", host=h["host"], user=u["user"], query="cdn-update.tilecloud-sync.example", qtype="A", answer="192.0.2.77")))
        t += timedelta(minutes=rng.randrange(20, 120), seconds=rng.random() * 60)
        for k in range(12 if pack == 1 else 8):
            out.append((2, "credential use", dict(ts=t + timedelta(seconds=k * rng.randrange(3, 9) + rng.random()), type="auth", host="ham-dc01",
                                                   user=rng.choice([x["user"] for x in users if x["dept"] == "finance"]), src_ip=h["ip"], outcome="failure", method="ntlm", target_host="ham-fs01")))
        t += timedelta(minutes=rng.randrange(10, 40), seconds=rng.random() * 60)
        tgt = rng.choice([x for x in ws if x["site"] == h["site"] and x["host"] != h["host"]])
        tool = "psexec.exe" if pack == 1 else "wmic.exe"
        out.append((3, "lateral movement", dict(ts=t, type="proc", host=h["host"], user=u["user"], parent="cmd.exe", image=tool,
                                                cmd=f"{tool} \\\\{tgt['host']} -s cmd.exe /c whoami" if pack == 1 else f"wmic.exe /node:{tgt['host']} process call create cmd.exe", pid=rng.randrange(1000, 65000))))
        out.append((3, "lateral movement", dict(ts=t + timedelta(seconds=1.4), type="fw", host=h["host"], user=u["user"], src_ip=h["ip"], dst_ip=tgt["ip"],
                                                dst_port=445 if pack == 1 else 135, action="allow", bytes=rng.randrange(2000, 9000))))
        t += timedelta(hours=rng.randrange(1, 4), seconds=rng.random() * 600)
        out.append((4, "staging", dict(ts=t, type="proc", host=tgt["host"], user=u["user"], parent="cmd.exe", image="rclone.exe",
                                       cmd="rclone.exe copy C:\\Finance remote:bkp-0193 --transfers 8", pid=rng.randrange(1000, 65000))))
        for k in range(3):
            out.append((4, "staging", dict(ts=t + timedelta(seconds=30 + k * 47.3), type="fw", host=tgt["host"], user=u["user"], src_ip=tgt["ip"],
                                           dst_ip="192.0.2.88", dst_port=443, action="allow", bytes=rng.randrange(40_000_000, 90_000_000))))
    elif name == "password-spray":
        t = day0 + timedelta(hours=2, seconds=rng.random() * 3600)
        src = "10.3.0.250"
        n = 40 if pack == 1 else 25
        for k in range(n):
            out.append((1, "spray", dict(ts=t + timedelta(seconds=k * (6 if pack == 1 else 31) + rng.random()), type="auth", host="ham-dc02",
                                         user=rng.choice(users)["user"], src_ip=src, outcome="failure", method="ntlm", target_host="ham-mail01")))
        u = rng.choice(users)
        out.append((2, "valid login", dict(ts=t + timedelta(seconds=n * 6 + 40.2), type="auth", host="ham-dc02", user=u["user"], src_ip=src,
                                           outcome="success", method="ntlm", target_host="ham-mail01")))
    elif name == "dns-tunnel":
        u = rng.choice(users)
        h = owner[u["user"]]
        t = day0 + timedelta(hours=14, seconds=rng.random() * 3600)
        for k in range(30):
            sub = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(rng.randrange(30, 48)))
            out.append((1, "beacon", dict(ts=t + timedelta(seconds=k * 20 + rng.random() * 3), type="dns", host=h["host"], user=u["user"],
                                          query=f"{sub}.t.cargoquote.example", qtype="TXT", answer="")))
    return out


def scenario_text(name, pack):
    if name == "phish-to-staging":
        return f"""scenario phish-to-staging v{pack}
# a finance user opens a macro document, credentials are tried against the file server, the attacker moves to a
# colleague's workstation and stages finance data to an external host
actor victim = user(dept=finance)
actor peer = workstation(site=$victim.site, not=$victim.host)
step 1 "phishing attachment" at day 1 09:00..11:00
  proc host=$victim.host parent=outlook.exe image=winword.exe cmd="WINWORD.EXE /n C:\\Users\\$victim\\Downloads\\Invoice_{{n4}}.docm"
  proc host=$victim.host parent=winword.exe image=powershell.exe cmd="powershell.exe -nop -w hidden -enc {{b64}}" after 20s..90s
  dns host=$victim.host query=cdn-update.tilecloud-sync.example after 5s..30s
step 2 "credential use" after 20m..2h
  auth host=ham-dc01 user=user(dept=finance) src_ip=$victim.ip outcome=failure method=ntlm target_host=ham-fs01 repeat {12 if pack == 1 else 8} every 3s..9s
step 3 "lateral movement" after 10m..40m
  proc host=$victim.host parent=cmd.exe image={"psexec.exe" if pack == 1 else "wmic.exe"} cmd="{"psexec.exe \\\\\\\\$peer -s cmd.exe /c whoami" if pack == 1 else "wmic.exe /node:$peer process call create cmd.exe"}"
  fw host=$victim.host dst_ip=$peer.ip dst_port={445 if pack == 1 else 135} action=allow after 1s..2s
step 4 "staging" after 1h..4h
  proc host=$peer parent=cmd.exe image=rclone.exe cmd="rclone.exe copy C:\\Finance remote:bkp-{{n4}} --transfers 8"
  fw host=$peer dst_ip=192.0.2.88 dst_port=443 action=allow bytes=40M..90M repeat 3 every 47s
"""
    if name == "password-spray":
        return f"""scenario password-spray v{pack}
# one internal address tries many accounts against the mail service, then one login succeeds
step 1 "spray" at day 1 02:00..03:00
  auth host=ham-dc02 user=user(any) src_ip=10.3.0.250 outcome=failure method=ntlm target_host=ham-mail01 repeat {40 if pack == 1 else 25} every {"6s" if pack == 1 else "31s"}
step 2 "valid login" after 40s
  auth host=ham-dc02 user=user(any) src_ip=10.3.0.250 outcome=success method=ntlm target_host=ham-mail01
"""
    return f"""scenario dns-tunnel v{pack}
# a workstation beacons over long TXT queries to one domain
actor victim = user(any)
step 1 "beacon" at day 2 14:00..15:00
  dns host=$victim.host query={{rand30..48}}.t.cargoquote.example qtype=TXT repeat 30 every 20s..23s
"""


# ------------------------------------------------------------------------------------------- rules
def rules_v12():
    R = []
    R.append(("R-0101", "Office application spawns a shell", "proc", {"sel": {"parent|endswith": ["winword.exe", "excel.exe"], "image|endswith": ["powershell.exe", "cmd.exe"]}}, "sel"))
    R.append(("R-0102", "Encoded PowerShell", "proc", {"sel": {"image|endswith": "powershell.exe", "cmd|contains": "-enc"}}, "sel"))
    R.append(("R-0140", "PsExec use", "proc", {"sel": {"image|endswith": "psexec.exe"}}, "sel"))
    R.append(("R-0141", "PsExec use outside the jump host", "proc", {"sel": {"image|endswith": "psexec.exe"}, "jump": {"host": "ham-jump01"}}, "sel and not jump"))
    R.append(("R-0177", "Rclone copy to remote", "proc", {"sel": {"image|endswith": "rclone.exe", "cmd|contains": "remote:"}}, "sel"))
    R.append(("R-0203", "Many NTLM failures from one source", "auth", {"sel": {"outcome": "failure", "method": "ntlm"}}, "sel | count() by src_ip > 10 within 5m"))
    R.append(("R-0204", "NTLM success after failures", "auth", {"sel": {"outcome": "success", "method": "ntlm", "src_ip|startswith": "10.3.0."}}, "sel"))
    R.append(("R-0310", "Long TXT queries", "dns", {"sel": {"qtype": "TXT", "query|contains": ".t."}}, "sel | count() by host > 20 within 15m"))
    R.append(("R-0311", "Known staging address", "fw", {"sel": {"dst_ip": ["192.0.2.88", "192.0.2.77"]}}, "sel"))
    R.append(("R-0312", "SMB to a workstation", "fw", {"sel": {"dst_port": "445", "dst_ip|startswith": ["10.1.", "10.2.", "10.3."]}}, "sel"))
    R.append(("R-0400", "WMIC remote process", "proc", {"sel": {"image|endswith": "wmic.exe", "cmd|contains": "/node:"}}, "sel"))
    R.append(("R-0401", "DNS to look-alike update domain", "dns", {"sel": {"query|contains": "tilecloud-sync"}}, "sel"))
    return R


def rules_v13():
    R = {r[0]: r for r in rules_v12()}
    # the change under review: tune noisy rules
    R["R-0140"] = ("R-0140", "PsExec use (not from IT)", "proc", {"sel": {"image|endswith": "psexec.exe"}, "it": {"user": ["u1002", "u1008", "u1014"]}}, "sel and not it")
    R["R-0203"] = ("R-0203", "Many NTLM failures from one source", "auth", {"sel": {"outcome": "failure", "method": "ntlm"}}, "sel | count() by src_ip > 25 within 5m")
    R["R-0400"] = ("R-0400", "WMIC remote process (not from the jump host)", "proc", {"sel": {"image|endswith": "wmic.exe", "cmd|contains": "/node:"}, "jump": {"host": "ham-jump01"}}, "sel and not jump")
    del R["R-0401"]
    R["R-0402"] = ("R-0402", "Macro document opened from Downloads", "proc", {"sel": {"image|endswith": "winword.exe", "cmd|contains": "\\Downloads\\", "cmd|endswith": ".docm"}}, "sel")
    return [R[k] for k in sorted(R)]


def yml_val(v):
    if isinstance(v, list):
        return "[" + ", ".join(yml_val(x) for x in v) + "]"
    s = str(v)
    return "'" + s.replace("'", "''") + "'" if any(c in s for c in ":#\\[]{}, ") or s.isdigit() else s


def rule_yaml(r):
    rid, title, src, det, cond = r
    L = [f"id: {rid}", f"title: {title}", f"logsource: {src}", "detection:"]
    for name, fields in det.items():
        L.append(f"  {name}:")
        for k, v in fields.items():
            L.append(f"    {k}: {yml_val(v)}")
    L.append(f"  condition: {yml_val(cond) if ':' in cond else cond}")
    return "\n".join(L) + "\n"


def match_sel(ev, fields):
    for key, val in fields.items():
        f, _, mod = key.partition("|")
        got = str(ev.get(f, "")).lower()
        vals = [str(x).lower() for x in (val if isinstance(val, list) else [val])]
        ok = False
        for v in vals:
            if (mod == "" and got == v) or (mod == "contains" and v in got) or (mod == "startswith" and got.startswith(v)) or (mod == "endswith" and got.endswith(v)):
                ok = True
        if not ok:
            return False
    return True


def run_rule(r, events):
    """-> list of alerts: (alert_event, covered_events)"""
    rid, title, src, det, cond = r
    base, _, agg = cond.partition("|")
    toks = base.split()
    alerts = []

    def boolean(ev):
        val, op, neg = None, None, False
        for t in toks:
            if t in ("and", "or"):
                op = t
                continue
            if t == "not":
                neg = True
                continue
            v = match_sel(ev, det[t])
            if neg:
                v, neg = not v, False
            val = v if val is None else (val and v if op == "and" else val or v)
        return val
    hits = [e for e in events if e["type"] == src and boolean(e)]
    if not agg.strip():
        return [(e, [e]) for e in hits]
    m = re.match(r"\s*count\(\) by (\w+) > (\d+) within (\d+)m", agg)
    field, n, win = m.group(1), int(m.group(2)), int(m.group(3))
    dq = {}
    for e in hits:
        k = e.get(field)
        q = [x for x in dq.get(k, []) if (e["ts"] - x["ts"]) <= timedelta(minutes=win)]
        q.append(e)
        if len(q) > n:
            alerts.append((e, q))
            q = []
        dq[k] = q
    return alerts


def score(rules, events, labels, steps):
    caught = {s: set() for s in steps}
    fp = {}
    for r in rules:
        for e, cov in run_rule(r, events):
            ls = {labels[x["id"]] for x in cov if x["id"] in labels}
            for s in ls:
                caught[s].add(r[0])
            if not ls:
                d = e["ts"].date().isoformat()
                fp[(d, r[0])] = fp.get((d, r[0]), 0) + 1
    return caught, fp


# ------------------------------------------------------------------------------------------- worlds
def fmt_ts(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z"


def build_world(seed, days, scen, pack, per_day, lookalikes, out):
    rng = random.Random(seed)
    users, hosts, admins = company(rng)
    events = []
    d0 = datetime(2026, 3, 2)
    for d in range(days):
        events += background(rng, users, hosts, admins, d0 + timedelta(days=d), per_day, lookalikes)
    labels = {}
    steps = []
    for name, day in scen:
        for sn, sname, ev in storyline(rng, name, users, hosts, d0 + timedelta(days=day - 1), pack):
            ev["_label"] = (name, sn, sname)
            events.append(ev)
            if (name, sn, sname) not in steps:
                steps.append((name, sn, sname))
    events.sort(key=lambda e: (e["ts"], e["type"], e["host"]))
    for i, e in enumerate(events, 1):
        e["id"] = f"e{i:07d}"
        if "_label" in e:
            labels[e["id"]] = e.pop("_label")
    if out:
        by_day = {}
        for e in events:
            rec = {"id": e["id"], "ts": fmt_ts(e["ts"])}
            rec.update({k: v for k, v in e.items() if k not in ("id", "ts")})
            by_day.setdefault(e["ts"].date().isoformat(), []).append(json.dumps(rec, sort_keys=False))
        for d, lines in by_day.items():
            w(f"{out}/events/{d}.jsonl", "\n".join(lines) + "\n")
        w(f"{out}/labels.csv", csvt(["event_id", "scenario", "step", "step_name"], [[i, a, b, c] for i, (a, b, c) in sorted(labels.items())]))
        w(f"{out}/world.json", json.dumps({"format": "blueroom-world 1", "company": "Tidemark Freight", "seed": seed, "days": days,
                                           "start": "2026-03-02", "scenario_pack": f"v{pack}", "scenarios": [s for s, _ in scen]}, indent=1) + "\n")
        w(f"{out}/hosts.csv", csvt(["host", "kind", "owner", "site", "ip"], [[h["host"], h["kind"], h["owner"] or "", h["site"], h["ip"]] for h in hosts]))
    return events, labels, steps


def matrix_rows(caught, steps):
    return [[s[0], s[1], " ".join(sorted(caught[s]))] for s in steps]


def query(events, typ, where, by, bucket=None):
    out = {}
    for e in events:
        if e["type"] != typ:
            continue
        if not all(str(e.get(f)) == v for f, v in where):
            continue
        key = tuple(str(e.get(b)) for b in by)
        if bucket:
            t = e["ts"]
            t = t.replace(minute=(t.minute // bucket) * bucket, second=0, microsecond=0)
            key = (t.strftime("%Y-%m-%dT%H:%M"),) + key
        out[key] = out.get(key, 0) + 1
    rows = sorted(out.items(), key=lambda x: (-x[1], x[0])) if not bucket else sorted(out.items())
    return [list(k) + [v] for k, v in rows]


def main():
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    facts = {}
    scen = [("phish-to-staging", 1), ("password-spray", 2), ("dns-tunnel", 2)]
    # samples: scenario pack v1 and v2, rule sets v12 and v13, docs, notes
    for pack in (1, 2):
        for name, _ in scen:
            w(f"{SAM}/scenarios/pack-v{pack}/{name}.scn", scenario_text(name, pack))
    w(f"{SAM}/scenarios/pack-v2/PACK", "pack tidemark-core\nversion 2\nrequires: workstation-dns, fw-internal\nchanges: lateral movement over WMI instead of PsExec; slower spray (31 s); fewer credential attempts\n")
    for tag, rs in (("v12", rules_v12()), ("v13", rules_v13())):
        for r in rs:
            w(f"{SAM}/rules/{tag}/{r[0]}.yml", rule_yaml(r))
    # check-time worlds
    ev_a, lab_a, steps_a = build_world(5151, 2, scen, 1, 9000, True, f"{CHK}/worlds/world-A")
    ev_c, lab_c, steps_c = build_world(5151, 2, scen, 2, 9000, True, f"{CHK}/worlds/world-C")
    ev_n, lab_n, steps_n = build_world(6262, 2, scen, 1, 9000, False, f"{CHK}/worlds/world-N")
    MH = ["scenario", "step", "caught_by"]
    FH = ["date", "rule", "false_positives"]
    res = {}
    for tag, rs in (("v12", rules_v12()), ("v13", rules_v13())):
        for wn, (ev, lab, st) in (("A", (ev_a, lab_a, steps_a)), ("C", (ev_c, lab_c, steps_c)), ("N", (ev_n, lab_n, steps_n))):
            labels = {i: l for i, l in lab.items()}
            caught, fp = score(rs, ev, labels, st)
            res[(tag, wn)] = (caught, fp, st)
            w(f"{TRU}/score/{tag}_world-{wn}_matrix.csv", csvt(MH, matrix_rows(caught, st)))
            w(f"{TRU}/score/{tag}_world-{wn}_fp.csv", csvt(FH, [[d, r, n] for (d, r), n in sorted(fp.items())]))
    # s6 regression v13 against baseline v12 on world A
    ca, fa, st = res[("v12", "A")]
    cb, fb, _ = res[("v13", "A")]
    diff = []
    for s in st:
        if ca[s] and not cb[s]:
            diff.append([s[0], s[1], "lost", " ".join(sorted(ca[s]))])
        elif cb[s] and not ca[s]:
            diff.append([s[0], s[1], "gained", " ".join(sorted(cb[s]))])
    w(f"{TRU}/s6/regression_steps.csv", csvt(["scenario", "step", "change", "rules"], diff))
    keys = sorted(set(fa) | set(fb))
    w(f"{TRU}/s6/regression_fp.csv", csvt(["date", "rule", "baseline", "current", "delta"],
                                           [[d, r, fa.get((d, r), 0), fb.get((d, r), 0), fb.get((d, r), 0) - fa.get((d, r), 0)] for d, r in keys if fa.get((d, r), 0) != fb.get((d, r), 0)]))
    # per-rule coverage change as a by-product (s10 pack diff): which rules' caught steps differ between pack v1 and v2 worlds
    pd = []
    for r in rules_v13():
        s1 = {(s[0], s[1]) for s in st if r[0] in res[("v13", "A")][0][s]}
        s2 = {(s[0], s[1]) for s in res[("v13", "C")][2] if r[0] in res[("v13", "C")][0][s]}
        if s1 != s2:
            pd.append([r[0], " ".join(f"{a}#{b}" for a, b in sorted(s1)), " ".join(f"{a}#{b}" for a, b in sorted(s2))])
    w(f"{TRU}/s10/pack_diff_v13.csv", csvt(["rule", "steps_v1", "steps_v2"], pd))
    # s2 label summary: labelled events per scenario step (from the scenario definitions)
    for pack, (ev, lab, st) in ((1, (ev_a, lab_a, steps_a)), (2, (ev_c, lab_c, steps_c))):
        cnt = {}
        for l in lab.values():
            cnt[(l[0], l[1])] = cnt.get((l[0], l[1]), 0) + 1
        w(f"{TRU}/s2/label_summary_pack-v{pack}.csv", csvt(["scenario", "step", "events"], [[a, b, n] for (a, b), n in sorted(cnt.items())]))
    # s7 queries on world A
    qs = {
        "q1": ("auth", [("outcome", "failure")], ["src_ip"], None),
        "q2": ("proc", [("host", "ham-jump01")], ["user", "image"], None),
        "q3": ("dns", [("qtype", "TXT")], ["host"], 10),
    }
    for qn, (t, wh, by, bk) in qs.items():
        w(f"{TRU}/s7/{qn}.csv", csvt((["bucket"] if bk else []) + by + ["count"], query(ev_a, t, wh, by, bk)))
    w(f"{CHK}/queries/q1.brq", "filter auth | where outcome = failure | count by src_ip\n")
    w(f"{CHK}/queries/q2.brq", "filter proc | where host = ham-jump01 | count by user, image\n")
    w(f"{CHK}/queries/q3.brq", "filter dns | where qtype = TXT | bucket 10m | count by host\n")
    # final review (2026-12-12): the regression on world N (no admin look-alikes) and two more queries on world A
    cn, fn, stn = res[("v12", "N")]
    cm, fm, _ = res[("v13", "N")]
    diffn = []
    for s in stn:
        if cn[s] and not cm[s]:
            diffn.append([s[0], s[1], "lost", " ".join(sorted(cn[s]))])
        elif cm[s] and not cn[s]:
            diffn.append([s[0], s[1], "gained", " ".join(sorted(cm[s]))])
    w(f"{TRU}/s6/regression_steps_N.csv", csvt(["scenario", "step", "change", "rules"], diffn))
    keysn = sorted(set(fn) | set(fm))
    w(f"{TRU}/s6/regression_fp_N.csv", csvt(["date", "rule", "baseline", "current", "delta"],
                                             [[d, r, fn.get((d, r), 0), fm.get((d, r), 0), fm.get((d, r), 0) - fn.get((d, r), 0)] for d, r in keysn if fn.get((d, r), 0) != fm.get((d, r), 0)]))
    qx = {"q4": ("fw", [("action", "deny")], ["dst_port"], None), "q5": ("auth", [("method", "kerberos")], ["host"], 60)}
    for qn, (t, wh, by, bk) in qx.items():
        w(f"{TRU}/s7/{qn}.csv", csvt((["bucket"] if bk else []) + by + ["count"], query(ev_a, t, wh, by, bk)))
    w(f"{CHK}/queries/q4.brq", "filter fw | where action = deny | count by dst_port\n")
    w(f"{CHK}/queries/q5.brq", "filter auth | where method = kerberos | bucket 60m | count by host\n")
    facts["s6_N"] = {"steps": diffn, "fp_changes": len([1 for d, r in keysn if fn.get((d, r), 0) != fm.get((d, r), 0)])}
    facts["worlds"] = {k: len(v[0]) for k, v in (("A", (ev_a,)), ("C", (ev_c,)), ("N", (ev_n,)))}
    facts["s3"] = {"v12_A_missed": [f"{s[0]}#{s[1]}" for s in steps_a if not res[("v12", "A")][0][s]],
                   "v12_A_fp_total": sum(res[("v12", "A")][1].values())}
    facts["s6"] = {"steps": diff, "fp_changes": sum(1 for d, r in keys if fa.get((d, r), 0) != fb.get((d, r), 0))}
    facts["s10"] = {"rules_changed": [p[0] for p in pd]}
    docs()
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True) + "\n")
    print(json.dumps(facts)[:1500])


def docs():
    w(f"{SAM}/docs/world-format.md", """# World format (what the generator writes, what the scorer reads)

A world is a folder:
- world.json: format ("blueroom-world 1"), company, seed, days, start date, scenario pack, scenarios;
- hosts.csv: host,kind,owner,site,ip;
- events/<YYYY-MM-DD>.jsonl: one JSON object per line, in time order: id (e0000001...), ts (UTC, ISO 8601 with
  milliseconds and Z), type (auth | dns | fw | proc), host, user, then per type:
  auth: src_ip, outcome (success | failure), method (kerberos | ntlm), target_host;
  dns: query, qtype, answer;  fw: src_ip, dst_ip, dst_port, action (allow | deny), bytes;
  proc: parent, image, cmd, pid;
- labels.csv: event_id,scenario,step,step_name - ground truth for every injected event (background is unlabelled).
Default scale: about 5 million events per 30 days for the default company (2,000 hosts), configurable.
""")
    w(f"{SAM}/docs/scenario-language.md", """# Scenario language (draft, Kit's notes)

    scenario <name> v<version>
    actor <name> = user(dept=<d>) | user(any) | workstation(site=..., not=...)
    step <n> "<name>" at day <d> HH:MM..HH:MM | after <min>..<max>
      <type> <field>=<value> ... [after <min>..<max>] [repeat <n> every <min>[..<max>]]

Each event line is one injected event (repeat n = n events), labelled with the scenario and step; `after` offsets
are from the previous event (or step); durations in s/m/h. `{n4}`, `{b64}`, `{rand30..48}` are random fillers.
Packs: a folder of scenarios; from v2 a PACK file (name, version, requires, changes). See scenarios/pack-v1, pack-v2.
""")
    w(f"{SAM}/docs/rules-and-scoring.md", """# Rules and scoring

Rules are a Sigma-like YAML subset, one file per rule: id, title, logsource (event type), detection (named
selections: field[|contains|startswith|endswith]: value or [values] - all fields of a selection must match, a list
matches any value, comparisons are case-insensitive on the string form) and condition:
`<sel>`, `<sel> and not <sel>`, `<sel> or <sel>`, optionally followed by `| count() by <field> > <n> within <m>m`.
Alerts: without count, every matching event is an alert. With count, per value of the field keep the matching events
of the last <m> minutes (inclusive); when there are more than <n>, raise an alert on that event, covering those
events, and start counting again from empty.
Scoring a world: a scenario step is caught by a rule if one of its alerts covers an event labelled with that step.
Matrix: scenario,step,caught_by (rule ids, space-separated, sorted; empty = missed), one line per step in the order
steps first appear. False positives: alerts covering no labelled event, per day of the alert's event and rule:
date,rule,false_positives (only non-zero).
""")
    w(f"{SAM}/notes/pilot-report.txt", """Pilot exercise, 23 March 2026 - notes from the two analysts (shared by Kit)

We found the injected activity in minutes without using any rule:
- every injected event had a timestamp on a whole second (.000), background has milliseconds;
- the victim workstation appeared nowhere else in the logs that day: a host with ten events, all of them evil;
- nobody in the background ever ran psexec, rclone, wmic or encoded PowerShell, so any hit was the attack.
Please fix: millisecond jitter on injected events like the background; storyline hosts and users must have their
normal background activity that day; admins use the same tools legitimately (from the jump host, at office hours,
a dozen times a day); a noise control for how much look-alike activity there is.
""")
    w(f"{SAM}/notes/rule-review.txt", """From: detection lead
Date: 7 April 2026

Before we merge a rule-set change, I want to see what it does: which scenario steps we gain and lose, and how
false positives move per day and rule, against the current set as the baseline. v13 (rules/v13) is the first change
to go through that: it tunes psexec, the NTLM failure count and WMIC, drops R-0401 and adds R-0402.
Output: steps: scenario,step,change (gained | lost),rules (the rules that caught it, in the set that did);
false positives: date,rule,baseline,current,delta (only rules and days that changed).
""")
    w(f"{SAM}/docs/query-language.md", """# Query (deliberately small)

    filter <type> | where <field> = <value> [and <field> = <value> ...] | [bucket <n>m |] count by <field>[, <field>]

Output CSV: (bucket,) the count-by fields, count. Without bucket: sorted by count descending, then the field values;
with bucket (start of the n-minute bucket as YYYY-MM-DDTHH:MM, UTC): sorted by bucket, then field values.
""")
    w(f"{SAM}/notes/alert-layer.txt", """Kit, 30 March 2026

Analysts want a starting point: the generator should also write alerts.csv, the alerts a SIEM would have raised for
each injected step (one per step: time of its first event, host, scenario, step, a short title), so exercises can
start from an alert queue like a real shift.
""")
    w(f"{SAM}/notes/alert-layer-removal.txt", """From: detection lead
Date: 18 May 2026

Two rule authors tuned rules until they matched the pre-built alerts in alerts.csv; coverage numbers from those
worlds are meaningless, and exercises started from the answer. Remove the alert layer: alerts come only from our own
rules run over a world.
""")
    w(f"{SAM}/notes/scale-2026-06.txt", """Kit, 2 June 2026

Clients' environments are bigger than our default: we need 30 days x 2,000 hosts (about 5 million events) to be
generated in a few minutes on the test box, and when one scenario changes, only that scenario's events regenerated
- the background must stay byte-identical.
""")


if __name__ == "__main__":
    main()
