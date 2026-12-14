#!/usr/bin/env python3
"""tracegate asset generator (stdlib + the `git` binary, seeded, deterministic).

Writes Orla's `evidence/` folder into samples/, the check-only inputs into check_inputs/ and the answers into truth/.
Run from the assets folder:   python3 -I gen/build.py             (PR 412 v1/v2, PR 418, SRS export, protocols)
                              python3 -I gen/build.py --release   (also the r3.2 release set of 60 PRs, gitignored)

The firmware is a model (gen/fw.py) rendered to C source trees; every diff is real `git diff -M` output from a
throw-away repository under $TMPDIR (never inside this folder). Truth is computed by gen/ref.py from the files as
written, with the rules Orla states in the idea file.
"""
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fw  # noqa: E402
import ref  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "samples", "evidence")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")
WS = "/var/lib/jenkins/workspace/vp300-fw_PR-%s"


def wfile(path, text, crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as f:
        f.write(text)


def write_tree(root, files):
    if os.path.isdir(root):
        shutil.rmtree(root)
    for p, t in files.items():
        wfile(os.path.join(root, p), t)


# ----------------------------------------------------------------------------------------------- git
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "LC_ALL": "C", "TZ": "UTC",
           "GIT_AUTHOR_NAME": "builder", "GIT_AUTHOR_EMAIL": "builder@localhost",
           "GIT_COMMITTER_NAME": "builder", "GIT_COMMITTER_EMAIL": "builder@localhost",
           "GIT_AUTHOR_DATE": "2026-11-02T09:00:00Z", "GIT_COMMITTER_DATE": "2026-11-02T09:00:00Z"}


def git_diff(old_files, new_files):
    d = tempfile.mkdtemp(prefix="tracegate-gen-")
    env = dict(os.environ, HOME=d, **GIT_ENV)

    def g(*a):
        return subprocess.run(["git", "-c", "core.abbrev=7", "-c", "diff.renames=true", "-c", "diff.algorithm=myers",
                               "-c", "diff.indentHeuristic=true", "-c", "core.quotePath=false", "-c", "init.defaultBranch=main",
                               "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"] + list(a),
                              cwd=d, env=env, check=True, capture_output=True, text=True).stdout
    try:
        g("init", "-q")
        for p, t in old_files.items():
            wfile(os.path.join(d, p), t)
        g("add", "-A")
        g("commit", "-q", "-m", "base")
        for e in os.listdir(d):
            if e != ".git":
                shutil.rmtree(os.path.join(d, e)) if os.path.isdir(os.path.join(d, e)) else os.remove(os.path.join(d, e))
        for p, t in new_files.items():
            wfile(os.path.join(d, p), t)
        g("add", "-A")
        g("commit", "-q", "-m", "head")
        return g("diff", "-M", "--no-color", "--no-ext-diff", "HEAD~1", "HEAD")
    finally:
        shutil.rmtree(d)


# ----------------------------------------------------------------------------------------------- JUnit / Cobertura
def h01(s, mod):
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) % mod


def junit_xml(files, fails=None, drop_suites=()):
    fails = fails or {}
    suites = []
    for t in ref.tests_in(files):
        if t["suite"] in drop_suites:
            continue
        if not suites or suites[-1][0] != t["suite"]:
            suites.append((t["suite"], t["path"], []))
        suites[-1][2].append(t)
    out, tot, totf = [], 0, 0
    for name, path, ts in suites:
        body, nf, ns = [], 0, 0
        fnl = {f["name"]: f for f in ref.functions(files[path])}
        for t in ts:
            tm = "%.3f" % (h01(path + t["name"], 7) / 1000.0)
            key = (t["suite"], t["name"])
            if key in fails:
                nf += 1
                line = fnl[t["name"]]["sig"] + 2
                body.append('    <testcase classname="%s" name="%s" time="%s">' % (name, t["name"], tm))
                body.append('      <failure type="Assertion" message="%s">%s:%d</failure>' % (fails[key], path, line))
                body.append("    </testcase>")
            elif t["ignored"]:
                ns += 1
                body.append('    <testcase classname="%s" name="%s" time="0.000">' % (name, t["name"]))
                body.append('      <skipped type="TEST_IGNORE"/>')
                body.append("    </testcase>")
            else:
                body.append('    <testcase classname="%s" name="%s" time="%s"/>' % (name, t["name"], tm))
        tot += len(ts)
        totf += nf
        out.append('  <testsuite name="%s" tests="%d" failures="%d" skipped="%d" errors="0" time="%.3f">'
                   % (name, len(ts), nf, ns, h01(path, 40) / 1000.0 + 0.004))
        out += body
        out.append("  </testsuite>")
    return "\n".join(['<?xml version="1.0" encoding="utf-8" ?>',
                      '<testsuites tests="%d" failures="%d" time="%.3f">' % (tot, totf, 0.1 + tot / 1000.0)]
                     + out + ["</testsuites>"]) + "\n"


def support_cov(files):
    c = {}
    for p in sorted(files):
        if p.startswith("test/") and "/support/" in p and p.endswith(".c"):
            d = {}
            L = files[p].split("\n")
            for f in ref.functions(files[p]):
                d[f["sig"]] = 20 + h01(f["name"], 200)
                for ln in range(f["sig"] + 2, f["end"]):
                    if not fw.nonexec(L[ln - 1].strip()):
                        d[ln] = d[f["sig"]]
            c[p] = d
    return c


