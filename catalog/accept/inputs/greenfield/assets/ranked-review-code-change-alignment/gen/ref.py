"""Reference implementations of the rules Orla states in the idea file (tracegate). Used by build.py to compute
truth/ from the real files it wrote (git diffs, trees, JUnit, Cobertura). Stdlib only.

Rules (as she states them):
- s1 function rule: a function runs from the first line of the comment block directly above its signature (no blank
  line between) to its closing '}' at column 0; the signature starts at column 0 and the next line is '{' alone.
  Added lines are placed in the new revision, removed lines in the old one; other lines are '(file scope)'.
- s2 tags: 'Implements:' / 'Verifies:' in a function's comment block, ids separated by commas or spaces; a tag line
  ending with ',' continues on the next comment line. A change touches the ids tagged on the function in the old OR
  the new revision. Only src/. A changed src/ function with no tag in either revision is untraced.
- s3 status: tests = test_* functions under test/ (new revision) whose Verifies lists the id; JUnit matched by suite
  (test file name without .c) AND test name. FAILED if any failed/errored, else VERIFIED if one passed, else NOT RUN
  if it has tests (missing from the report or skipped), else NO TEST.
- s4 coverage: an added line in src/ is executable if the Cobertura file has a <line> for it; executed if hits > 0.
  File absent from the coverage file -> no data.
- s5 renames: a test is the same test if it has the same name in a file git reports as renamed. A requirement that had
  tests in the old revision and none in the new one has lost its verification.
- s6 generic: a test whose Verifies lists more than 8 ids is generic; a requirement whose only passing tests are
  generic is UNVERIFIED.
- s7 exceptions: accepted only if the protocol's latest revision is Released and lists the requirement; an accepted
  exception turns NO TEST / NOT RUN / UNVERIFIED into MANUAL; FAILED stays FAILED.
- s8 amendments: an exception goes stale when a src/ function changed between the two heads implements (old or new
  tags) its requirement.
"""
import csv
import io
import re
import xml.etree.ElementTree as ET

FILE_SCOPE = "(file scope)"
ID_RE = re.compile(r"SRS-\d+")
GENERIC_LIMIT = 8


# ----------------------------------------------------------------------------------------------- diff
def parse_diff(text):
    files, cur = [], None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*) b/(.*)$", l)
            cur = {"old": m.group(1), "new": m.group(2), "status": "modified", "sim": None, "added": [], "removed": [],
                   "headers": []}
            files.append(cur)
        elif cur is not None and l.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@ ?(.*)$", l)
            o, n = int(m.group(1)), int(m.group(3))
            ol = int(m.group(2)) if m.group(2) is not None else 1
            nl = int(m.group(4)) if m.group(4) is not None else 1
            cur["headers"].append((n, m.group(5)))
            i += 1
            while (ol > 0 or nl > 0) and i < len(lines):
                h = lines[i]
                if h.startswith("\\"):
                    i += 1
                    continue
                c = h[:1]
                if c == "+":
                    cur["added"].append(n)
                    n += 1
                    nl -= 1
                elif c == "-":
                    cur["removed"].append(o)
                    o += 1
                    ol -= 1
                else:
                    o += 1
                    n += 1
                    ol -= 1
                    nl -= 1
                i += 1
            continue
        elif cur is not None:
            if l.startswith("new file mode"):
                cur["status"] = "added"
            elif l.startswith("deleted file mode"):
                cur["status"] = "deleted"
            elif l.startswith("similarity index "):
                cur["sim"] = int(l.split()[2].rstrip("%"))
            elif l.startswith("rename from "):
                cur["old"] = l[len("rename from "):]
                cur["status"] = "renamed"
            elif l.startswith("rename to "):
                cur["new"] = l[len("rename to "):]
        i += 1
    return files


def ranges(nums):
    nums = sorted(set(nums))
    out = []
    for x in nums:
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return out


# ----------------------------------------------------------------------------------------------- functions + tags
def _is_comment(l):
    s = l.strip()
    return s != "" and (s.startswith(("/*", "*", "//")) or s.endswith("*/"))


def tags_in(comment, kw):
    ids, cont = [], False
    for c in comment:
        s = c.strip()
        s = re.sub(r"^/\*+", "", s)
        s = re.sub(r"\*/$", "", s).strip()
        s = s.lstrip("*").strip()
        if cont:
            ids += ID_RE.findall(s)
            cont = s.endswith(",")
            continue
        m = re.search(kw + r":\s*(.*)$", s)
        if m:
            ids += ID_RE.findall(m.group(1))
            cont = m.group(1).rstrip().endswith(",")
    seen, out = set(), []
    for x in ids:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def functions(text):
    L = text.split("\n")
    out = []
    i = 0
    while i < len(L) - 1:
        l = L[i]
        if l and (l[0].isalpha() or l[0] == "_") and "(" in l and not l.rstrip().endswith(";") and L[i + 1] == "{":
            name = re.search(r"([A-Za-z_]\w*)\s*\(", l).group(1)
            j = i + 2
            while j < len(L) and L[j] != "}":
                j += 1
            k = i - 1
            while k >= 0 and _is_comment(L[k]):
                k -= 1
            comment = L[k + 1:i]
            body = L[i + 2:j]
            out.append({"name": name, "start": k + 2, "sig": i + 1, "end": j + 1,
                        "implements": tags_in(comment, "Implements"), "verifies": tags_in(comment, "Verifies"),
                        "ignored": any("TEST_IGNORE" in b for b in body)})
            i = j + 1
            continue
        i += 1
    return out


