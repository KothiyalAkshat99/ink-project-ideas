#!/usr/bin/env python3
"""Build every pincheck fixture (samples/) and truth file (truth/). Python stdlib + git (+ node to verify the checks).

python3 -I gen/build_all.py
Writes a git bundle of the reviewed repo at its base commit, four versions of a 4-patch series made with
`git format-patch` (fixed author/committer dates, no signature), Hamid's review checks, an archived review with a
missing fixture, and 30 pins. Truth uses the anchoring rule stated in the s3 ask (see truth notes in ASSETS.md).
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, os, random, re, shutil, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import srcfiles as F   # noqa: E402

ROOT = HERE.parent
S, T = ROOT / "samples", ROOT / "truth"
TOKEN = "fl_stg_4b7d1e9a0c3f52e8b61a"
WIN = 2


def git(cwd, *args, date="2026-09-01T09:00:00+01:00", name="Niamh Brennan", email="niamh.brennan@fenlane.example"):
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_NAME=name,
               GIT_COMMITTER_EMAIL=email, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date, GIT_CONFIG_NOSYSTEM="1",
               HOME=str(cwd), TZ="UTC", LC_ALL="C")
    return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "init.defaultBranch=main", "-c", "pack.threads=1",
                           "-c", "commit.gpgsign=false"] + list(args), cwd=cwd, env=env, check=True, capture_output=True,
                          text=True).stdout


def write_tree(d, files):
    for rel, text in files.items():
        p = Path(d) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


BASE = {"package.json": F.PKG, "README.md": F.README, "src/geo.mjs": F.GEO, "src/stops.mjs": F.STOPS_BASE,
        "src/eta.mjs": F.ETA_BASE, "src/route.mjs": F.ROUTE_BASE}
VERSIONS = {
    "v1": {"stops": F.STOPS_V1, "eta": F.ETA_V1, "route": F.ROUTE_V1, "test": F.TEST_V1, "date": "2026-09-02"},
    "v2": {"stops": F.STOPS_V1, "eta": F.ETA_V1, "route": F.ROUTE_V2, "test": F.TEST_V1, "date": "2026-09-09"},
    "v2.1": {"stops": F.STOPS_V1, "eta": F.ETA_V1, "route": F.ROUTE_V21, "test": F.TEST_V1, "date": "2026-09-12"},
    "v3": {"stops": F.STOPS_V1, "eta": F.ETA_V3, "route": F.ROUTE_V3, "test": F.TEST_V3, "date": "2026-09-19"},
}
SUBJ = [("src/stops.mjs", "stops", "stops: merge duplicate stops in a manifest",
         "Dispatch sometimes sends the same stop twice when two orders go to one address. Merge them and add the\nparcels together so the van does not stop twice."),
        ("src/eta.mjs", "eta", "eta: name the service-time term",
         "Pull the service time into its own variable so the business-stop change can hook in next."),
        ("src/route.mjs", "route", "route: return to the depot when the van is full",
         "Split the nearest-neighbour order into van loads. When the next stop would overflow the van it goes back\nto the depot first, and the next leg starts from the depot again."),
        ("tests/route.test.mjs", "test", "test: cover depot returns", "")]


def file_lines(text):
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def window(lines, i):
    return tuple((lines[j].strip() if 0 <= j < len(lines) else "") for j in range(i - WIN, i + WIN + 1))


def anchor(old_lines, line_no, new_lines):
    """Reference rule: trimmed target line with WIN trimmed lines above and below; exact match in the new file."""
    w = window(old_lines, line_no - 1)
    hits = [k + 1 for k in range(len(new_lines)) if window(new_lines, k) == w]
    if len(hits) == 1:
        return ("unchanged" if hits[0] == line_no else "moved", hits)
    return ("ambiguous", hits) if hits else ("stale", [])


def hunks(patch_text):
    """[(file, header, new_start, new_count)] from a unified diff."""
    out, cur = [], None
    for ln in patch_text.splitlines():
        if ln.startswith("+++ b/"):
            cur = ln[6:]
        m = re.match(r"^(@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@.*)$", ln)
        if m and cur:
            out.append((cur, m.group(1), int(m.group(2)), int(m.group(3) or 1)))
    return out


def node(cwd, *args):
    r = subprocess.run(["node"] + list(args), cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def main():
    for d in ("review", "review-checks", "archive"):
        shutil.rmtree(S / d, ignore_errors=True)
    work = Path(tempfile.mkdtemp(prefix="pincheck-gen-"))
    try:
        truth = build(work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    T.mkdir(parents=True, exist_ok=True)
    (T / "pincheck.json").write_text(json.dumps(truth, indent=1, sort_keys=True) + "\n")
    print("ok")


def build(work):
    truth = {}
    base = work / "routeplanner"
    base.mkdir()
    git(base, "init", "-q")
    write_tree(base, BASE)
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "routeplanner 0.14.0", date="2026-08-28T16:20:00+01:00", name="Hamid Karimi",
        email="hamid.karimi@fenlane.example")
    base_sha = git(base, "rev-parse", "HEAD").strip()
    (S / "review").mkdir(parents=True, exist_ok=True)
    git(base, "bundle", "create", "-q", str(S / "review/routeplanner-base.bundle"), "HEAD", "main")
    finals, patches = {}, {}
    for v, spec in VERSIONS.items():
        git(base, "checkout", "-q", "-B", "series-" + v, base_sha)
        for k, (rel, key, subj, body) in enumerate(SUBJ):
            write_tree(base, {rel: spec[key]})
            git(base, "add", "-A")
            git(base, "commit", "-q", "-m", subj + ("\n\n" + body if body else ""),
                date="%sT%02d:%02d:00+01:00" % (spec["date"], 10 + k, 5 * k))
        out = S / "review" / ("series-" + v)
        out.mkdir(parents=True)
        prefix = "PATCH" if v == "v1" else "PATCH " + v
        git(base, "format-patch", "-q", "--no-signature", "--subject-prefix=" + prefix, "-o", str(out), base_sha)
        finals[v] = {rel: (base / rel).read_text() for rel, *_ in SUBJ}
        patches[v] = {p.name: p.read_text() for p in sorted(out.glob("*.patch"))}
    # --- review checks
    rc = S / "review-checks"
    (rc / "fixtures").mkdir(parents=True)
    (rc / "expected").mkdir()
    imp = "import path from 'node:path';\nimport { pathToFileURL } from 'node:url';\nimport { readFileSync } from 'node:fs';\n\n" \
          "const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;\n"
    (rc / "empty-stops.mjs").write_text(imp + "const { planRoute } = await import(repo('src/route.mjs'));\n"
        "const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
        "// an empty manifest must give an empty plan, not a crash\n"
        "console.log(JSON.stringify(planRoute(stops, { capacity: 10 })));\n")
    (rc / "fixtures/empty-stops.json").write_text("[]\n")
    (rc / "expected/empty-stops.txt").write_text("[]\n")
    three = [{"id": "A", "lat": 53.3498, "lon": -6.2603, "parcels": 3}, {"id": "B", "lat": 53.3331, "lon": -6.2489, "parcels": 4},
             {"id": "C", "lat": 53.3561, "lon": -6.2421, "parcels": 2}, {"id": "D", "lat": 53.3402, "lon": -6.2675, "parcels": 5}]
    (rc / "service-time.mjs").write_text(imp + "const { routeSeconds } = await import(repo('src/eta.mjs'));\n"
        "const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
        "console.log(routeSeconds(stops));\n")
    (rc / "fixtures/four-stops.json").write_text(json.dumps(three, indent=2) + "\n")
    (rc / "capacity-split.mjs").write_text(imp + "const { capacityLegs } = await import(repo('src/route.mjs'));\n"
        "const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
        "console.log(JSON.stringify(capacityLegs(stops, 7).map((leg) => leg.map((s) => s.id))));\n")
    (rc / "staging-call.mjs").write_text(imp + "const { planRoute } = await import(repo('src/route.mjs'));\n"
        "const req = JSON.parse(readFileSync(process.argv[2], 'utf8'));\n"
        "// the staging dispatch call carries a token; the plan must not depend on it\n"
        "if (typeof req.apiToken !== 'string' || !req.apiToken) throw new Error('no token field');\n"
        "console.log(JSON.stringify(planRoute(req.stops, { capacity: req.capacity })));\n")
    (rc / "fixtures/staging-call.json").write_text(json.dumps({"endpoint": "https://dispatch.staging.fenlane.example/v2/plan",
                                                               "apiToken": TOKEN, "capacity": 7, "stops": three}, indent=2) + "\n")
    checks = {
        "empty-stops": {"run": ["node", "{check}/empty-stops.mjs", "{check}/fixtures/empty-stops.json"],
                        "files": ["empty-stops.mjs", "fixtures/empty-stops.json"], "expected": "expected/empty-stops.txt"},
        "service-time": {"run": ["node", "{check}/service-time.mjs", "{check}/fixtures/four-stops.json"],
                         "files": ["service-time.mjs", "fixtures/four-stops.json"], "expected": "expected/service-time.txt"},
        "capacity-split": {"run": ["node", "{check}/capacity-split.mjs", "{check}/fixtures/four-stops.json"],
                           "files": ["capacity-split.mjs", "fixtures/four-stops.json"], "expected": "expected/capacity-split.txt"},
        "staging-call": {"run": ["node", "{check}/staging-call.mjs", "{check}/fixtures/staging-call.json"],
                         "files": ["staging-call.mjs", "fixtures/staging-call.json"], "expected": "expected/staging-call.txt"},
    }
    for name, c in checks.items():
        (rc / (name + ".check.json")).write_text(json.dumps(c, indent=2) + "\n")
    # expected outputs: what the v1 code gives where it is right (service time, split, staging); [] for empty stops
    runs = {}
    for v in VERSIONS:
        d = work / ("apply-" + v)
        git(work, "clone", "-q", str(S / "review/routeplanner-base.bundle"), str(d))
        git(d, "am", "-q", *[str(S / "review" / ("series-" + v) / n) for n in sorted(patches[v])])
        runs[v] = {}
        for name, c in checks.items():
            rc_, out, err = node(d, *[a.replace("{check}", str(rc)) for a in c["run"][1:]])
            runs[v][name] = {"rc": rc_, "out": out, "crashed": "TypeError" in err}
    for name in ("service-time", "capacity-split", "staging-call"):
        (rc / "expected" / (name + ".txt")).write_text(runs["v1"][name]["out"])
    status = {v: {n: ("PASS" if r["rc"] == 0 and r["out"] == (rc / "expected" / (n + ".txt")).read_text() else "FAIL")
                  for n, r in rv.items()} for v, rv in runs.items()}
    truth["runs"] = runs
    truth["status_if_run"] = status
    # --- pins on v1 and their anchors in later versions
    fl = {v: {rel: file_lines(t) for rel, t in finals[v].items()} for v in finals}
    def line_of(v, rel, text, nth=0):
        hits = [i + 1 for i, l in enumerate(fl[v][rel]) if l.strip() == text]
        return hits[nth]
    pins = {"empty-stops": ("src/route.mjs", "const first = stops[0];", "0003"),
            "service-time": ("src/eta.mjs", "const service = stops.length * SERVICE_S;", "0002"),
            "capacity-split": ("src/route.mjs", "load += stop.parcels;", "0003")}
    p1 = {}
    for name, (rel, text, pn) in pins.items():
        ln = line_of("v1", rel, text)
        p1[name] = {"file": rel, "patch": pn, "line_v1": ln, "text": text, "anchors": {}}
        for v in ("v2", "v2.1", "v3"):
            st, hits = anchor(fl["v1"][rel], ln, fl[v][rel])
            p1[name]["anchors"][v] = {"status": st, "lines": hits}
        # hunk that holds the v1 line in its patch
        pname = [n for n in patches["v1"] if n.startswith(pn)][0]
        hk = [h for h in hunks(patches["v1"][pname]) if h[0] == rel and h[2] <= ln < h[2] + h[3]]
        p1[name]["hunk_v1"] = hk[0][1] if hk else None
        p1[name]["patch_file_v1"] = pname
    # capacity-split pinned on v2 (s4) -> v2.1 ambiguous
    ln2 = line_of("v2", "src/route.mjs", "load += stop.parcels;")
    st, hits = anchor(fl["v2"]["src/route.mjs"], ln2, fl["v2.1"]["src/route.mjs"])
    st3, hits3 = anchor(fl["v2"]["src/route.mjs"], ln2, fl["v3"]["src/route.mjs"])
    truth["pins"] = p1
    truth["s4"] = {"pin": "capacity-split", "line_v2": ln2, "v2.1": {"status": st, "lines": hits}, "v3": {"status": st3, "lines": hits3},
                   "empty_stops_v2.1": anchor(fl["v2"]["src/route.mjs"], line_of("v2", "src/route.mjs", "const first = stops[0];"), fl["v2.1"]["src/route.mjs"])}
    # a line outside every hunk of patch 0003 (s1 refusal): none exists in route.mjs (whole file is new); use eta.mjs line 1 in 0002
    h2 = hunks(patches["v1"][[n for n in patches["v1"] if n.startswith("0002")][0]])
    inside = set()
    for f, hd, a, c in h2:
        inside |= set(range(a, a + c))
    outside = [i for i in range(1, len(fl["v1"]["src/eta.mjs"]) + 1) if i not in inside]
    truth["s1"] = {"outside_line_eta_0002": outside[0], "patches_v1": sorted(patches["v1"]), "hunks_0003": [h[1] for h in hunks(patches["v1"][p1["empty-stops"]["patch_file_v1"]])]}
    # --- 30 pins (s9) on lines inside the v1 hunks, re-anchored straight to v3
    rng = random.Random(909)
    cands = []
    for pname, ptxt in patches["v1"].items():
        for f, hd, a, c in hunks(ptxt):
            for ln in range(a, a + c):
                if fl["v1"][f][ln - 1].strip() and len(fl["v1"][f][ln - 1].strip()) > 3:
                    cands.append((pname[:4], f, ln))
    picks = sorted(rng.sample(cands, 30), key=lambda x: (x[1], x[2]))
    rows = ["name,patch,file,line,check"]
    p30 = {}
    for k, (pn, f, ln) in enumerate(picks, 1):
        nm = "pin%02d" % k
        rows.append("%s,%s,%s,%d,%s" % (nm, pn, f, ln, "review-checks/empty-stops.check.json"))
        st, hits = anchor(fl["v1"][f], ln, fl["v3"][f])
        p30[nm] = {"file": f, "line_v1": ln, "status_v3": st, "lines_v3": hits}
    (rc / "pins30.csv").write_text("\n".join(rows) + "\n")
    cnt = {}
    for v in p30.values():
        cnt[v["status_v3"]] = cnt.get(v["status_v3"], 0) + 1
    truth["s9"] = {"pins": p30, "counts": cnt, "queued": sorted(k for k, v in p30.items() if v["status_v3"] != "unchanged"),
                   "unchanged": sorted(k for k, v in p30.items() if v["status_v3"] == "unchanged")}
    # --- s7 token, s8 archived review with a missing fixture
    truth["s7"] = {"token": TOKEN, "check": "staging-call"}
    ar = S / "archive/2026-08-zones"
    zb = work / "zones"
    git(work, "clone", "-q", str(S / "review/routeplanner-base.bundle"), str(zb))
    write_tree(zb, {"src/zones.mjs": "// Postal zones for the Dublin depot.\nexport const ZONES = ['D02', 'D04', 'D06', 'D08'];\n\n"
                                     "/** Group stops by postal zone (falls back to 'other'). */\nexport function byZone(stops) {\n"
                                     "  const out = {};\n  for (const s of stops) {\n    const z = ZONES.includes(s.zone) ? s.zone : 'other';\n"
                                     "    (out[z] ??= []).push(s.id);\n  }\n  return out;\n}\n"})
    git(zb, "add", "-A")
    git(zb, "commit", "-q", "-m", "zones: split deliveries by postal zone", date="2026-08-14T11:00:00+01:00", name="Tomasz Wrona",
        email="tomasz.wrona@fenlane.example")
    (ar / "series").mkdir(parents=True)
    git(zb, "format-patch", "-q", "--no-signature", "-o", str(ar / "series"), "HEAD~1")
    (ar / "review-checks").mkdir()
    (ar / "review-checks/zone-split.mjs").write_text(imp + "const { byZone } = await import(repo('src/zones.mjs'));\n"
        "const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));\nconsole.log(JSON.stringify(byZone(stops)));\n")
    (ar / "review-checks/expected").mkdir()
    (ar / "review-checks/expected/zone-split.txt").write_text('{"D02":["s1"],"other":["s2"]}\n')
    (ar / "review-checks/zone-split.check.json").write_text(json.dumps(
        {"run": ["node", "{check}/zone-split.mjs", "{check}/fixtures/zones.json"], "files": ["zone-split.mjs", "fixtures/zones.json"],
         "expected": "expected/zone-split.txt"}, indent=2) + "\n")
    (ar / "NOTES.txt").write_text("Review of Tomasz's zones patch, August. Pinned zone-split to src/zones.mjs line 9.\n"
                                 "Archived from the old review share; some files did not survive the move.\n")
    truth["s8"] = {"missing": "fixtures/zones.json", "check": "zone-split", "file": "src/zones.mjs", "line": 9,
                   "patch": sorted(p.name for p in (ar / "series").glob("*.patch"))[0]}
    truth["base_sha"] = base_sha
    truth["finals_sha256"] = {v: {rel: hashlib.sha256(t.encode()).hexdigest() for rel, t in fs.items()} for v, fs in finals.items()}
    return truth


if __name__ == "__main__":
    main()