def cobertura_xml(files, cov, pr, stamp):
    cov = dict(cov)
    cov.update(support_cov(files))
    pk = {}
    for p in sorted(cov):
        pk.setdefault(os.path.dirname(p), []).append(p)
    allv = sum(len(v) for v in cov.values())
    allc = sum(1 for v in cov.values() for h in v.values() if h > 0)
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           "<!DOCTYPE coverage SYSTEM 'http://cobertura.sourceforge.net/xml/coverage-04.dtd'>",
           '<coverage line-rate="%.4f" branch-rate="0.0" lines-covered="%d" lines-valid="%d" branches-covered="0" '
           'branches-valid="0" complexity="0.0" timestamp="%d" version="gcovr 7.2">' % (allc / allv, allc, allv, stamp),
           "  <sources>", "    <source>%s</source>" % (WS % pr), "  </sources>", "  <packages>"]
    for pkg in sorted(pk):
        lv = sum(len(cov[p]) for p in pk[pkg])
        lc = sum(1 for p in pk[pkg] for h in cov[p].values() if h > 0)
        out.append('    <package name="%s" line-rate="%.4f" branch-rate="0.0" complexity="0.0">' % (pkg.replace("/", "."), lc / lv))
        out.append("      <classes>")
        for p in pk[pkg]:
            d = cov[p]
            L = files[p].split("\n")
            c = sum(1 for h in d.values() if h > 0)
            out.append('        <class name="%s" filename="%s" line-rate="%.4f" branch-rate="0.0" complexity="0.0">'
                       % (os.path.basename(p).replace(".", "_"), p, c / max(1, len(d))))
            out.append("          <methods/>")
            out.append("          <lines>")
            for ln in sorted(d):
                s = L[ln - 1].strip()
                if s.startswith(("if (", "else if (", "for (")) and d[ln] > 0:
                    nxt = [k for k in sorted(d) if k > ln][:1]
                    full = bool(nxt) and d[nxt[0]] > 0
                    out.append('            <line number="%d" hits="%d" branch="true" condition-coverage="%s"/>'
                               % (ln, d[ln], "100% (2/2)" if full else "50% (1/2)"))
                else:
                    out.append('            <line number="%d" hits="%d" branch="false"/>' % (ln, d[ln]))
            out.append("          </lines>")
            out.append("        </class>")
        out.append("      </classes>")
        out.append("    </package>")
    out += ["  </packages>", "</coverage>"]
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------------------------- SRS + protocols
def srs_csv():
    import csv
    import io
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\r\n")
    w.writerow(["ID", "Title", "Type", "Status", "Safety Class", "Verification Method", "Parent"])
    for k in sorted(fw.SRS):
        t, cl, st, vm, par = fw.SRS[k]
        w.writerow([k, t, "Software Requirement", st, cl, vm, par])
    return "﻿" + b.getvalue()


PROTOCOLS = [
    ("TP-012", "D", "Audible alarm sound pressure level at 1 m", "SRS-003;SRS-011", "Released", "Niamh Gallagher", "2025-10-02"),
    ("TP-019", "B", "Power-on self-check with sensor fault injection", "SRS-001;SRS-004;SRS-005;SRS-044", "Released", "Ciarán Ó Briain", "2026-03-11"),
    ("TP-031", "A", "Low-rate mode switching on the flow rig", "SRS-031;SRS-034", "Released", "Aoife Mulcahy", "2024-11-04"),
    ("TP-031", "B", "Low-rate mode switching on the flow rig", "SRS-031;SRS-034", "Superseded", "Aoife Mulcahy", "2025-06-20"),
    ("TP-036", "A", "Low-rate hysteresis on the flow rig", "SRS-034", "Draft", "Aoife Mulcahy", ""),
    ("TP-044", "C", "Occlusion alarm time on the pressure rig at 900 mmHg", "SRS-041;SRS-043;SRS-045", "Released", "Ciarán Ó Briain", "2026-09-14"),
    ("TP-052", "A", "Low-rate occlusion detection time, 0.5 to 5 ml/h", "SRS-046", "Released", "Aoife Mulcahy", "2026-10-30"),
    ("TP-060", "A", "Battery runtime at 25 ml/h", "SRS-070;SRS-071;SRS-072", "Released", "Niamh Gallagher", "2026-01-15"),
    ("TP-071", "B", "Door-open stop timing", "SRS-120;SRS-121", "Released", "Dermot Keane", "2025-11-28"),
]


def protocols_csv(rows):
    import csv
    import io
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["Protocol", "Rev", "Title", "Requirements", "Status", "Owner", "Approved"])
    for r in rows:
        w.writerow(r)
    return b.getvalue()


EXCEPTIONS = [
    {"req": "SRS-045", "protocol": "TP-044", "owner": "Ciarán Ó Briain", "date": "2026-11-20",
     "reason": "alarm timing needs the pressure rig; host tests cannot time the buzzer"},
    {"req": "SRS-044", "protocol": "TP-019", "owner": "Ciarán Ó Briain", "date": "2026-11-20",
     "reason": "self-check runs on target only"},
    {"req": "SRS-034", "protocol": "TP-031", "owner": "Aoife Mulcahy", "date": "2026-11-20",
     "reason": "hysteresis test ignored on host"},
    {"req": "SRS-046", "protocol": "TP-052", "owner": "Aoife Mulcahy", "date": "2026-11-21",
     "reason": "detection time measured on the rig"},
]

CS7 = """# CS-7 Traceability tags (excerpt from the VP-300 software coding standard, rev F)

7.1 Every function in `src/` carries an `Implements:` tag in the comment block directly above it. The block
    touches the signature line: no blank line between them.

7.2 Every Unity test function (`test_*` in `test/`) carries a `Verifies:` tag in the comment block (or the
    one-line comment) directly above it.

7.3 Tags list requirement ids from the SRS (`SRS-nnn`), separated by commas or spaces. A long list may continue on
    the next comment line; the line being continued ends with a comma:

        /*
         * Raise (latch) an alarm and re-select the presented one.
         * Implements: SRS-015, SRS-020, SRS-021,
         *             SRS-024
         */

7.4 Layout: the function signature starts at column 0 on one line, the opening brace is alone on the next line at
    column 0, and the closing brace is alone at column 0. (clang-format profile `vp300`, BreakBeforeBraces: Allman.)

7.5 A tag names the requirement the code realises, not the one it happens to touch. Smoke and boot tests may
    list many ids; reviewers decide what counts as evidence.

7.6 For review records, a function runs from the first line of the comment block directly above its signature to
    its closing brace: a change to the comment or the tag is a change to the function.
"""


