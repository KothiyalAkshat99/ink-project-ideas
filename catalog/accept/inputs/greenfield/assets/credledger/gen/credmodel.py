"""Reference model for credledger (stdlib only). Final semantics of all ten sessions, with switches for the two that
change on purpose: `allow` (s3-s6: a line containing `credl:allow` is not reported; removed in s7) and `org` handling
(s10). Works on credgit.Store objects + refs, i.e. on exactly what `git cat-file --batch` serves."""
import calendar, csv, datetime as dt, hashlib, io, json, re
from zoneinfo import ZoneInfo

import credgit as G

TORONTO = ZoneInfo("America/Toronto")
MAX_BLOB = 2 * 1024 * 1024
MAX_LINE = 10000
MAX_DIRS = 20
RULES = [
    ("pgw-live-key", re.compile(r"\bpgw_live_[0-9A-Za-z]{28}\b"), 0),
    ("pgw-test-key", re.compile(r"\bpgw_test_[0-9A-Za-z]{28}\b"), 0),
    ("hook-signing-secret", re.compile(r"\bqhs_[0-9A-Za-z]{40}\b"), 0),
    ("svc-token", re.compile(r"\bqsvc\.[A-Za-z0-9_-]{16}\.[A-Za-z0-9_-]{32}\b"), 0),
    ("ledgerdb-password", re.compile(r"\bLEDGERDB_PASSWORD[ \t]*[=:][ \t]*\"?([A-Za-z0-9!#%+.,;@^_~-]{12,64})\"?"), 1),
]


def cred_id(secret):
    return hashlib.sha256(secret.encode()).hexdigest()[:16]


def hint(secret):
    return secret[:4] + "..." + secret[-4:]


# ------------------------------------------------------------------ paths
def render(name: bytes) -> str:
    out = []
    i = 0
    while i < len(name):
        b = name[i]
        if 0x20 <= b < 0x7F and b != 0x5C:
            out.append(chr(b)); i += 1; continue
        if b >= 0x80:
            for n in (4, 3, 2):
                try:
                    ch = name[i:i + n].decode("utf-8")
                except UnicodeDecodeError:
                    continue
                if len(ch) == 1 and not (0x80 <= ord(ch) < 0xA0):
                    out.append(ch); i += n; break
            else:
                out.append("\\x%02X" % b); i += 1
            continue
        out.append("\\x%02X" % b); i += 1
    return "".join(out)


def bad_name(name: bytes):
    return name in (b"", b".", b"..") or name.lower() == b".git" or b"\\" in name or b"\0" in name


# ------------------------------------------------------------------ content
def scan_blob(data: bytes, allow=True):
    """-> (findings [(line, rule, secret)], long_line flag)"""
    out, long_line = [], False
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    for no, raw in enumerate(lines, 1):
        if raw.endswith(b"\r"):
            raw = raw[:-1]
        if len(raw) > MAX_LINE:
            long_line = True
            continue
        s = raw.decode("utf-8", "replace")
        if allow and "credl:allow" in s:
            continue
        for rule, rx, grp in RULES:
            for m in rx.finditer(s):
                out.append((no, rule, m.group(grp)))
    return out, long_line


def is_binary(data):
    return b"\0" in data[:8000]


