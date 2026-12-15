# Reference CLI adapter for sunspec-commission (scom), hand-written 2026-12-12 against the idea file's "Test surface".
# No build exists yet: a worked example for the check_adapter LLM; every product flag is a GUESS.
# Every device is the QA emulator (check_inputs/qa_modbus.py): `python3 -I EMU device --image DUMP [--quirks Q] --
# <product argv with {HOST} {PORT} / {TTY} / {SITE}>`; it prints the product's stdout, then '=== device record ===' and
# one JSON line. Planned CLI (Node 22, compiled TypeScript in dist/):
#   scom read HOST:PORT ADDR COUNT [--input]        scom write HOST:PORT ADDR VALUE...
#   scom sim DUMP --port N | --rtu PATH [--unit 1]   scom scan TARGET        scom get TARGET POINT
#   scom check TARGET SHEET --engineer NAME -o DIR   scom verify-report FILE
#   scom set TARGET POINT VALUE --engineer NAME      (confirmation read from stdin; log in ./scom-writes.log)
#   scom apply TARGET SHEET (s5-s8)                  scom plan TARGET SHEET (s9)
#   scom site INVENTORY SHEET -o DIR (s7)            TARGET = HOST:PORT or rtu:PATH@9600/UNIT with --map FILE (s10)
import glob
import os

BUILD = "npm ci --offline --no-audit --no-fund && npm run build"
EXE = ["node", "dist/cli.js"]
MARK = "=== device record ==="
ENGINEER = "T. Adebayo"
WRITE_LOG = "scom-writes.log"


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _cut(text):
    return text.split(MARK)[0]


def _record(text):
    return (MARK + text.split(MARK, 1)[1]) if MARK in text else ""


def _emu(emulator, device, quirks=None, transport=None):
    a = ["python3", "-I", emulator, "device"]
    devs = device if isinstance(device, list) else [device]
    for d in devs:
        a += ["--image", d]
    if quirks:
        a += ["--quirks", quirks]
    if transport == "rtu":
        a += ["--rtu"]
    return a + ["--"]


def _target(transport=None, unit=None, map=None):
    if transport == "rtu":
        t = ["rtu:{TTY}@9600/%s" % (unit or 1)]
    else:
        t = ["{HOST}:{PORT}"]
    return t + (["--map", map] if map else [])


def act_read_registers(ctx, emulator, device, address, count, table=None):
    a = _emu(emulator, device) + EXE + ["read", "{HOST}:{PORT}", str(address), str(count)]
    if table == "input":
        a.append("--input")
    r = ctx.run(a)
    r["result"] = _cut(r.get("out") or "") + (r.get("err") or "")
    return r


def act_write_registers(ctx, emulator, device, address, values):
    r = ctx.run(_emu(emulator, device) + EXE + ["write", "{HOST}:{PORT}", str(address)] + [str(v) for v in values])
    out = r.get("out") or ""
    r["result"] = _cut(out) + (r.get("err") or "") + "\n" + _record(out)
    return r


def act_probe_simulator(ctx, emulator, dump, probe, transport="tcp"):
    sim = EXE + ["sim", dump] + (["--rtu", "{TTY}"] if transport == "rtu" else ["--port", "{PORT}"])
    a = ["python3", "-I", emulator, "probe", "--probe", probe] + (["--rtu"] if transport == "rtu" else []) + ["--"] + sim
    r = ctx.run(a, timeout=120)
    r["result"] = r.get("out") or ""
    return r


def act_scan_device(ctx, emulator, device, quirks=None):
    r = ctx.run(_emu(emulator, device, quirks) + EXE + ["scan", "{HOST}:{PORT}"], timeout=120)
    r["result"] = _cut(r.get("out") or "") + (r.get("err") or "")
    return r