def fn_at(fns, ln):
    for f in fns:
        if f["start"] <= ln <= f["end"]:
            return f
    return None


def is_c(p):
    return p.endswith(".c") or p.endswith(".h")


def changed(diff_text, old_files, new_files):
    """-> {'files': [...], 'records': [...], 'renames': [...], 'other': [...]}"""
    recs, renames, other, flist = [], [], [], []
    for fd in parse_diff(diff_text):
        st = fd["status"]
        disp = fd["old"] if st == "deleted" else fd["new"]
        flist.append({"path": disp, "old": fd["old"], "status": st, "sim": fd["sim"],
                      "added": len(fd["added"]), "removed": len(fd["removed"])})
        if st == "renamed":
            renames.append({"old": fd["old"], "new": fd["new"], "similarity": fd["sim"]})
        if not is_c(disp):
            other.append(disp)
            continue
        otext = old_files.get(fd["old"], "") if st != "added" else ""
        ntext = new_files.get(fd["new"], "") if st != "deleted" else ""
        ofns, nfns = functions(otext), functions(ntext)
        on = {f["name"]: f for f in ofns}
        nn = {f["name"]: f for f in nfns}
        bucket = {}
        for ln in fd["added"]:
            f = fn_at(nfns, ln)
            bucket.setdefault(f["name"] if f else FILE_SCOPE, {"added": [], "removed": []})["added"].append(ln)
        for ln in fd["removed"]:
            f = fn_at(ofns, ln)
            bucket.setdefault(f["name"] if f else FILE_SCOPE, {"added": [], "removed": []})["removed"].append(ln)
        for name, b in bucket.items():
            if name == FILE_SCOPE:
                status = "file scope"
            elif name in nn and name not in on:
                status = "added"
            elif name in on and name not in nn:
                status = "deleted"
            else:
                status = "modified"
            o, n = on.get(name), nn.get(name)
            recs.append({"file": disp, "old_file": fd["old"], "function": name, "status": status,
                         "added": sorted(b["added"]), "removed": sorted(b["removed"]),
                         "added_ranges": ranges(b["added"]), "removed_ranges": ranges(b["removed"]),
                         "old_impl": o["implements"] if o else [], "new_impl": n["implements"] if n else [],
                         "test": disp.startswith("test/")})
    return {"files": flist, "records": recs, "renames": renames, "other": other}


# ----------------------------------------------------------------------------------------------- requirements
def read_srs(text):
    text = text.lstrip("﻿")
    rows = list(csv.DictReader(io.StringIO(text)))
    return {r["ID"].strip(): r for r in rows}


def touched(ch, srs):
    reqs, untraced = {}, []
    for r in ch["records"]:
        if not r["file"].startswith("src/") or r["function"] == FILE_SCOPE:
            continue
        ids = list(dict.fromkeys(r["old_impl"] + r["new_impl"]))
        if not ids:
            untraced.append(r["function"])
        for i in ids:
            reqs.setdefault(i, []).append(r["function"])
    out = {}
    for i, fns in sorted(reqs.items()):
        row = srs.get(i)
        out[i] = {"functions": sorted(set(fns)), "known": row is not None,
                  "srs_status": (row["Status"] if row else None),
                  "class": (row["Safety Class"] if row else None)}
    return out, sorted(set(untraced))


# ----------------------------------------------------------------------------------------------- tests, junit, coverage
def suite_of(path):
    return path.split("/")[-1][:-2]


def tests_in(files):
    out = []
    for p in sorted(files):
        if p.startswith("test/") and p.endswith(".c"):
            for f in functions(files[p]):
                if f["name"].startswith("test_"):
                    out.append({"path": p, "suite": suite_of(p), "name": f["name"], "verifies": f["verifies"],
                                "ignored": f["ignored"], "generic": len(f["verifies"]) > GENERIC_LIMIT})
    return out


def read_junit(text):
    root = ET.fromstring(text)
    res = {}
    for ts in root.iter("testsuite"):
        sname = ts.get("name")
        for tc in ts.iter("testcase"):
            if tc.find("failure") is not None or tc.find("error") is not None:
                r = "failed"
            elif tc.find("skipped") is not None:
                r = "skipped"
            else:
                r = "passed"
            res[(sname, tc.get("name"))] = r
    return res


def read_cobertura(text):
    root = ET.fromstring(text)
    out = {}
    for cl in root.iter("class"):
        fn = cl.get("filename")
        d = out.setdefault(fn, {})
        for ln in cl.iter("line"):
            d[int(ln.get("number"))] = int(ln.get("hits"))
    return out


