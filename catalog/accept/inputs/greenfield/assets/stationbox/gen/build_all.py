"""stationbox asset generator (stdlib only, deterministic): python3 -I gen/build_all.py

Writes the hydromet agency's station files (hourly observations, March 2026, fictional values with planted faults),
the regional offices' QC scripts with their manifests (v1 text, v2 JSON), batch files and notes, and the truth:
expected outputs of the well-behaved scripts (obtained by running them with this python3, no sandbox needed since
they only read their input and print), ledger rows by the rules in samples/notes/, and report text.
"""
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
import random
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SA, CI, TR = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))
OFFICES = ["ALM", "AST", "ATR", "SHY", "UKG"]


def put(rel, text, base=SA):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------------------------------------ stations
STATIONS = [
    ("36870", "ALM", "Алматы", "Almaty", 43.23, 76.93, 847), ("36859", "ALM", "Қапшағай", "Kapshagay", 43.88, 77.07, 470),
    ("36866", "ALM", "Талғар", "Talgar", 43.30, 77.24, 1000), ("35188", "AST", "Астана", "Astana", 51.13, 71.43, 350),
    ("35078", "AST", "Ерейментау", "Ereymentau", 51.62, 73.10, 397), ("35700", "ATR", "Атырау", "Atyrau", 47.12, 51.92, -22),
    ("35708", "ATR", "Құлсары", "Kulsary", 46.95, 54.00, -24), ("38328", "SHY", "Шымкент", "Shymkent", 42.32, 69.70, 604),
    ("38198", "SHY", "Түркістан", "Turkistan", 43.27, 68.22, 207), ("36535", "UKG", "Өскемен", "Oskemen", 49.95, 82.62, 286),
    ("36665", "UKG", "Зайсан", "Zaysan", 47.47, 84.92, 603),
]
START = dt.datetime(2026, 2, 28, 19, 0)      # 1 March 00:00 local (UTC+5) in UTC
HOURS = 31 * 24


def station_file(st, rng, faults):
    sid, off, *_rest = st
    elev = st[6]
    base_t = {"ALM": -2, "AST": -10, "ATR": 1, "SHY": 5, "UKG": -9}[off]
    rows = ["station_id,obs_time_utc,t_air_c,rh_pct,precip_mm,wind_ms,pressure_hpa"]
    stuck = None
    for h in range(HOURS):
        t = START + dt.timedelta(hours=h)
        if ("gap", h) in faults:
            continue
        loc_h = (t.hour + 5) % 24
        ta = base_t + 0.25 * h / 24 + 6 * math.sin((loc_h - 9) / 24 * 2 * math.pi) + rng.gauss(0, 0.8)
        rh = max(15, min(100, 70 - 2.5 * (ta - base_t) + rng.gauss(0, 5)))
        pr = 0.0 if rng.random() > 0.08 else round(rng.expovariate(1.2), 1)
        wd = max(0.0, rng.gauss(3, 1.6))
        ps = 1013.25 * math.exp(-elev / 8434.0) + 4 * math.sin(h / 60) + rng.gauss(0, 0.6)
        if ("spike", h) in faults:
            ta += faults[("spike", h)]
        if ("range", h) in faults:
            rh = faults[("range", h)]
        if ("stuck_from", h) in faults:
            stuck = (h, faults[("stuck_from", h)], round(ta, 1))
        if stuck and stuck[0] <= h < stuck[0] + stuck[1]:
            ta = stuck[2]
        if ("rain_dry", h) in faults:
            pr, rh = 6.4, 22.0
        rows.append(f"{sid},{t:%Y-%m-%dT%H:%MZ},{ta:.1f},{rh:.0f},{pr:.1f},{wd:.1f},{ps:.1f}")
    return "\n".join(rows) + "\n"