# ----------------------------------------------------------------------------------------------- PR construction
def ins_before(fn, anchor, new):
    i = fn.body.index(anchor)
    fn.body[i:i] = new


def ins_after(fn, anchor, new):
    i = fn.body.index(anchor) + 1
    fn.body[i:i] = new


def repl(fn, old, new):
    i = fn.body.index(old)
    fn.body[i] = new


def pr412_v1(base):
    t = fw.clone(base)
    oc = t["src/occlusion.c"]
    i = max(k for k, l in enumerate(oc.head) if l.startswith("#define"))
    oc.head[i + 1:i + 1] = ["#define OCCL_LOW_RATE_LIMIT_ML_H      5U",
                            "#define OCCL_LOW_RATE_CONFIRM_SAMPLES 2U",
                            "#define OCCL_LOW_RATE_VOLUME_UL      250UL",
                            "#define OCCL_LOW_RATE_MAX_WINDOW_MS   900000UL"]
    ins_before(oc.fn("occl_set_threshold"), "    return PUMP_OK;", ["    eventlog_record(EVT_OCCL_THRESHOLD_SET, (uint32_t)mmhg);"])
    repl(oc.fn("occl_reset_baseline"), "    s_baseline_mmhg = pressure_read_mmhg();", "    s_baseline_mmhg = pressure_filtered_mmhg();")
    ev = oc.fn("occl_evaluate")
    ins_after(ev, "    uint16_t delta = 0U;", ["    uint8_t confirm = OCCL_CONFIRM_SAMPLES;"])
    ins_before(ev, "    if (delta >= s_threshold_mmhg)", ["    if (flow_ctrl_rate_ml_h() < OCCL_LOW_RATE_LIMIT_ML_H)", "    {",
                                                         "        confirm = OCCL_LOW_RATE_CONFIRM_SAMPLES;", "    }"])
    k = ev.body.index("        s_over_count = 0U;") + 2
    ev.body[k:k] = ["    if (delta > (uint16_t)(3U * s_threshold_mmhg))", "    {", "~       s_over_count = confirm;", "    }"]
    repl(ev, "    if (s_over_count >= OCCL_CONFIRM_SAMPLES)", "    if (s_over_count >= confirm)")
    ev.summary = ["Called every 20 ms from the delivery loop.",
                  "Confirms an occlusion after OCCL_CONFIRM_SAMPLES samples over the threshold,",
                  "or OCCL_LOW_RATE_CONFIRM_SAMPLES below 5 ml/h (CR-2291)."]
    win = fw.Fn("occl_low_rate_window_ms", "uint32_t occl_low_rate_window_ms(uint16_t rate_ml_h)", ["SRS-046", "SRS-146"],
                ["Longest time to wait for the line pressure to build at a low rate (CR-2291)."], """
    uint32_t window_ms = OCCL_LOW_RATE_MAX_WINDOW_MS;

    if (rate_ml_h == 0U)
    {
!       return window_ms;
    }
    window_ms = ((OCCL_LOW_RATE_VOLUME_UL * 3600UL) / (uint32_t)rate_ml_h) / 1000UL;
    if (window_ms > OCCL_LOW_RATE_MAX_WINDOW_MS)
    {
!       window_ms = OCCL_LOW_RATE_MAX_WINDOW_MS;
    }
    return window_ms;""", cov="main")
    oc.fns.insert([f.name for f in oc.fns].index("occl_evaluate") + 1, win)

    fc = t["src/flow_ctrl.c"]
    i = max(k for k, l in enumerate(fc.head) if l.startswith("#define"))
    fc.head[i + 1:i + 1] = ["#define FLOW_LOW_RATE_OFF_X10   60U"]
    lr = fc.fn("flow_ctrl_low_rate_mode")
    lr.tag_lines = [" * Implements: SRS-031 SRS-034"]
    lr.summary = ["Select low-rate stepping (1 s pulses) for slow rates, with hysteresis between 5 and 6 ml/h."]
    lr.body = """    if (s_rate_x10 < FLOW_LOW_RATE_ON_X10)
    {
        s_low_rate = true;
    }
    else if (s_rate_x10 > FLOW_LOW_RATE_OFF_X10)
    {
        s_low_rate = false;
    }
    else
    {
        /* between 5 and 6 ml/h: keep the current mode */
    }
    return s_low_rate;""".split("\n")

    pf = t["src/pressure.c"].fn("pressure_filter_sample")
    pf.summary = ["IIR low-pass on the raw ADC sample (tau about 0.3 s at 50 Hz, faster settling for CR-2291)."]
    repl(pf, "    s_filtered_mmhg = (uint16_t)((((uint32_t)s_filtered_mmhg * 7U) + (uint32_t)mmhg) / 8U);",
         "    s_filtered_mmhg = (uint16_t)((((uint32_t)s_filtered_mmhg * 3U) + (uint32_t)mmhg) / 4U);")

    am = t["src/alarm_mgr.c"]
    ins_after(am.fn("alarm_raise"), "    s_raised_seq[id] = ++s_seq;",
              ["    if (id == ALARM_OCCLUSION_DOWNSTREAM)", "    {", "        s_silenced_until_ms = 0UL;", "    }"])
    am.fns = [f for f in am.fns if f.name != "alarm_occl_legacy_debounce"]

    st = t["src/selftest.c"].fn("selftest_occlusion_sensor")
    ins_before(st, "    return SELFTEST_PASS;", ["    (void)pressure_calibrate_zero();"])

    to = t["test/test_occlusion.c"]
    to.head = [l.replace('"fake_pressure.h"', '"fake_pressure.h"\n#include "fake_flow.h"') for l in to.head]
    ins_before(to.fn("test_occl_alarm_after_confirm_samples"), "    occl_set_threshold(300U);", ["    fake_flow_set_rate_ml_h(25U);"])
    to.fns.append(fw.T("test_occl_low_rate_window_at_1ml_h", ["SRS-046"], """
    TEST_ASSERT_EQUAL_UINT32(900000UL, occl_low_rate_window_ms(1U));"""))
    tf = t["test/test_flow_ctrl.c"]
    tf.fns.insert([f.name for f in tf.fns].index("test_rate_ml_h_rounds_down"), fw.T("test_low_rate_mode_hysteresis", ["SRS-034"], """
    TEST_IGNORE_MESSAGE("needs the rig timing model, see CR-2240");
    flow_ctrl_set_rate(49U);
    flow_ctrl_set_rate(55U);
    TEST_ASSERT_TRUE(flow_ctrl_low_rate_mode());"""))
    t["CHANGELOG.md"] = t["CHANGELOG.md"].replace("# Changelog\n\n", "# Changelog\n\n## Unreleased\n\n- CR-2291: faster downstream occlusion detection below 5 ml/h.\n\n")
    return t