def req_status(rid, tests, junit, generic_rule):
    ts = [t for t in tests if rid in t["verifies"]]
    if not ts:
        return "NO TEST", []
    res = [(t, junit.get((t["suite"], t["name"]), "missing")) for t in ts]
    names = ["%s/%s:%s" % (t["suite"], t["name"], r) for t, r in res]
    if any(r == "failed" for _, r in res):
        return "FAILED", names
    passed = [t for t, r in res if r == "passed"]
    if generic_rule:
        if any(not t["generic"] for t in passed):
            return "VERIFIED", names
        if passed:
            return "UNVERIFIED", names
    elif passed:
        return "VERIFIED", names
    return "NOT RUN", names


def coverage_of(ch, cov):
    out = {}
    for r in ch["records"]:
        if not r["file"].startswith("src/") or r["function"] == FILE_SCOPE or not r["file"].endswith(".c"):
            continue
        if not r["added"]:
            out[r["function"]] = {"status": "n/a", "executable": 0, "executed": 0, "not_executed": []}
            continue
        if r["file"] not in cov:
            out[r["function"]] = {"status": "no data", "executable": None, "executed": None, "not_executed": []}
            continue
        c = cov[r["file"]]
        ex = [l for l in r["added"] if l in c]
        run = [l for l in ex if c[l] > 0]
        nr = [l for l in ex if c[l] == 0]
        st = "n/a" if not ex else ("COVERED" if not nr else ("NOT EXECUTED" if not run else "PARTLY"))
        out[r["function"]] = {"status": st, "executable": len(ex), "executed": len(run), "not_executed": nr}
    return out


def test_moves(ch, old_files, new_files):
    rn = {r["old"]: r["new"] for r in ch["renames"]}
    old_t = tests_in(old_files)
    new_t = tests_in(new_files)
    ok = {(rn.get(t["path"], t["path"]), t["name"]) for t in old_t}
    nk = {(t["path"], t["name"]) for t in new_t}
    removed = sorted(ok - nk)
    added = sorted(nk - ok)
    old_by = {}
    for t in old_t:
        for i in t["verifies"]:
            old_by.setdefault(i, 0)
            old_by[i] += 1
    new_by = {}
    for t in new_t:
        for i in t["verifies"]:
            new_by[i] = new_by.get(i, 0) + 1
    lost = sorted(i for i in old_by if i not in new_by)
    return {"tests_removed": ["%s::%s" % x for x in removed], "tests_added": ["%s::%s" % x for x in added],
            "verification_removed": lost}


# ----------------------------------------------------------------------------------------------- exceptions
def read_protocols(text):
    rows = list(csv.DictReader(io.StringIO(text.lstrip("﻿"))))
    latest = {}
    for r in rows:
        p = r["Protocol"].strip()
        if p not in latest or r["Rev"].strip() > latest[p]["Rev"].strip():
            latest[p] = r
    return latest


def judge_exception(exc, protocols):
    p = protocols.get(exc["protocol"])
    if p is None:
        return False, "unknown protocol"
    if p["Status"].strip() != "Released":
        return False, "protocol %s rev %s is %s" % (exc["protocol"], p["Rev"], p["Status"])
    if exc["req"] not in [x.strip() for x in p["Requirements"].split(";")]:
        return False, "%s does not cover %s" % (exc["protocol"], exc["req"])
    return True, "accepted"


def impact(diff_text, old_files, new_files, srs, junit_text, cov_text, generic_rule=True, exceptions=(),
           protocols=None, stale_reqs=()):
    ch = changed(diff_text, old_files, new_files)
    reqs, untraced = touched(ch, srs)
    tests = tests_in(new_files)
    junit = read_junit(junit_text) if junit_text is not None else {}
    cov = read_cobertura(cov_text) if cov_text is not None else {}
    fcov = coverage_of(ch, cov)
    exc_ok = {}
    for e in exceptions:
        ok, why = judge_exception(e, protocols)
        if ok and e["req"] not in stale_reqs:
            exc_ok[e["req"]] = e
    out = {}
    for rid, info in reqs.items():
        if not info["known"]:
            out[rid] = dict(info, gate="UNKNOWN", tests=[])
            continue
        st, names = req_status(rid, tests, junit, generic_rule)
        st3, _ = req_status(rid, tests, junit, False)
        gate = st
        if rid in exc_ok and st in ("NO TEST", "NOT RUN", "UNVERIFIED"):
            gate = "MANUAL"
        notrun = sorted(f for f in info["functions"] if fcov.get(f, {}).get("status") in ("PARTLY", "NOT EXECUTED"))
        out[rid] = dict(info, status=st, status_s3=st3, gate=gate, tests=names, not_executed_functions=notrun)
    return {"changed": ch, "reqs": out, "untraced": untraced, "coverage": fcov, "moves": test_moves(ch, old_files, new_files)}