# ------------------------------------------------------------------------------------------------ QC scripts
SCRIPTS = {}
SCRIPTS["ALM/range_check"] = ('''"""Almaty office: physical range check (Saule, 2019)."""
import csv, sys

LIMITS = {"t_air_c": (-50.0, 50.0), "rh_pct": (1.0, 100.0), "precip_mm": (0.0, 80.0), "wind_ms": (0.0, 60.0),
          "pressure_hpa": (850.0, 1085.0)}
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for var, (lo, hi) in LIMITS.items():
            v = float(row[var])
            if v < lo or v > hi:
                print(f"{row['station_id']},{row['obs_time_utc']},{var},range,{v:.1f} outside {lo:.0f}..{hi:.0f}")
''', "office = ALM\nname = range_check\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")
SCRIPTS["ALM/step_check"] = ('''"""Almaty office: hour-to-hour step check for air temperature."""
import csv, sys

prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        t = float(row["t_air_c"])
        if prev is not None and abs(t - prev) > 6.0:
            print(f"{row['station_id']},{row['obs_time_utc']},t_air_c,step,{t - prev:+.1f} in one hour")
        prev = t
''', "office = ALM\nname = step_check\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")
SCRIPTS["AST/persistence"] = ('''"""Astana office: stuck sensor (same temperature 6 hours or more)."""
import csv, sys

run, first, last = 0, None, None
def flush():
    if run >= 6:
        print(f"{sid},{first},t_air_c,persistence,{run} hours at {last}")

with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        sid = row["station_id"]
        if row["t_air_c"] == last:
            run += 1
        else:
            flush()
            run, first, last = 1, row["obs_time_utc"], row["t_air_c"]
    flush()
''', "office = AST\nname = persistence\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")
SCRIPTS["ATR/continuity"] = ('''"""Atyrau office: missing hours (times are UTC; the country is on UTC+5 since March 2024)."""
import csv, sys
from datetime import datetime, timedelta

prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        t = datetime.strptime(row["obs_time_utc"], "%Y-%m-%dT%H:%MZ")
        if prev is not None and t - prev > timedelta(hours=1):
            gap = int((t - prev).total_seconds() // 3600) - 1
            local = (prev + timedelta(hours=6)).strftime("%d.%m %H:%M")
            print(f"{row['station_id']},{row['obs_time_utc']},all,gap,{gap} missing after {local} local")
        prev = t
''', "office = ATR\nname = continuity\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")
SCRIPTS["SHY/rain_humidity"] = ('''"""Shymkent office: rain reported with very dry air."""
import csv, sys

with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if float(row["precip_mm"]) >= 2.0 and float(row["rh_pct"]) < 40:
            print(f"{row['station_id']},{row['obs_time_utc']},precip_mm,consistency,{row['precip_mm']} mm at {row['rh_pct']}% RH")
''', "office = SHY\nname = rain_humidity\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")
SCRIPTS["UKG/pressure_spike"] = ('''"""Ust-Kamenogorsk office: pressure spikes against the 3-hour median."""
import csv, sys

rows = []
with open(sys.argv[1], encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for i in range(1, len(rows) - 1):
    a, b, c = (float(rows[j]["pressure_hpa"]) for j in (i - 1, i, i + 1))
    med = sorted((a, b, c))[1]
    if abs(b - (a + c) / 2) > 4.0:
        print(f"{rows[i]['station_id']},{rows[i]['obs_time_utc']},pressure_hpa,spike,{b - med:+.1f} hPa")
''', "office = UKG\nname = pressure_spike\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n")

# misbehaving scripts (s3), bounded so that a failed sandbox cannot hurt the machine
BAD = {}
BAD["ATR/parallel_spikes"] = ('''"""Atyrau: 'faster' spike check with one process per day (a contractor's version)."""
import os, sys, time

kids = []
for day in range(200):
    pid = os.fork()
    if pid == 0:
        time.sleep(3)
        os._exit(0)
    kids.append(pid)
for k in kids:
    os.waitpid(k, 0)
print("done")
''', "office = ATR\nname = parallel_spikes\nentry = qc.py\ntimeout_s = 60\nmax_output_kb = 512\n", "process-limit")
BAD["SHY/debug_dump"] = ('''"""Shymkent: left in debug mode, prints every row 400 times."""
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    lines = f.read().splitlines()
for _ in range(400):
    for ln in lines:
        print("DEBUG", ln)
''', "office = SHY\nname = debug_dump\nentry = qc.py\ntimeout_s = 60\nmax_output_kb = 512\n", "output-limit")
BAD["UKG/reference_fetch"] = ('''"""Ust-Kamenogorsk: fetches climate normals from the old reference database."""
import socket, sys

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(2)
try:
    s.connect(("10.255.255.1", 5432))
except OSError as e:
    print("no database:", e)
''', "office = UKG\nname = reference_fetch\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n", "forbidden-syscall")
BAD["AST/cache_writer"] = ('''"""Astana: keeps a cache next to the input and in /tmp to speed up reruns."""
import os, sys

here = os.path.dirname(os.path.abspath(sys.argv[1]))
for target in (os.path.join(here, "escaped_cache.txt"), "/tmp/stationbox_escaped_cache.txt"):
    with open(target, "w") as f:
        f.write("cache")
print("cached")
''', "office = AST\nname = cache_writer\nentry = qc.py\ntimeout_s = 20\nmax_output_kb = 512\n", "failed")
BAD["ALM/endless"] = ('''"""Almaty: a homogenisation loop that never converges."""
import sys

x = 0.0
while True:
    x = (x + 1.0) / 2.0
''', "office = ALM\nname = endless\nentry = qc.py\ntimeout_s = 5\nmax_output_kb = 512\n", "cpu-limit")