# ------------------------------------------------------------------ repos
class Repo:
    def __init__(self, name, store, refs, head="refs/heads/main", objs=None):
        self.name, self.store, self.refs, self.head = name, store, refs, head
        self.objs = set(store.objs) if objs is None else set(objs)   # what the pack really holds

    def get(self, o):
        if o not in self.objs:
            return None, None
        return self.store.objs[o]

    def commit_info(self, o):
        kind, data = self.get(o)
        hdr, _, msg = data.partition(b"\n\n")
        info = {"parents": []}
        for ln in hdr.split(b"\n"):
            k, v = ln.split(b" ", 1)
            if k == b"tree":
                info["tree"] = v.decode()
            elif k == b"parent":
                info["parents"].append(v.decode())
            elif k in (b"author", b"committer"):
                m = re.match(rb"(.*) <([^>]*)> (\d+) ([+-]\d{4})$", v)
                info[k.decode()] = (m.group(1).decode(), m.group(2).decode(), int(m.group(3)))
        return info

    def peel(self, o):
        while True:
            kind, data = self.get(o)
            if kind != "tag":
                return o, kind
            o = data.split(b"\n", 1)[0].split()[1].decode()

    def walk_tree(self, tree, files, skips, prefix=b"", dirs=0):
        """files: list of (path bytes, oid, size) for scannable regular blobs; skips: [(path str, reason)]."""
        kind, data = self.get(tree)
        for mode, name, o in G.parse_tree(data):
            p = prefix + name
            if bad_name(name):
                skips.append((render(p), "bad_name")); continue
            if mode == b"40000":
                if dirs + 1 > MAX_DIRS:
                    skips.append((render(p), "too_deep")); continue
                if o not in self.objs:
                    skips.append((render(p), "missing")); continue
                self.walk_tree(o, files, skips, p + b"/", dirs + 1)
            elif mode == b"120000":
                skips.append((render(p), "symlink"))
            elif mode == b"160000":
                skips.append((render(p), "submodule"))
            else:
                if o not in self.objs:
                    skips.append((render(p), "missing")); continue
                files.append((p, o))

    def tips(self):
        return sorted(self.refs.items())


def scan_files(repo, files, skips, allow, findings, read=None):
    for p, o in files:
        data = repo.get(o)[1]
        if len(data) > MAX_BLOB:
            skips.append((render(p), "too_large")); continue
        if read is not None:
            read.add(o)
        if is_binary(data):
            skips.append((render(p), "binary")); continue
        fs, long_line = scan_blob(data, allow)
        if long_line:
            skips.append((render(p), "long_line"))
        for line, rule, secret in fs:
            findings.add((repo.name, render(p), line, rule, cred_id(secret)))


def head_scan(repo, allow=True):
    """s3: the tree of HEAD. -> findings set, skips list [(repo, path, reason)], secrets {cred: secret}"""
    findings, skips = set(), []
    tip = repo.refs.get(repo.head)
    if tip is None:
        return findings, []
    if tip not in repo.objs:
        return findings, [(repo.name, repo.head, "missing")]
    c, _ = repo.peel(tip)
    info = repo.commit_info(c)
    files, sk = [], []
    if info["tree"] not in repo.objs:
        return findings, [(repo.name, repo.head, "missing")]
    repo.walk_tree(info["tree"], files, sk)
    scan_files(repo, files, sk, allow, findings)
    return findings, [(repo.name, p, r) for p, r in sk]


def secrets_in(repo, files, allow):
    out = {}
    for p, o in files:
        data = repo.get(o)[1]
        if len(data) > MAX_BLOB or is_binary(data):
            continue
        for line, rule, secret in scan_blob(data, allow)[0]:
            out[cred_id(secret)] = secret
    return out


def commits_of(repo):
    """every commit reachable from any ref (tags peeled); deterministic order (sorted oid)."""
    seen, stack = set(), []
    for _ref, o in repo.tips():
        if o in repo.objs:
            c, kind = repo.peel(o)
            if kind == "commit":
                stack.append(c)
    while stack:
        c = stack.pop()
        if c in seen or c not in repo.objs:
            continue
        seen.add(c)
        stack.extend(repo.commit_info(c)["parents"])
    return sorted(seen)