PR412_FAILS = {("test_occlusion", "test_occl_low_rate_window_at_1ml_h"): "Expected 900000 Was 900",
               ("test_pressure", "test_init_defaults"): "Expected 0 Was 12"}
PR412_RERUN_FAILS = {("test_occlusion", "test_occl_low_rate_window_at_1ml_h"): "Expected 900000 Was 900",
                     ("test_occlusion", "test_init_defaults"): "Expected 300 Was 0"}


def pr412_v2(v1):
    t = fw.clone(v1)
    oc = t["src/occlusion.c"]
    clamp = fw.Fn("occl_clamp_rate", "static uint16_t occl_clamp_rate(uint16_t rate_ml_h)", [],
                  ["Clamp a rate to the range the low-rate window is defined for."], """
    if (rate_ml_h > OCCL_LOW_RATE_LIMIT_ML_H)
    {
!       return OCCL_LOW_RATE_LIMIT_ML_H;
    }
    return rate_ml_h;""", cov="main")
    oc.fns.insert([f.name for f in oc.fns].index("occl_low_rate_window_ms"), clamp)
    win = oc.fn("occl_low_rate_window_ms")
    repl(win, "    window_ms = ((OCCL_LOW_RATE_VOLUME_UL * 3600UL) / (uint32_t)rate_ml_h) / 1000UL;",
         "    window_ms = (OCCL_LOW_RATE_VOLUME_UL * 3600UL) / (uint32_t)occl_clamp_rate(rate_ml_h);")
    rb = oc.fn("occl_reset_baseline")
    rb.body.append("    s_state = OCCL_STATE_MONITORING;")
    ev = oc.fn("occl_evaluate")
    repl(ev, "~       s_over_count = confirm;", "!       s_over_count = confirm;")
    to = t["test/test_occlusion.c"]
    to.fns.append(fw.T("test_occl_spike_confirms_immediately", ["SRS-041"], """
    fake_pressure_set_mmhg(0U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(1000U);
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_ALARM, occl_evaluate());"""))
    tp = t["test/test_pressure.c"].fn("test_init_defaults")
    tp.body = ["    pressure_filter_sample(0U);", "    TEST_ASSERT_EQUAL_UINT16(0U, pressure_filtered_mmhg());"]
    t["CHANGELOG.md"] = t["CHANGELOG.md"].replace("below 5 ml/h.\n", "below 5 ml/h.\n- CR-2291: review fixes (window units, rate clamp).\n")
    return t


def pr418(base):
    t = fw.clone(base)
    to = t.pop("test/test_occlusion.c")
    to.path = "test/occlusion/test_occlusion_downstream.c"
    to.head = [l.replace("test_occlusion.c - Unity tests (Ceedling)", "test_occlusion_downstream.c - Unity tests (Ceedling), downstream occlusion")
               for l in to.head]
    to.fns = [f for f in to.fns if f.name != "test_occl_baseline_after_door_open"]
    to.fn("test_occl_alarm_after_confirm_samples").body.append("    TEST_ASSERT_TRUE(alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM));")
    t[to.path] = to
    t["test/occlusion/support/fake_pressure.c"] = t.pop("test/support/fake_pressure.c")
    t["test/occlusion/support/fake_pressure.h"] = t.pop("test/support/fake_pressure.h")
    t["project.yml"] = t["project.yml"].replace("    - -:test/support\n", "    - -:test/support\n    - -:test/occlusion/support\n") \
                                       .replace("  :support:\n    - test/support\n", "  :support:\n    - test/support\n    - test/occlusion/support\n")
    gs = t["src/occlusion.c"].fn("occl_get_state")
    gs.body = ["    if ((s_state == OCCL_STATE_ALARM) && !alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM))", "    {",
               "!       s_state = OCCL_STATE_IDLE;", "    }", "    return s_state;"]
    gs.summary = ["Current monitor state; an acknowledged alarm returns the monitor to idle (CR-2304)."]
    t["CHANGELOG.md"] = t["CHANGELOG.md"].replace("# Changelog\n\n", "# Changelog\n\n## Unreleased\n\n- CR-2304: occlusion tests moved to test/occlusion/; state after acknowledge.\n\n")
    return t


# ----------------------------------------------------------------------------------------------- release r3.2
AUTHORS = ["tkelleher", "mwalsh", "sdevlin", "rbarrett", "enolan", "kfinnegan", "pmoran", "ocasey"]
NEW_SUFFIX = ["status", "fault_count", "clear_fault", "diag_snapshot", "last_sample", "margin", "self_check", "reset_stats"]
UNKNOWN_IDS = ["SRS-057", "SRS-086", "SRS-117", "SRS-138"]


def ret_of(sig):
    parts = sig.split()
    return parts[1] if parts[0] == "static" else parts[0]