# limit override planted in s2, ignored from s8
BIG_OUT = ('''"""Shymkent: full hourly listing for the archive (needs about 3 MB of output)."""
import csv, sys

with open(sys.argv[1], encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for _ in range(40):
    for r in rows:
        print(",".join(r.values()))
''', "office = SHY\nname = archive_listing\nentry = qc.py\ntimeout_s = 60\nmax_output_kb = 8192\n")

# v2 (s9): JSON manifest, output written to a declared file
V2_SCRIPT = ('''"""Almaty: range and step checks in one script (manifest v2, writes flags.csv)."""
import csv, sys

LIMITS = {"t_air_c": (-50.0, 50.0), "rh_pct": (1.0, 100.0)}
out = open("flags.csv", "w", encoding="utf-8")
prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for var, (lo, hi) in LIMITS.items():
            v = float(row[var])
            if v < lo or v > hi:
                out.write(f"{row['station_id']},{row['obs_time_utc']},{var},range\\n")
        t = float(row["t_air_c"])
        if prev is not None and abs(t - prev) > 6.0:
            out.write(f"{row['station_id']},{row['obs_time_utc']},t_air_c,step\\n")
        prev = t
out.close()
print("ok")
''', {"version": 2, "office": "ALM", "name": "range_step", "entry": "qc.py", "args": ["{input}"], "outputs": ["flags.csv"],
      "timeout_s": 20})

LIMITS = {"cpu_s": 10, "output_kb": 1024, "processes": 32, "file_kb": 1024}