class History:
    """s4/s6 over a set of repos: findings, per-cred first seen, unique blobs read, trace events."""

    def __init__(self, repos, allow=True):
        self.findings = set()
        self.first = {}          # cred -> min committer time
        self.read = set()        # unique blob oids a once-reader reads (across repos)
        self.trees = set()
        self.events = []         # (repo, commit, ctime, author email, path, line, event, cred)
        self.secrets = {}
        self.commit_count = 0
        blob_cache = {}
        for repo in repos:
            per_commit = {}
            for c in commits_of(repo):
                self.commit_count += 1
                info = repo.commit_info(c)
                files, sk = [], []
                if info["tree"] in repo.objs:
                    repo.walk_tree(info["tree"], files, sk)
                self._trees(repo, info["tree"])
                occ = {}         # (path, cred) -> first line
                for p, o in files:
                    data = repo.get(o)[1]
                    if len(data) > MAX_BLOB:
                        continue
                    self.read.add(o)
                    if is_binary(data):
                        continue
                    if o not in blob_cache:
                        blob_cache[o] = scan_blob(data, allow)[0]
                    for line, rule, secret in blob_cache[o]:
                        cid = cred_id(secret)
                        self.secrets[cid] = secret
                        self.findings.add((repo.name, render(p), line, rule, cid))
                        key = (render(p), cid)
                        if key not in occ or line < occ[key]:
                            occ[key] = line
                        t = info["committer"][2]
                        if cid not in self.first or t < self.first[cid]:
                            self.first[cid] = t
                per_commit[c] = (info, occ)
            for c, (info, occ) in per_commit.items():
                pars = [per_commit[p][1] for p in info["parents"] if p in per_commit]
                for key, line in occ.items():
                    if all(key not in po for po in pars):
                        self.events.append((repo.name, c, info["committer"][2], info["author"][1], key[0], line,
                                            "added", key[1]))
                gone = {}
                for po in pars:
                    for key, line in po.items():
                        if key not in occ and key not in gone:
                            gone[key] = line
                for key, line in gone.items():
                    self.events.append((repo.name, c, info["committer"][2], info["author"][1], key[0], line,
                                        "removed", key[1]))

    def _trees(self, repo, t):
        if t in self.trees or t not in repo.objs:
            return
        self.trees.add(t)
        for mode, name, o in G.parse_tree(repo.get(t)[1]):
            if mode == b"40000" and not bad_name(name):
                self._trees(repo, o)

    def trace(self, cid):
        rows = [e for e in self.events if e[7] == cid]
        rows.sort(key=lambda e: (e[0], e[2], e[1], e[4], e[6]))
        return rows


def toronto_iso(t):
    d = dt.datetime.fromtimestamp(t, TORONTO)
    return d.isoformat()


def toronto_date(t):
    return dt.datetime.fromtimestamp(t, TORONTO).date().isoformat()


def parse_rfc3339(s):
    s = s.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    d = dt.datetime.fromisoformat(s)
    assert d.tzinfo is not None, s
    return int(d.timestamp())


# ------------------------------------------------------------------ CODEOWNERS
GH_OWNER = re.compile(r"^@[A-Za-z0-9][A-Za-z0-9-]*(/[A-Za-z0-9][A-Za-z0-9_.-]*)?$")
GL_OWNER = re.compile(r"^@[A-Za-z0-9][A-Za-z0-9_.-]*(/[A-Za-z0-9][A-Za-z0-9_.-]*)*$")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
GH_FILES = [".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"]
GL_FILES = ["CODEOWNERS", "docs/CODEOWNERS", ".gitlab/CODEOWNERS"]


def _seg_rx(seg):
    out = []
    for ch in seg:
        out.append("[^/]*" if ch == "*" else "[^/]" if ch == "?" else re.escape(ch))
    return "".join(out)


class Pattern:
    def __init__(self, pat):
        self.dir_only = pat.endswith("/") and len(pat) > 1
        p = pat[:-1] if self.dir_only else pat
        anchored = p.startswith("/") or "/" in p
        p = p.lstrip("/")
        if not anchored:
            p = "**/" + p
        segs = p.split("/")
        rx = ""
        for i, s in enumerate(segs):
            last = i == len(segs) - 1
            if s == "**":
                rx += ".*" if last else "(?:[^/]+/)*"
            else:
                rx += _seg_rx(s) + ("" if last else "/")
        self.rx = re.compile("^" + rx + "$")
        ls = segs[-1]
        self.last_wild = ls != "**" and ("*" in ls or "?" in ls)

    def matches(self, path):
        parts = path.split("/")
        anc = ["/".join(parts[:k]) for k in range(1, len(parts))]
        if self.dir_only:
            cands = anc
        elif self.last_wild:
            cands = [path]
        else:
            cands = [path] + anc
        return any(self.rx.match(c) for c in cands)


def _tokens(line):
    toks = line.split()
    out = []
    for t in toks:
        if t.startswith("#") and out:
            break
        out.append(t)
    return out


def _valid_owner(t, gitlab):
    return bool((GL_OWNER if gitlab else GH_OWNER).match(t) or EMAIL.match(t))


def _pattern_ok(p):
    return not p.startswith("!") and "[" not in p and "]" not in p