def act_get_point(ctx, emulator, device, point, quirks=None, transport=None, unit=None, map=None):
    a = _emu(emulator, device, quirks, transport) + EXE + ["get"] + _target(transport, unit, map) + [point]
    r = ctx.run(a, timeout=120)
    r["result"] = _cut(r.get("out") or "") + (r.get("err") or "")
    return r


def _reports(ctx, d):
    text = ""
    for f in sorted(glob.glob(os.path.join(d, "**", "*"), recursive=True)):
        if os.path.isfile(f) and f.endswith((".md", ".csv", ".txt")):
            text += "\n--- %s ---\n" % os.path.basename(f) + ctx.read(f)
    return text


def act_check_sheet(ctx, emulator, device, sheet, quirks=None, transport=None, unit=None, map=None):
    d = os.path.join(ctx.out, "reports")
    a = _emu(emulator, device, quirks, transport) + EXE + ["check"] + _target(transport, unit, map) + [
        sheet, "--engineer", ENGINEER, "-o", d]
    r = ctx.run(a, timeout=120)
    r["result"] = _cut(r.get("out") or "") + (r.get("err") or "") + _reports(ctx, d)
    return r


def act_verify_report(ctx, emulator, device, sheet, tamper=False):
    d = os.path.join(ctx.out, "reports")
    ctx.run(_emu(emulator, device) + EXE + ["check", "{HOST}:{PORT}", sheet, "--engineer", ENGINEER, "-o", d])
    md = sorted(glob.glob(os.path.join(d, "**", "*.md"), recursive=True))
    if not md:
        return {"rc": 2, "out": "", "err": "no report written", "result": "no report written"}
    if tamper:
        text = ctx.read(md[0])
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            if "FAIL" in ln and "|" in ln:
                lines[i] = ln.replace("FAIL", "PASS", 1)
                break
        with open(md[0], "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    return _both(ctx.run(EXE + ["verify-report", md[0]]))


def act_set_point(ctx, emulator, device, point, value, answer="yes", engineer=None, quirks=None, transport=None,
                  unit=None, map=None):
    a = _emu(emulator, device, quirks, transport) + EXE + ["set"] + _target(transport, unit, map) + [
        point, str(value), "--engineer", engineer or ENGINEER]
    r = ctx.run(a, stdin=(answer or "") + "\n", timeout=120)
    out = r.get("out") or ""
    log = ctx.read(WRITE_LOG) if os.path.exists(WRITE_LOG) else ""
    r["result"] = _cut(out) + (r.get("err") or "") + "\n--- write log ---\n" + log + "\n" + _record(out)
    return r


def act_apply_sheet(ctx, emulator, device, sheet, answer="yes"):
    r = ctx.run(_emu(emulator, device) + EXE + ["apply", "{HOST}:{PORT}", sheet, "--engineer", ENGINEER],
                stdin=(answer or "") + "\n", timeout=120)
    out = r.get("out") or ""
    r["result"] = _cut(out) + (r.get("err") or "") + "\n" + _record(out)
    return r


def act_plan_sheet(ctx, emulator, device, sheet):
    r = ctx.run(_emu(emulator, device) + EXE + ["plan", "{HOST}:{PORT}", sheet], timeout=120)
    out = r.get("out") or ""
    r["result"] = _cut(out) + (r.get("err") or "") + "\n" + _record(out)
    return r


def act_site_check(ctx, emulator, site, inventory, sheet, quirks):
    d = os.path.join(ctx.out, "site")
    a = ["python3", "-I", emulator, "device", "--site", site, "--inventory", inventory, "--quirks", quirks, "--"]
    r = ctx.run(a + EXE + ["site", "{SITE}", sheet, "--engineer", ENGINEER, "-o", d], timeout=180)
    out = r.get("out") or ""
    r["result"] = _cut(out) + (r.get("err") or "") + _reports(ctx, d) + "\n" + _record(out)
    return r


def act_run_tests(ctx):
    return ctx.run(["npm", "test"], timeout=600)