# ------------------------------------------------------------------------------------------------ notes
NOTES = {}
NOTES["sandbox_v1.txt"] = """Running the offices' QC scripts (Aidos, first notes)

Each regional office (ALM Almaty, AST Astana, ATR Atyrau, SHY Shymkent, UKG Ust-Kamenogorsk) sends QC scripts:
scripts/<office>/<name>/ with qc.py and manifest.txt (key = value: office, name, entry, timeout_s, max_output_kb).
A script is run as `python3 <entry> <input file>` in an empty scratch directory; its stdout is its output (flags as
CSV lines), stderr is kept for the ledger. Limits for now: CPU seconds = timeout_s, output = max_output_kb, files it
writes at most 1 MB each.
stationbox run SCRIPT_DIR INPUT --ledger LEDGER_DIR runs one script and prints the output; every run appends to the
ledger (see ledger.txt).
"""
NOTES["ledger.txt"] = """The run ledger (so any run can be reproduced and audited)

One record per run with: seq (1, 2, ... in dispatch order), run_id, office, script (office/name), input (file name),
script_sha256 (of the entry file), input_sha256, manifest_sha256, output_sha256 (of stdout; empty when the output was
discarded), verdict, exit.
run_id = first 16 hex digits of sha256("<script_sha256>:<input_sha256>:<manifest_sha256>").
verdict: ok (exit 0), failed (other exit status), or the limit or rule that stopped it.
stationbox ledger LEDGER_DIR --export writes CSV with the header
seq,run_id,office,script,input,script_sha256,input_sha256,output_sha256,verdict  (--columns picks and orders columns
for the auditors' spreadsheet)
stationbox batch BATCH_FILE --ledger LEDGER_DIR --out OUT_DIR [--scripts DIR] [--data DIR] runs every line
"<office>/<name> <input file>" of a batch file (scripts under scripts/, inputs under data/ unless given), in file
order, writing each output to OUT_DIR/<seq>_<office>_<name>.out.
"""
NOTES["incident_2026-04-02.txt"] = """Incident 2 April: the QC server went down twice this week

Monday: Atyrau's contractor script forked a process per day of data; the server ran out of processes.
Wednesday: Shymkent's script was left in debug mode and filled the disk with output.
Also found in review: Ust-Kamenogorsk's script connects to the old reference database; Astana's writes a cache next
to the input files and in /tmp; Almaty's homogenisation never terminates.
From now on (no root on this server; unprivileged user namespaces, seccomp and rlimits are available):
- every run in its own user, mount, PID and network namespaces; only its scratch directory writable; inputs read-only
- at most 32 processes per run; CPU limit timeout_s and output limit max_output_kb as the manifest says; each
  written file at most 1 MB
- no network: socket and connect are forbidden system calls (seccomp); the run is killed
- the stopping reason is the verdict: process-limit, output-limit, cpu-limit, forbidden-syscall; a script that tries
  to write elsewhere gets an error and ends as failed (its stderr is kept); output of a stopped run is discarded
- nothing a script does may survive outside its scratch directory, and the server must stay healthy
"""
NOTES["quarantine.txt"] = """Quarantine and the restart problem (Aidos)

1. A script stopped by process-limit, output-limit, cpu-limit or forbidden-syscall is quarantined by its
   script_sha256: later runs of it are not executed and get the verdict quarantined (exit empty), until
   `stationbox release <script_sha256>`; `stationbox quarantine` lists "<sha256> <office>/<name> <verdict>" lines.
2. The supervisor must survive being killed (deploys, OOM): `stationbox batch ... --resume` continues a batch so that
   every line of the batch ends with exactly one ledger record and one output file. For testing, the environment
   variable STATIONBOX_KILL_AT_STEP=N makes the supervisor kill itself with SIGKILL right after it starts the N-th run
   of the batch (before that run is recorded).
"""
NOTES["workers.txt"] = """More workers, fair share (Aidos, after March's month-end batch took all night)

stationbox batch ... --workers N runs up to N scripts at once. Dispatch order is fair between offices: take the
offices in the order ALM, AST, ATR, SHY, UKG round-robin, one line from each office's queue (in batch-file order) at
a time, skipping offices with nothing left. seq is this dispatch order, whatever the number of workers; ledger export
and outputs must be byte-identical for any N.
"""
NOTES["atyrau_question.txt"] = """Email from the Atyrau office (forwarded by the head of the QC department)

"Our continuity flags for Kulsary in the March batch differ from what we got in the first run. Did stationbox change
our results?" -- stationbox reproduce LEDGER_DIR <run_id> should re-run the recorded script on the recorded input and
say either "identical output" or what differs: "input changed: recorded <sha256>, now <sha256>", "script changed:
...", or "output differs: recorded <sha256>, now <sha256>".
"""
NOTES["limits_by_agency.txt"] = """Limits are set by the agency now (decision of 12 May)

Shymkent raised max_output_kb to 8192 for an "archive listing" and two offices copied it. Limits are no longer the
offices' choice: manifests' timeout_s and max_output_kb are ignored (a warning line "ignored <field> in <office>/<name>
manifest" goes to stderr for each); every run gets CPU 10 s, output 1024 KB, 32 processes, files 1 MB.
"""
NOTES["manifest_v2.txt"] = """Script manifest v2 (agreed with the offices for the second half of 2026)

manifest.json: {"version": 2, "office", "name", "entry", "args": [...] where "{input}" is the input file,
"outputs": [file names the script writes in its scratch directory]}. The output of a v2 run is the declared output
file (only one is allowed for now; output_sha256 is its hash), stdout goes to the ledger's stderr tail with stderr.
v1 scripts (manifest.txt) keep running exactly as before; both kinds can be in one batch.
"""
NOTES["monthly_report.txt"] = """Monthly report for the department head (Russian and Kazakh station names)

stationbox report LEDGER_DIR OUT_DIR --month 2026-03 --stations data/stations.csv (OUT_DIR = the batch's outputs) prints, for each office in the
order ALM, AST, ATR, SHY, UKG:
  <office>: <n> runs, <ok> ok, <failed> failed, <stopped> stopped, <quarantined> quarantined
then for each of its stations in stations.csv order that has flags in that office's ok outputs whose obs_time_utc
falls in the month in local time (UTC+5, the single time zone since 1 March 2024):
  <station_id> <name_kk> / <name_ru>: <flags> flags
"""