def guard_lines(fn, mark):
    r = ret_of(fn.sig)
    val = {"void": "return;", "bool": "return false;", "pump_status_t": "return PUMP_ERR_STATE;"}.get(r)
    if val is None and r.startswith(("uint", "int")):
        val = "return 0U;"
    if val is None:
        return None
    return ["    if (pump_mode_get() == PUMP_MODE_SERVICE)", "    {", mark + "       " + val, "    }"]


FORCED = {5: "untagged", 12: "unknown", 19: "ignore_rel", 27: "untagged", 38: "unknown", 50: "ignore_rel", 55: "unknown"}


def release(base, rng):
    import re
    snaps = [("r3.1", base)]
    prs = []
    cur = base
    added_fns = []

    def test_path(t, mod):
        return next((q for q in sorted(t) if q.endswith("/test_%s.c" % mod)), None)

    def op_tweak(t, cf, fn):
        cand = [i for i, l in enumerate(fn.body) if re.search(r"\b\d+U?L?\b", l) and l[:1] != "~"
                and not fw.nonexec(l.lstrip("!").strip())]
        if not cand:
            return None
        i = rng.choice(cand)
        m = list(re.finditer(r"\b(\d+)(U?L?)\b", fn.body[i]))[0]
        old = int(m.group(1))
        new = old + rng.choice([1, 2]) if old in (0, 1, 2, 3, 4) else old * 2
        fn.body[i] = fn.body[i][:m.start()] + str(new) + m.group(2) + fn.body[i][m.end():]
        return fn

    def op_guard(t, cf, fn):
        g = guard_lines(fn, rng.choice(["!", "~"]))
        if g is None or any("PUMP_MODE_SERVICE" in l for l in fn.body):
            return None
        j = 0
        while j < len(fn.body) and re.match(r"^    [a-z_0-9]+_t\s+\w+ = |^    bool \w+ = ", fn.body[j]):
            j += 1
        if j and j < len(fn.body) and fn.body[j] == "":
            j += 1
        fn.body[j:j] = g + ([""] if j == 0 else [])
        return fn

    def op_retag(t, cf, fn):
        pool = sorted({i for f in cf.fns for i in f.tags} - set(fn.tags))
        if fn.tag_lines is not None or not pool or not fn.tags:
            return None
        fn.tags = sorted(fn.tags + [rng.choice(pool)])
        return fn

    def op_newfn(t, cf, fn, tags=None):
        if not hasattr(cf, "prefix") or cf.abc[0] is None:
            return None
        p = cf.prefix
        names = [f.name for f in cf.fns]
        suf = next((s for s in rng.sample(NEW_SUFFIX, len(NEW_SUFFIX)) if "%s_%s" % (p, s) not in names), None)
        if suf is None:
            return None
        kind = rng.choice(["get", "reset", "limit", "tick"])
        a, b, c = cf.abc
        name = "%s_%s" % (p, suf)
        sig, _, body = fw.body_for(kind, p, cf.P, a, b, c)
        if tags is None:
            pool = sorted({i for f in cf.fns for i in f.tags})
            tags = [rng.choice(pool)]
        nf = fw.Fn(name, sig % name, tags, ["%s." % suf.replace("_", " ").capitalize()], body)
        nf.kind = kind
        nf.cov = rng.choice(["full", "main", "none"]) if cf.module in fw.TESTED else "none"
        cf.fns.insert(rng.randrange(1, len(cf.fns) + 1), nf)
        added_fns.append(name)
        tp = test_path(t, cf.module)
        if tags and tp and rng.random() < 0.6:
            t[tp].fns.append(fw.T("test_%s_after_init" % name, tags, "\n    %s_init();\n    TEST_PASS();" % p))
        return nf

    def op_delfn(t, cf, fn):
        cands = [f for f in cf.fns if f.name in added_fns] or [f for f in cf.fns if getattr(f, "kind", "") in ("tick", "reset")]
        if not cands:
            return None
        fn = rng.choice(cands)
        cf.fns = [f for f in cf.fns if f.name != fn.name]
        tp = test_path(t, cf.module)
        if tp:
            t[tp].fns = [f for f in t[tp].fns if not f.name.startswith("test_%s_" % fn.name)]
        return fn

    def op_test(t, cf, fn):
        tp = test_path(t, cf.module)
        if tp is None or not fn.tags:
            return None
        nm = "test_%s_%s" % (fn.name, rng.choice(["boundary", "after_reset", "repeated", "max_input"]))
        if nm in [f.name for f in t[tp].fns]:
            return None
        body = "\n    %s_init();\n    TEST_PASS();" % cf.prefix if hasattr(cf, "prefix") else "\n    TEST_PASS();"
        t[tp].fns.append(fw.T(nm, list(fn.tags), body))
        op_tweak(t, cf, fn)
        return fn

    def op_ignore_rel(t, cf, fn):
        tp = test_path(t, cf.module)
        if tp is None or not fn.tags or set(fn.tags) & set(fw.SMOKE_IDS):
            return None
        rel = [f for f in t[tp].fns if f.name.startswith("test_") and set(f.verifies and f.tags or []) & set(fn.tags)]
        if not rel or op_tweak(t, cf, fn) is None:
            return None
        for f in rel:
            if not any("TEST_IGNORE" in l for l in f.body):
                f.body.insert(0, '    TEST_IGNORE_MESSAGE("waiting for the new %s fixture");' % cf.module)
        return fn

    OPS = {"tweak": op_tweak, "guard": op_guard, "retag": op_retag, "newfn": op_newfn, "delfn": op_delfn, "test": op_test}
    for k in range(60):
        prn = 431 + k
        t = fw.clone(cur)
        srcs = [p for p in sorted(t) if p.startswith("src/") and p.endswith(".c") and not isinstance(t[p], str)]
        ops_done, fails, touched_fns = [], {}, []
        if k == 21:
            t["README.md"] = t["README.md"].replace("## Traceability", "## Traceability\n\nChange-impact records: run the tracegate gate on every pull request.")
            ops_done.append(("docs", "README"))
        else:
            for _ in range(rng.choice([1, 1, 2, 2, 2, 3])):
                path = rng.choice(srcs)
                cf = t[path]
                fn = rng.choice(cf.fns)
                first = rng.choice(["tweak", "tweak", "guard", "guard", "retag", "newfn", "delfn", "test"])
                for op in [first, "tweak", "guard", "retag"]:
                    r = OPS[op](t, cf, fn)
                    if r is not None:
                        ops_done.append((op, r.name))
                        touched_fns.append(r)
                        break
            forced = FORCED.get(k)
            if forced:
                tested = [p for p in srcs if t[p].module in fw.TESTED and hasattr(t[p], "prefix") and t[p].abc[0] is not None]
                for _ in range(20):
                    cf = t[rng.choice(tested)]
                    fn = rng.choice(cf.fns)
                    if forced == "untagged":
                        r = op_newfn(t, cf, fn, tags=[])
                    elif forced == "unknown":
                        r = op_newfn(t, cf, fn, tags=[UNKNOWN_IDS[k % len(UNKNOWN_IDS)]])
                    else:
                        r = op_ignore_rel(t, cf, fn)
                    if r is not None:
                        ops_done.append((forced, r.name))
                        touched_fns.append(r)
                        break
                else:
                    raise SystemExit("forced op %s failed at %d" % (forced, k))
            if k in (17, 44):
                mod = "air_in_line" if k == 17 else "battery"
                old = "test/test_%s.c" % mod
                if old in t:
                    cfx = t.pop(old)
                    cfx.path = "test/%s/test_%s.c" % (mod, mod)
                    cfx.head = [l.replace("(Ceedling)", "(Ceedling), moved to its module folder") for l in cfx.head]
                    t[cfx.path] = cfx
                    ops_done.append(("move", old))
            if rng.random() < 0.15:
                ts = ref.tests_in(fw.render_tree(t)[0])
                ids = {i for f in touched_fns for i in f.tags}
                cand = [x for x in ts if set(x["verifies"]) & ids and not x["ignored"] and not x["generic"]]
                if cand:
                    x = rng.choice(cand)
                    fails[(x["suite"], x["name"])] = rng.choice(["Expected 1 Was 0", "Expected TRUE Was FALSE", "Expected 0 Was 3"])
        t["CHANGELOG.md"] = t["CHANGELOG.md"].replace("# Changelog\n\n", "# Changelog\n\n- CR-%d: %s (PR %d)\n" % (
            2300 + k, ", ".join("%s %s" % o for o in ops_done), prn), 1)
        op0, name0 = ops_done[0]
        mod0 = next((t[p].module for p in srcs if p in t and any(f.name == name0 for f in t[p].fns)), None)
        if mod0 is None:
            mod0 = next((cfb.module for cfb in cur.values() if not isinstance(cfb, str) and cfb.path.startswith("src/")
                         and any(f.name == name0 for f in cfb.fns)), None)
        verb = {"tweak": "adjust %s", "guard": "refuse %s in service mode", "retag": "trace %s to the SRS",
                "newfn": "add %s", "untagged": "add %s", "unknown": "add %s", "delfn": "remove %s",
                "test": "more tests for %s", "ignore_rel": "rework %s", "docs": "gate note in the %s", "move": "move %s"}[op0] % name0
        mt = fw.MODULE_TITLES.get(mod0) or "docs"
        title = "%s: %s (CR-%d)" % (mt[0].upper() + mt[1:], verb, 2300 + k)
        prs.append({"pr": prn, "title": title, "author": AUTHORS[k % len(AUTHORS)], "fails": fails, "ops": ops_done})
        snaps.append(("pr%d" % prn, t))
        cur = t
    return snaps, prs