class CodeOwners:
    def __init__(self, text, gitlab=False):
        self.gitlab = gitlab
        self.sections = {}       # key -> list of (Pattern, owners or None)
        self.order = []
        sec, defaults = "", []
        self._sec(sec)
        sec_defaults = {"": []}
        for raw in text.replace("\r\n", "\n").split("\n"):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if gitlab:
                m = re.match(r"^\^?\[([^\]]+)\](?:\[\d+\])?(.*)$", line)
                if m:
                    sec = m.group(1).strip().lower()
                    self._sec(sec)
                    toks = _tokens(m.group(2))
                    if all(_valid_owner(t, True) for t in toks):
                        if toks:
                            sec_defaults[sec] = toks
                        else:
                            sec_defaults.setdefault(sec, [])
                    continue
            toks = _tokens(line)
            pat = toks[0]
            if pat.startswith("\\#"):
                pat = pat[1:]
            owners = toks[1:]
            if not _pattern_ok(pat) or not all(_valid_owner(t, gitlab) for t in owners):
                continue
            if gitlab and not owners:
                owners = None    # section default
            self.sections[sec].append((Pattern(pat), owners))
        self.defaults = sec_defaults

    def _sec(self, s):
        if s not in self.sections:
            self.sections[s] = []
            self.order.append(s)

    def owners(self, path):
        got = set()
        for s in self.order:
            hit = None
            for pat, owners in self.sections[s]:
                if pat.matches(path):
                    hit = owners if owners is not None else self.defaults.get(s, [])
            if hit:
                got.update(hit)
        return sorted(got)


def codeowners_of(repo, gitlab=False):
    tip = repo.refs.get(repo.head)
    if tip is None or tip not in repo.objs:
        return CodeOwners("", gitlab)
    c, _ = repo.peel(tip)
    tree = repo.commit_info(c)["tree"]
    for f in (GL_FILES if gitlab else GH_FILES):
        o = lookup(repo, tree, f)
        if o:
            return CodeOwners(repo.get(o)[1].decode("utf-8", "replace"), gitlab)
    return CodeOwners("", gitlab)


def lookup(repo, tree, path):
    parts = path.split("/")
    t = tree
    for i, seg in enumerate(parts):
        if t not in repo.objs:
            return None
        nxt = None
        for mode, name, o in G.parse_tree(repo.get(t)[1]):
            if name == seg.encode():
                nxt = (mode, o)
        if not nxt:
            return None
        if i == len(parts) - 1:
            return nxt[1] if nxt[0] != b"40000" else None
        t = nxt[1]
    return None


def owner_str(lst):
    return ";".join(lst) if lst else "UNOWNED"


# ------------------------------------------------------------------ reports
class Refused(Exception):
    pass


def parse_report(text, fmt_hint=None):
    """gitleaks JSON (array) or gitleaks SARIF 2.1.0 (s9). -> list of dicts rule,file,line,commit,secret,time,email"""
    if text.startswith("﻿"):
        text = text[1:]
    try:
        doc = json.loads(text)
    except Exception:
        raise Refused("not JSON")
    out = []
    if isinstance(doc, list):
        for k, f in enumerate(doc, 1):
            if not isinstance(f, dict):
                raise Refused(f"finding {k} is not an object")
            sec = f.get("Secret")
            if not isinstance(sec, str) or not sec.strip():
                raise Refused(f"finding {k} has no Secret")
            if not isinstance(f.get("RuleID"), str) or not f["RuleID"]:
                raise Refused(f"finding {k} has no RuleID")
            if not isinstance(f.get("File"), str) or not f["File"]:
                raise Refused(f"finding {k} has no File")
            ln = f.get("StartLine")
            if not isinstance(ln, int) or isinstance(ln, bool) or ln < 1:
                raise Refused(f"finding {k} has no StartLine")
            try:
                t = parse_rfc3339(f.get("Date", ""))
            except Exception:
                raise Refused(f"finding {k} has no Date")
            out.append(dict(rule=f["RuleID"], file=f["File"], line=ln, commit=f.get("Commit", "") or "",
                            secret=sec, time=t, email=f.get("Email", "")))
        return out
    if isinstance(doc, dict) and isinstance(doc.get("runs"), list):
        k = 0
        for run in doc["runs"]:
            for r in run.get("results", []):
                k += 1
                try:
                    loc = r["locations"][0]["physicalLocation"]
                    file = loc["artifactLocation"]["uri"]
                    ln = loc["region"]["startLine"]
                    sec = loc["region"]["snippet"]["text"]
                    pf = r.get("partialFingerprints", {})
                    t = parse_rfc3339(pf["date"])
                    rule = r["ruleId"]
                except Exception:
                    raise Refused(f"result {k} is incomplete")
                if not isinstance(sec, str) or not sec.strip():
                    raise Refused(f"result {k} has no secret")
                out.append(dict(rule=rule, file=file, line=ln, commit=pf.get("commitSha", ""), secret=sec, time=t,
                                email=pf.get("email", "")))
        return out
    raise Refused("not a gitleaks report")