def run_script(path, inp):
    r = subprocess.run([sys.executable, "-I", path, inp], capture_output=True, timeout=60)
    return r.stdout


def ledger_rows(lines, scripts_root, data_root, outputs, verdicts, start_seq=1):
    rows = []
    for i, (scr, inp) in enumerate(lines):
        entry = os.path.join(scripts_root, scr, "qc.py")
        man = os.path.join(scripts_root, scr, "manifest.txt")
        if not os.path.exists(man):
            man = os.path.join(scripts_root, scr, "manifest.json")
        s, ih, mh = sha(entry), sha(os.path.join(data_root, inp)), sha(man)
        rid = shab(f"{s}:{ih}:{mh}".encode())[:16]
        v = verdicts.get(i, verdicts.get((scr, inp), "ok"))
        out = outputs.get((scr, inp))
        rows.append(dict(seq=start_seq + i, run_id=rid, office=scr.split("/")[0], script=scr, input=inp, script_sha256=s,
                         input_sha256=ih, output_sha256=shab(out) if (out is not None and v in ("ok", "failed")) else "",
                         verdict=v))
    return rows


def ledger_csv(rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    cols = ["seq", "run_id", "office", "script", "input", "script_sha256", "input_sha256", "output_sha256", "verdict"]
    w.writerow(cols)
    for r in rows:
        w.writerow([r[c] for c in cols])
    return b.getvalue()


def fair_order(lines):
    q = {o: [l for l in lines if l[0].split("/")[0] == o] for o in OFFICES}
    out = []
    while any(q.values()):
        for o in OFFICES:
            if q[o]:
                out.append(q[o].pop(0))
    return out


def main():
    rng = random.Random(2026)
    faults = {
        "36870": {("spike", 100): 9.5, ("range", 300): 104, ("stuck_from", 500): 8},
        "36859": {("spike", 222): -8.0, ("gap", 400): 1, ("gap", 401): 1},
        "36866": {("stuck_from", 50): 7, ("rain_dry", 610): 1},
        "35188": {("stuck_from", 120): 9, ("range", 640): 0},
        "35078": {("spike", 333): 7.5},
        "35700": {("gap", 10): 1, ("gap", 11): 1, ("gap", 12): 1, ("rain_dry", 444): 1},
        "35708": {("gap", 700): 1, ("stuck_from", 260): 6},
        "38328": {("rain_dry", 80): 1, ("rain_dry", 81): 1, ("spike", 555): 10.0},
        "38198": {("range", 15): 103},
        "36535": {("gap", 0): 1, ("stuck_from", 380): 10},
        "36665": {("spike", 720): -7.0},
    }
    for st in STATIONS:
        put(f"data/2026-03/{st[0]}.csv", station_file(st, rng, faults.get(st[0], {})))
    put("data/stations.csv", "station_id,office,name_kk,name_ru,lat,lon,elev_m\n" +
        "".join(f"{s[0]},{s[1]},{s[2]},{ {'Қапшағай': 'Капчагай', 'Талғар': 'Талгар', 'Құлсары': 'Кульсары', 'Түркістан': 'Туркестан', 'Өскемен': 'Усть-Каменогорск'}.get(s[2], s[2]) },{s[4]},{s[5]},{s[6]}\n" for s in STATIONS))
    # Kulsary re-delivered in April with three missing hours restored (s7)
    k = [s for s in STATIONS if s[0] == "35708"][0]
    put("data/2026-03_redelivered/35708.csv", station_file(k, random.Random(77), {("stuck_from", 260): 6}))
    for name, (code, man) in {**SCRIPTS, "SHY/archive_listing": BIG_OUT}.items():
        put(f"scripts/{name}/qc.py", code)
        put(f"scripts/{name}/manifest.txt", man)
    for name, (code, man, _) in BAD.items():
        put(f"scripts/{name}/qc.py", code)
        put(f"scripts/{name}/manifest.txt", man)
    put("scripts/ALM/range_step/qc.py", V2_SCRIPT[0])
    put("scripts/ALM/range_step/manifest.json", json.dumps(V2_SCRIPT[1], indent=1) + "\n")
    for n, t in NOTES.items():
        put(f"notes/{n}", t)

    sroot, droot = os.path.join(SA, "scripts"), os.path.join(SA, "data")
    T = {"limits": LIMITS}
    # ---- outputs of the good scripts on every station of their office (and range_check on all)
    outs = {}
    for scr in SCRIPTS:
        off = scr.split("/")[0]
        for st in STATIONS:
            if st[1] == off or scr == "ALM/range_check":
                inp = f"2026-03/{st[0]}.csv"
                outs[(scr, inp)] = run_script(os.path.join(sroot, scr, "qc.py"), os.path.join(droot, inp))
    # s1: one run
    o = outs[("ALM/range_check", "2026-03/36870.csv")]
    put("s1_range_36870.txt", o.decode(), TR)
    o2 = outs[("ALM/step_check", "2026-03/36859.csv")]
    put("s1_step_36859.txt", o2.decode(), TR)
    # s2: Almaty's batch (one office, file order)
    b2 = [(s, f"2026-03/{st[0]}.csv") for st in STATIONS if st[1] == "ALM" for s in ("ALM/range_check", "ALM/step_check")]
    put("batches/2026-03_alm.txt", "".join(f"{s} {i}\n" for s, i in b2))
    put("s2_ledger_alm.csv", ledger_csv(ledger_rows(b2, sroot, droot, outs, {})), TR)
    T["s2"] = dict(runs=len(b2))
    # s3: the misbehaving scripts, each with an Almaty input, plus two good runs after them
    outs[("AST/cache_writer", "2026-03/36870.csv")] = b""
    b3 = [(n, "2026-03/36870.csv") for n in BAD] + [("ALM/range_check", "2026-03/36866.csv"), ("SHY/rain_humidity", "2026-03/38328.csv")]
    put("batches/2026-04_incident.txt", "".join(f"{s} {i}\n" for s, i in b3))
    verd = {(n, "2026-03/36870.csv"): BAD[n][2] for n in BAD}
    put("s3_ledger_incident.csv", ledger_csv(ledger_rows(b3, sroot, droot, outs, verd)), TR)
    T["s3"] = {n: BAD[n][2] for n in BAD}
    # s4 / s5: the month-end batch (all offices, file order before s6)
    month = []
    for st in STATIONS:
        for scr in SCRIPTS:
            if scr.split("/")[0] == st[1] or scr == "ALM/range_check":
                month.append((scr, f"2026-03/{st[0]}.csv"))
    rng2 = random.Random(5)
    rng2.shuffle(month)
    month.insert(7, ("ATR/parallel_spikes", "2026-03/35700.csv"))
    month.insert(19, ("ATR/parallel_spikes", "2026-03/35700.csv"))     # quarantined by then
    put("batches/2026-03_month_end.txt", "".join(f"{s} {i}\n" for s, i in month))
    verd = {7: "process-limit", 19: "quarantined"}
    put("s4_ledger_month_end.csv", ledger_csv(ledger_rows(month, sroot, droot, outs, verd)), TR)
    T["s4"] = dict(runs=len(month))
    # s6: fair order
    fo = fair_order(month)
    # quarantine follows dispatch order: whichever parallel_spikes line comes first is stopped, the second quarantined
    ps = [i for i, l in enumerate(fo) if l[0] == "ATR/parallel_spikes"]
    verd6 = {ps[0]: "process-limit", ps[1]: "quarantined"}
    put("s6_ledger_month_end_fair.csv", ledger_csv(ledger_rows(fo, sroot, droot, outs, verd6)), TR)
    T["s6"] = dict(first10=[f"{a} {b}" for a, b in fo[:10]])
    # s7: reproduce Kulsary continuity with the re-delivered file
    T["s7"] = dict(recorded=sha(os.path.join(droot, "2026-03/35708.csv")),
                   now=sha(os.path.join(droot, "2026-03_redelivered/35708.csv")))
    # s8: limits by agency -- archive_listing now stopped at 1024 KB
    al = run_script(os.path.join(sroot, "SHY/archive_listing/qc.py"), os.path.join(droot, "2026-03/38328.csv"))
    T["s8"] = dict(archive_bytes=len(al))
    assert 1024 * 1024 < len(al) < 8192 * 1024
    # s9: v2 manifest
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        for st in STATIONS[:3]:
            inp = os.path.join(droot, f"2026-03/{st[0]}.csv")
            subprocess.run([sys.executable, "-I", os.path.join(sroot, "ALM/range_step/qc.py"), inp], cwd=td, check=True,
                           capture_output=True)
            with open(os.path.join(td, "flags.csv"), "rb") as f:
                outs[("ALM/range_step", f"2026-03/{st[0]}.csv")] = f.read()
            os.remove(os.path.join(td, "flags.csv"))
    b9 = [("ALM/range_step", f"2026-03/{st[0]}.csv") for st in STATIONS[:3]] + [("ALM/range_check", f"2026-03/{st[0]}.csv") for st in STATIONS[:3]]
    put("batches/2026-07_v2_pilot.txt", "".join(f"{s} {i}\n" for s, i in b9))
    put("s9_ledger_v2_pilot.csv", ledger_csv(ledger_rows(b9, sroot, droot, outs, {})), TR)
    put("s9_range_step_36870.csv", outs[("ALM/range_step", "2026-03/36870.csv")].decode(), TR)
    # s10: monthly report over the fair month-end batch
    rows6 = ledger_rows(fo, sroot, droot, outs, verd6)
    names = {s[0]: (s[2], {'Қапшағай': 'Капчагай', 'Талғар': 'Талгар', 'Құлсары': 'Кульсары', 'Түркістан': 'Туркестан',
                           'Өскемен': 'Усть-Каменогорск'}.get(s[2], s[2])) for s in STATIONS}
    lo, hi = dt.datetime(2026, 2, 28, 19, 0), dt.datetime(2026, 3, 31, 19, 0)
    rep = []
    for off in OFFICES:
        rr = [r for r in rows6 if r["office"] == off]
        cnt = {v: sum(1 for r in rr if r["verdict"] == v) for v in ("ok", "failed", "quarantined")}
        stopped = sum(1 for r in rr if r["verdict"] not in ("ok", "failed", "quarantined"))
        rep.append(f"{off}: {len(rr)} runs, {cnt['ok']} ok, {cnt['failed']} failed, {stopped} stopped, {cnt['quarantined']} quarantined")
        flags = {}
        for r in rr:
            if r["verdict"] != "ok":
                continue
            for ln in outs[(r["script"], r["input"])].decode().splitlines():
                sid, ts = ln.split(",")[:2]
                t = dt.datetime.strptime(ts, "%Y-%m-%dT%H:%MZ")
                if lo <= t < hi:
                    flags[sid] = flags.get(sid, 0) + 1
        for s in STATIONS:
            if s[1] == off and flags.get(s[0]):
                rep.append(f"  {s[0]} {names[s[0]][0]} / {names[s[0]][1]}: {flags[s[0]]} flags")
    put("s10_report_2026-03.txt", "\n".join(rep) + "\n", TR)
    put("stationbox.json", json.dumps(T, ensure_ascii=False, indent=1, sort_keys=True) + "\n", TR)
    # check-only: a held-back batch from another month-end mix, and a second incident batch order
    rng3 = random.Random(9)
    ho = [(scr, f"2026-03/{st[0]}.csv") for st in STATIONS for scr in SCRIPTS if scr.split("/")[0] == st[1]]
    rng3.shuffle(ho)
    put("batches/heldback_mix.txt", "".join(f"{s} {i}\n" for s, i in ho), CI)
    put("s6_ledger_heldback_fair.csv", ledger_csv(ledger_rows(fair_order(ho), sroot, droot, outs, {})), TR)
    put("batches/archive_run.txt", "SHY/archive_listing 2026-03/38328.csv\nSHY/rain_humidity 2026-03/38198.csv\n", CI)
    put("s4_ledger_heldback_file_order.csv", ledger_csv(ledger_rows(ho, sroot, droot, outs, {})), TR)


if __name__ == "__main__":
    main()