def build_release(srs):
    rng = random.Random(3202)
    base = fw.base_tree()
    snaps, prs = release(base, rng)
    R = os.path.join(EV, "release", "r3.2")
    if os.path.isdir(R):
        shutil.rmtree(R)
    rendered = []
    for name, tree in snaps:
        files, cov = fw.render_tree(tree)
        write_tree(os.path.join(R, "snapshots", name), files)
        rendered.append((name, files, cov))
    idx = ["pr,title,author,base,head,diff,junit,coverage"]
    per, tot = [], {}
    for k, pr in enumerate(prs):
        (bn, bf, _), (hn, hf, hc) = rendered[k], rendered[k + 1]
        n = pr["pr"]
        diff = git_diff(bf, hf)
        wfile(os.path.join(R, "prs", "pr%d.diff" % n), diff)
        jx = junit_xml(hf, pr["fails"])
        if n == 447:
            pass  # CI archived no test report for this build
        elif n == 463:
            wfile(os.path.join(R, "prs", "junit_pr%d.xml" % n), jx[: int(len(jx) * 0.58)])
        else:
            wfile(os.path.join(R, "prs", "junit_pr%d.xml" % n), jx)
        cx = cobertura_xml(hf, hc, n, 1777000000 + 3600 * k)
        wfile(os.path.join(R, "prs", "coverage_pr%d.xml" % n), cx)
        title = pr["title"].replace('"', "'")
        idx.append('%d,"%s",%s,snapshots/%s,snapshots/%s,prs/pr%d.diff,prs/junit_pr%d.xml,prs/coverage_pr%d.xml'
                   % (n, title, pr["author"], bn, hn, n, n, n))
        if n == 447:
            per.append({"pr": n, "error": "missing junit_pr447.xml"})
            continue
        if n == 463:
            per.append({"pr": n, "error": "junit_pr463.xml is not valid XML (truncated)"})
            continue
        im = ref.impact(diff, bf, hf, srs, jx, cx)
        s = summarise(im)
        s["pr"] = n
        per.append(s)
        for key, v in s.items():
            if key != "pr" and isinstance(v, int):
                tot[key] = tot.get(key, 0) + v
    wfile(os.path.join(R, "index.csv"), "\n".join(idx) + "\n")
    tot["prs_ok"] = sum(1 for p in per if "error" not in p)
    tot["prs_error"] = sum(1 for p in per if "error" in p)
    return {"per_pr": {"pr%d" % p["pr"]: p for p in per}, "totals": tot}