def clean(f):
    """s9: Windows agents: backslash paths, trailing CR/space on the secret."""
    f = dict(f)
    f["file"] = f["file"].replace("\\", "/")
    f["secret"] = f["secret"].rstrip(" \t\r\n")
    return f


# ------------------------------------------------------------------ inventory
def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    m += 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


class Inventory:
    def __init__(self, allow=True):
        self.allow = allow
        self.creds = {}          # cid -> dict(rules set, secret, first time)
        self.places = {}         # cid -> set((repo, path))
        self.owners = {}         # cid -> set(owner)
        self.keys = set()        # gitleaks finding keys
        self.findings = set()    # (repo, path, line, rule, cid)
        self.consumers = []      # (cred, service, tier)
        self.order = []          # (first, then)
        self.rotated = {}        # cid -> date
        self.breaches = []       # dicts
        self.org_of = {}         # repo -> org

    def _cred(self, cid, rule, secret, t):
        c = self.creds.setdefault(cid, dict(rules=set(), secret=secret, first=t))
        c["rules"].add(rule)
        if t < c["first"]:
            c["first"] = t
        return c

    def _place(self, cid, repo_name, path, co):
        self.places.setdefault(cid, set()).add((repo_name, path))
        self.owners.setdefault(cid, set()).update(co.owners(path))

    def ingest(self, repo, text, org="tor", s9=True):
        try:
            fs = parse_report(text)
        except Refused as e:
            return f"refused: {e}", 2
        co = codeowners_of(repo, gitlab=(org == "mtl"))
        new, dup = 0, 0
        for f in fs:
            if s9:
                f = clean(f)
            cid = cred_id(f["secret"])
            key = (repo.name, f["commit"], f["file"], f["line"], f["rule"], cid)
            if key in self.keys:
                dup += 1
                continue
            self.keys.add(key)
            if cid not in self.creds:
                new += 1
            self._cred(cid, f["rule"], f["secret"], f["time"])
            self._place(cid, repo.name, f["file"], co)
            self.findings.add((repo.name, f["file"], f["line"], f["rule"], cid))
        return f"ingested {len(fs)} findings ({dup} duplicate), {new} new credentials", 0

    def add_scan(self, repo, findings, secrets, times, org="tor"):
        co = codeowners_of(repo, gitlab=(org == "mtl"))
        for (rn, path, line, rule, cid) in findings:
            if rn != repo.name:
                continue
            self._cred(cid, rule, secrets[cid], times[cid])
            self._place(cid, repo.name, path, co)
            self.findings.add((rn, path, line, rule, cid))

    def list_csv(self):
        rows = []
        for cid, c in self.creds.items():
            places = self.places.get(cid, set())
            rows.append((toronto_date(c["first"]), cid, ";".join(sorted(c["rules"])), hint(c["secret"]),
                         ";".join(sorted({r for r, _ in places})), len(places), owner_str(sorted(self.owners.get(cid, ())))))
        rows.sort(key=lambda r: (r[0], r[1]))
        return csv_text(["cred", "rule", "hint", "repos", "places", "owners", "first_seen"],
                        [[r[1], r[2], r[3], r[4], r[5], r[6], r[0]] for r in rows])

    def findings_csv(self):
        rows = sorted(self.findings, key=lambda f: (f[0], f[1], f[2], f[3], f[4]))
        return csv_text(["repo", "path", "line", "rule", "cred"], [list(r) for r in rows])

    def set_consumers(self, rows):
        self.consumers = rows
        known = {c for c, _s, _t in rows if c in self.creds}
        unknown = {c for c, _s, _t in rows if c not in self.creds}
        return f"consumers: {len({s for _c, s, _t in rows})} services, {len(known)} credentials, {len(unknown)} unknown"

    def set_order(self, rows):
        self.order = rows
        return f"order: {len(rows)} constraints"

    def plan(self):
        open_ = [c for c in self.creds if c not in self.rotated]
        svc = {}
        for c, s, t in self.consumers:
            if c in self.creds:
                d = svc.setdefault(c, {})
                d[s] = min(d.get(s, 9), t)
        blast = {c: sum({1: 3, 2: 2, 3: 1}[t] for t in svc.get(c, {}).values()) for c in open_}
        preds = {c: set() for c in open_}
        for a, b in self.order:
            if a in preds and b in preds and a != b:
                preds[b].add(a)
        done, wave, rows = set(), {}, []
        left = set(open_)
        while left:
            ready = [c for c in left if preds[c] <= done]
            if not ready:
                return None, f"refused: cannot order {len(left)} credentials: " + " ".join(sorted(left))
            ready.sort(key=lambda c: (-blast[c], self.creds[c]["first"], c))
            c = ready[0]
            wave[c] = 1 + max((wave[p] for p in preds[c]), default=0)
            done.add(c); left.remove(c)
            rows.append([len(rows) + 1, wave[c], c, ";".join(sorted(self.creds[c]["rules"])),
                         owner_str(sorted(self.owners.get(c, ()))), ";".join(sorted(svc.get(c, {}))), blast[c]])
        return csv_text(["step", "wave", "cred", "rule", "owners", "services", "blast"], rows), None

    def status_csv(self):
        rows = []
        for cid, c in sorted(self.creds.items()):
            if cid in self.rotated:
                rows.append([cid, "rotated", self.rotated[cid]])
            else:
                rows.append([cid, "open", toronto_date(c["first"])])
        return csv_text(["cred", "state", "since"], rows)

    def keep_months(self, cid):
        orgs = {self.org_of.get(r, "tor") for r, _p in self.places.get(cid, set())} or {"tor"}
        return max(60 if o == "mtl" else 24 for o in orgs)

    def breach(self, cid, determined, rrosh):
        if cid not in self.creds:
            return f"refused: unknown credential {cid}", 2
        d = dt.date.fromisoformat(determined)
        n = 1 + sum(1 for b in self.breaches if b["id"].startswith(f"B-{d.year}-"))
        bid = f"B-{d.year}-{n:04d}"
        keep = add_months(d, self.keep_months(cid))
        self.breaches.append(dict(id=bid, cred=cid, determined=d, rrosh=rrosh, reported=None, keep=keep))
        return f"recorded {bid} keep until {keep.isoformat()}", 0

    def report(self, bid, date):
        for b in self.breaches:
            if b["id"] == bid:
                d = dt.date.fromisoformat(date)
                if d < b["determined"]:
                    return f"refused: {bid} was determined on {b['determined'].isoformat()}", 2
                b["reported"] = d
                return f"reported {bid} to the OPC on {date}", 0
        return f"refused: unknown breach record {bid}", 2

    def breach_csv(self, asof):
        a = dt.date.fromisoformat(asof)
        rows = []
        for b in sorted(self.breaches, key=lambda b: (int(b["id"][2:6]), int(b["id"][7:]))):
            st = "expired" if a > b["keep"] else "report_due" if b["rrosh"] == "yes" and not b["reported"] else "kept"
            rows.append([b["id"], b["cred"], b["determined"].isoformat(), b["rrosh"],
                         b["reported"].isoformat() if b["reported"] else "", b["keep"].isoformat(), st])
        return csv_text(["id", "cred", "determined", "rrosh", "reported", "keep_until", "status"], rows)

    def purge(self, asof):
        a = dt.date.fromisoformat(asof)
        keep = [b for b in self.breaches if not a > b["keep"]]
        n = len(self.breaches) - len(keep)
        self.breaches = keep
        return f"purged {n}, kept {len(keep)}"


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def trace_csv(rows):
    return csv_text(["repo", "commit", "date", "author", "path", "line", "event"],
                    [[e[0], e[1], toronto_iso(e[2]), e[3], e[4], e[5], e[6]] for e in rows])