def summarise(im):
    c = {"VERIFIED": 0, "FAILED": 0, "NOT RUN": 0, "NO TEST": 0, "UNVERIFIED": 0, "UNKNOWN": 0}
    for r in im["reqs"].values():
        c[r["gate"]] = c.get(r["gate"], 0) + 1
    recs = [r for r in im["changed"]["records"] if r["function"] != ref.FILE_SCOPE]
    return {"functions_changed": len(recs),
            "src_functions_changed": sum(1 for r in recs if r["file"].startswith("src/")),
            "reqs_touched": sum(1 for r in im["reqs"].values() if r["known"]),
            "verified": c["VERIFIED"], "failed": c["FAILED"], "not_run": c["NOT RUN"], "no_test": c["NO TEST"],
            "unverified_generic": c["UNVERIFIED"], "unknown_ids": c["UNKNOWN"], "untraced": len(im["untraced"]),
            "functions_not_fully_executed": sum(1 for v in im["coverage"].values() if v["status"] in ("PARTLY", "NOT EXECUTED")),
            "verification_removed": len(im["moves"]["verification_removed"])}


# ----------------------------------------------------------------------------------------------- truth helpers
def fn_view(im):
    out = {}
    for r in im["changed"]["records"]:
        key = (r["file"] + "::" + r["function"]).replace(".", "_")
        out[key] = {"file": r["file"], "function": r["function"], "status": r["status"],
                    "added": len(r["added"]), "removed": len(r["removed"]),
                    "added_ranges": ["%d-%d" % tuple(x) if x[0] != x[1] else "%d" % x[0] for x in r["added_ranges"]],
                    "removed_ranges": ["%d-%d" % tuple(x) if x[0] != x[1] else "%d" % x[0] for x in r["removed_ranges"]],
                    "implements": sorted(set(r["old_impl"] + r["new_impl"]))}
    return out


def main():
    base = fw.base_tree()
    v1 = pr412_v1(base)
    v2 = pr412_v2(v1)
    t418 = pr418(base)
    bf, bc = fw.render_tree(base)
    f1, c1 = fw.render_tree(v1)
    f2, c2 = fw.render_tree(v2)
    f8, c8 = fw.render_tree(t418)

    for d in (os.path.join(EV, "prs"), CI):
        if os.path.isdir(d):
            shutil.rmtree(d)
    srs_text = srs_csv()
    wfile(os.path.join(EV, "srs", "srs_export_2026-11-18.csv"), srs_text)
    wfile(os.path.join(EV, "notes", "CS-7_traceability_tags.md"), CS7)
    wfile(os.path.join(EV, "manual", "test_protocols.csv"), protocols_csv(PROTOCOLS))
    srs = ref.read_srs(srs_text)

    P412 = os.path.join(EV, "prs", "pr412")
    write_tree(os.path.join(P412, "base"), bf)
    write_tree(os.path.join(P412, "head"), f1)
    d412 = git_diff(bf, f1)
    wfile(os.path.join(P412, "pr412.diff"), d412)
    j412 = junit_xml(f1, PR412_FAILS)
    wfile(os.path.join(P412, "junit_pr412.xml"), j412)
    x412 = cobertura_xml(f1, c1, 412, 1779262800)
    wfile(os.path.join(P412, "coverage_pr412.xml"), x412)

    V2 = os.path.join(P412, "v2")
    write_tree(os.path.join(V2, "head"), f2)
    d412v2 = git_diff(bf, f2)
    d12 = git_diff(f1, f2)
    wfile(os.path.join(V2, "pr412_v2.diff"), d412v2)
    wfile(os.path.join(V2, "pr412_v1_to_v2.diff"), d12)
    j412v2 = junit_xml(f2, {})
    wfile(os.path.join(V2, "junit_pr412_v2.xml"), j412v2)
    x412v2 = cobertura_xml(f2, c2, 412, 1779440400)
    wfile(os.path.join(V2, "coverage_pr412_v2.xml"), x412v2)

    P418 = os.path.join(EV, "prs", "pr418")
    write_tree(os.path.join(P418, "base"), bf)
    write_tree(os.path.join(P418, "head"), f8)
    d418 = git_diff(bf, f8)
    wfile(os.path.join(P418, "pr418.diff"), d418)
    j418 = junit_xml(f8, {})
    wfile(os.path.join(P418, "junit_pr418.xml"), j418)
    x418 = cobertura_xml(f8, c8, 418, 1779354000)
    wfile(os.path.join(P418, "coverage_pr418.xml"), x418)

    # check-only inputs
    jre = junit_xml(f1, PR412_RERUN_FAILS)
    wfile(os.path.join(CI, "junit_pr412_rerun.xml"), jre)
    prot2 = [r for r in PROTOCOLS] + [("TP-044", "D", "Occlusion alarm time on the pressure rig at 900 mmHg", "SRS-041;SRS-043;SRS-045",
                                        "Draft", "Ciarán Ó Briain", "")]
    prot2 = [r if not (r[0] == "TP-044" and r[1] == "C") else r[:4] + ("Superseded",) + r[5:] for r in prot2]
    wfile(os.path.join(CI, "test_protocols_tp044_rev_d.csv"), protocols_csv(prot2))
    wfile(os.path.join(CI, "empty.diff"), "")

    # ---------------------------------------------------------------- truth
    T = {}
    im1 = ref.impact(d412, bf, f1, srs, j412, x412, generic_rule=False)
    im1g = ref.impact(d412, bf, f1, srs, j412, x412, generic_rule=True)
    ch = im1["changed"]
    hdr_guess = sorted({h for fd in ref.parse_diff(d412) for _, h in fd["headers"] if h}
                       - set())
    T["s1"] = {"functions": fn_view(im1), "other_files": ch["other"],
               "changed_src_functions": sorted(r["function"] for r in ch["records"] if r["file"].startswith("src/") and r["function"] != ref.FILE_SCOPE),
               "changed_test_functions": sorted(r["function"] for r in ch["records"] if r["file"].startswith("test/") and r["function"] != ref.FILE_SCOPE),
               "file_scope_files": sorted(r["file"] for r in ch["records"] if r["function"] == ref.FILE_SCOPE),
               "hunk_headers": hdr_guess, "files": len(ch["files"]),
               "header_only_functions": sorted({h.split("(")[0].split()[-1] for h in hdr_guess if "(" in h and not h.rstrip().endswith(";")}
                                               - {r["function"] for r in ch["records"]})}
    T["s2"] = {"touched": sorted(im1["reqs"]), "known_touched": sorted(k for k, v in im1["reqs"].items() if v["known"]),
               "unknown": sorted(k for k, v in im1["reqs"].items() if not v["known"]),
               "obsolete": sorted(k for k, v in im1["reqs"].items() if v["known"] and v["srs_status"] == "Obsolete"),
               "untraced": im1["untraced"], "reqs": {k.replace("-", "_"): v["functions"] for k, v in im1["reqs"].items()}}
    T["s3"] = {"status": {k.replace("-", "_"): v["status"] for k, v in im1["reqs"].items() if v["known"]},
               "counts": {}}
    for v in T["s3"]["status"].values():
        T["s3"]["counts"][v] = T["s3"]["counts"].get(v, 0) + 1
    imr = ref.impact(d412, bf, f1, srs, jre, x412, generic_rule=False)
    T["s3"]["rerun_status"] = {k.replace("-", "_"): v["status"] for k, v in imr["reqs"].items() if v["known"]}
    T["s4"] = {"coverage": im1["coverage"]}
    im418 = ref.impact(d418, bf, f8, srs, j418, x418, generic_rule=False)
    T["s5"] = {"renames": im418["changed"]["renames"], "functions": fn_view(im418), "moves": im418["moves"],
               "status": {k.replace("-", "_"): v["status"] for k, v in im418["reqs"].items() if v["known"]},
               "pr412_moves": im1["moves"]}
    T["s6"] = {"status": {k.replace("-", "_"): v["status"] for k, v in im1g["reqs"].items() if v["known"]},
               "generic_tests": sorted("%s::%s" % (t["path"], t["name"]) for t in ref.tests_in(f1) if t["generic"]),
               "eight_tag_tests": sorted("%s::%s" % (t["path"], t["name"]) for t in ref.tests_in(f1) if len(t["verifies"]) == 8)}
    prot = ref.read_protocols(protocols_csv(PROTOCOLS))
    T["s7"] = {"judgement": {e["req"].replace("-", "_"): list(ref.judge_exception(e, prot)) for e in EXCEPTIONS}}
    im7 = ref.impact(d412, bf, f1, srs, j412, x412, generic_rule=True, exceptions=EXCEPTIONS, protocols=prot)
    T["s7"]["gate"] = {k.replace("-", "_"): v["gate"] for k, v in im7["reqs"].items() if v["known"]}
    prot_d = ref.read_protocols(protocols_csv(prot2))
    im7d = ref.impact(d412, bf, f1, srs, j412, x412, generic_rule=True, exceptions=EXCEPTIONS, protocols=prot_d)
    T["s7"]["gate_tp044_rev_d"] = {k.replace("-", "_"): v["gate"] for k, v in im7d["reqs"].items() if v["known"]}
    # s8: interdiff v1 -> v2, stale exceptions, v2 gate
    chi = ref.changed(d12, f1, f2)
    since = sorted(r["function"] for r in chi["records"] if r["file"].startswith("src/") and r["function"] != ref.FILE_SCOPE)
    since_tests = sorted(r["function"] for r in chi["records"] if r["file"].startswith("test/") and r["function"] != ref.FILE_SCOPE)
    stale = sorted({i for r in chi["records"] if r["file"].startswith("src/") and r["function"] != ref.FILE_SCOPE
                    for i in r["old_impl"] + r["new_impl"]} & {e["req"] for e in EXCEPTIONS})
    im8 = ref.impact(d412v2, bf, f2, srs, j412v2, x412v2, generic_rule=True, exceptions=EXCEPTIONS, protocols=prot, stale_reqs=stale)
    T["s8"] = {"changed_since_v1": since, "tests_changed_since_v1": since_tests, "stale_exceptions": stale,
               "gate": {k.replace("-", "_"): v["gate"] for k, v in im8["reqs"].items() if v["known"]},
               "untraced": im8["untraced"], "coverage": im8["coverage"],
               "unknown": sorted(k for k, v in im8["reqs"].items() if not v["known"])}
    T["s10"] = {"rows": {}, "functions": sorted(r["function"] for r in im8["changed"]["records"]
                                                   if r["file"].startswith("src/") and r["function"] != ref.FILE_SCOPE)}
    for r in im8["changed"]["records"]:
        if r["file"].startswith("src/") and r["function"] != ref.FILE_SCOPE:
            ids = list(dict.fromkeys(r["old_impl"] + r["new_impl"]))
            T["s10"]["rows"][r["function"]] = {i.replace("-", "_"): im8["reqs"][i]["gate"] for i in ids}
    counts = {}
    for v in T["s8"]["gate"].values():
        counts[v] = counts.get(v, 0) + 1
    T["s8"]["counts"] = counts
    T["meta"] = {"git": subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()}

    if "--release" in sys.argv:
        T9 = build_release(srs)
        with open(os.path.join(TR, "release_r32.json"), "w") as f:
            json.dump(T9, f, indent=1, sort_keys=True, ensure_ascii=False)
            f.write("\n")
    os.makedirs(TR, exist_ok=True)
    with open(os.path.join(TR, "truth.json"), "w") as f:
        json.dump(T, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
