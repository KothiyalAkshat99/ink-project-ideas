"""Plays schools, sticks and boats: isles.py GITCOURIER WORKFOLDER SCRIPT [FOLDER WITH STICKS]
Real repositories and real git; the program is called as the person calls it. Commits have names here, `<bats>` for the one with the
message `bats`; a commit made by joining is `<join N>`, N the commits in it. One command per line; what they print is at each function."""
import hashlib
import os
import random
import re
import shlex
import shutil
import subprocess
import sys

BIN, W, SCRIPT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
GIVEN = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else ""
sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace", line_buffering=True)
os.makedirs(W + "/s", exist_ok=True)
open(W + "/gitconfig", "w").write("[init]\n\tdefaultBranch = main\n[advice]\n\tdetachedHead = false\n[gc]\n\tauto = 0\n[core]\n\tquotepath = false\n[pack]\n\tthreads = 1\n")
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "COURIER_"))}
ENV.update(HOME=W, GIT_CONFIG_GLOBAL=W + "/gitconfig", GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=os.path.dirname(os.path.realpath(W)), LC_ALL="C.UTF-8", TZ="UTC", PATH=os.path.dirname(BIN) + os.pathsep + os.environ["PATH"], GIT_TERMINAL_PROMPT="0")
NOW, TICK, EXTRA = ["2026-03-02 08:00"], [1772438400], {}
NAMES, MADE, LINES, MARKS = {}, [], [], {}
SCHOOLS = []


def run(cmd, cwd, env=None, data=None):
    r = subprocess.run(cmd, cwd=cwd, env={**ENV, "COURIER_NOW": NOW[0], **EXTRA, **(env or {})}, input=data, capture_output=True, timeout=200)
    return r.returncode, r.stdout, r.stderr


def g(s, *a, data=None, env=None):
    c, o, e = run(["git", *a], W + "/" + s, env, data)
    if c:
        raise SystemExit(f"git {a} in {s}: {e.decode()[-300:]}")
    return o.decode("utf-8", "surrogateescape")


def name(h, s):
    if h in NAMES:
        return f"<{NAMES[h]}>"
    c, o, _ = run(["git", "cat-file", "-t", h], W + "/" + s)
    t = o.decode().strip()
    if t == "commit" and len(g(s, "show", "-s", "--format=%P", h).split()) > 1:
        return f"<join {len(g(s, 'rev-list', h).split())}>"
    return f"<{t or 'not there'}>"


def tidy(t, s):
    t = t.decode("utf-8", "replace").replace(W + "/s/", "").replace(W + "/", "")
    return re.sub(r"\b[0-9a-f]{40}\b", lambda m: name(m[0], s), t)


def stick(n):
    return W + "/s/" + n


def args(s, rest):
    """sticks by their names"""
    return [stick(x) if os.path.isdir(stick(x)) else GIVEN + x[1:] if x.startswith("%/") else x for x in shlex.split(rest)]


def do(s, rest, show=True, env=None):
    cwd = W if s == "." else W + "/" + s
    a = args(s, rest)
    if show:
        print(f"{s}> {rest}")
    c, o, e = run([BIN, *a], cwd, env)
    if show:
        sys.stdout.write(tidy(o, s if s != "." else SCHOOLS[0] if SCHOOLS else "."))
    if c and (show or c not in (0,)):
        sys.stdout.write((tidy(e, s if s != "." else SCHOOLS[0] if SCHOOLS else ".").strip().split("\n")[-1] + f"\nexit {c}\n").lstrip("\n"))
    return c


# ---- letters, read by somebody who only knows the documents ----
def letter(p):
    raw = open(p, "rb").read()
    L = dict(kind=0, refs={}, news={}, bad=[], words=set(), needs=[], speaks={}, has={}, by=0, whole=False, numbers={})
    m = re.match(rb"courier letter (\d+)\n", raw)
    at = raw.find(b"\nend\n")
    if not m or at < 0:
        L["bad"].append("no letter")
        return L
    L["kind"] = int(m[1])
    L["pack"] = pack = raw[at + 5:]
    if len(pack) < 32 or pack[:4] != b"PACK" or hashlib.sha1(pack[:-20]).digest() != pack[-20:]:
        L["bad"].append("the pack is not whole")
    rows = raw[:at].decode("utf-8", "replace").split("\n")[1:]
    s = re.match(rb"courier letter \d+\nsum ([0-9a-f]+)\n", raw)
    if s and hashlib.sha256(raw[s.end():]).hexdigest().encode() != s[1]:
        L["bad"].append("sum")
    L["sum"] = bool(s)
    who, order = None, []
    for x in rows:
        w, _, v = x.partition(" ")
        L["words"].add(w)
        if w == "from":
            L["from"] = who = v
        elif w == "number":
            L["number"] = L["numbers"][who] = int(v)
        elif w == "repository":
            L["repository"] = v
        elif w == "written":
            L["written"] = v
        elif w == "by":
            L["by"] += 1
        elif w == "needs":
            L["needs"].append(v)
        elif w == "speaks":
            L["speaks"][who] = v
        elif w == "has":
            L["has"].setdefault(who, []).append(v)
        elif w == "ref":
            h, _, n = v.partition(" ")
            (L["refs"] if who == L.get("from") else L["news"][who])[n] = h
            order.append((who, n))
        elif w == "news":
            who, k, _ = v.split(" ", 2)
            L["news"][who] = {}
            L["numbers"][who] = int(k)
        if not re.fullmatch(r"[a-z]+", w):
            L["bad"].append(f"a line {x[:30]!r}")
    for k in {o[0] for o in order}:
        if [o[1] for o in order if o[0] == k] != sorted(o[1] for o in order if o[0] == k):
            L["bad"].append(f"refs of {k} are not in order")
    if list(L["news"]) != sorted(L["news"]):
        L["bad"].append("news are not in order")
    if not re.fullmatch(r".*/" + re.escape(f"{L.get('from')}.{L.get('number')}.letter"), p):
        L["bad"].append("the name of the file")
    return L


def found(st):
    out = []
    for d, _, fs in os.walk(stick(st) + "/courier"):
        out += [os.path.join(d, f) for f in fs if f.endswith(".letter")]
    return sorted(out)


def c_letters(st, in_=None):
    """letters STICK [SCHOOL]: every letter: its place, kind, refs by name (with the repository of SCHOOL), news, what is wrong"""
    for p in found(st):
        L = letter(p)
        s = in_ or L.get("from") if os.path.isdir(W + "/" + (in_ or L.get("from", "-"))) else SCHOOLS[0]
        R = lambda d: ", ".join(f"{n[5:]} {name(h, s)}" for n, h in sorted(d.items()))
        print(os.path.relpath(p, stick(st)), f"kind {L['kind']}", "refs " + R(L["refs"]), *[f"news {k} {L['numbers'][k]} {R(v)}" for k, v in L["news"].items()], "; ".join(L["bad"]) or "good", sep=" | ")
    if not found(st):
        print("no letters there")


def c_words(st, *words):
    """words STICK WORD...: for each letter which of these words begin a line in it"""
    for p in found(st):
        L = letter(p)
        print(os.path.relpath(p, stick(st)) + ":", " ".join(w for w in words if w in L["words"]) or "none of them")


# ---- people at work ----
def c_now(*a):
    NOW[0] = " ".join(a)


def c_set(x):
    """set NAME=VALUE for the programs from here on; without a value: away again"""
    k, _, v = x.partition("=")
    EXTRA.pop(k, None)
    if v:
        EXTRA[k] = v


def c_school(s, *who):
    os.mkdir(f"{W}/{s}")
    g(s, "init", "-q", "-b", "main")
    g(s, "config", "courier.school", s)
    c_teacher(s, *who)
    SCHOOLS.append(s)


def c_teacher(s, *who):
    g(s, "config", "user.name", " ".join(who) or s)
    g(s, "config", "user.email", f"{s}@schools.example")
    if s not in SCHOOLS:
        SCHOOLS.append(s)


def c_stick(n, given=""):
    """an empty stick, or a copy of a given one"""
    if given:
        shutil.copytree(os.path.join(GIVEN, given), stick(n))
    else:
        os.mkdir(stick(n))
        open(stick(n) + "/song.mp3", "wb").write(b"not ours")


def c_lessons(s):
    """the repository of Apia as Pita has it"""
    g(s, "fetch", "-q", GIVEN + "/lessons.bundle", "+refs/heads/*:refs/heads/*", "+refs/tags/*:refs/tags/*", "--update-head-ok")
    g(s, "reset", "-q", "--hard", "main")
    for x in g(s, "log", "--all", "--format=%H %s").splitlines():
        NAMES[x[:40]] = x[41:]
        MADE.append((x[:40], "main")) if subprocess.run(["git", "merge-base", "--is-ancestor", x[:40], "main"], cwd=W + "/" + s, env=ENV).returncode == 0 and x[:40] not in dict(MADE) else None


def c_write(s, p, *t):
    p = f"{W}/{s}/{p}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(" ".join(t).replace("\\n", "\n"))


def c_line(s, p, n, *t):
    """line SCHOOL FILE N TEXT: the Nth line is TEXT from now on; `all` looks for it in the end"""
    f = f"{W}/{s}/{p}"
    L = open(f, encoding="utf-8").read().split("\n")
    L[int(n) - 1] = " ".join(t)
    open(f, "w", encoding="utf-8").write("\n".join(L))


def c_remember(*t):
    LINES.append(" ".join(t))


def c_bulk(s, p, n):
    f = f"{W}/{s}/{p}"
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "wb").write(random.Random(p + n).randbytes(int(n)))


def c_rm(s, p):
    os.remove(f"{W}/{s}/{p}")


def c_commit(s, *m):
    TICK[0] += 600
    m = " ".join(m)
    g(s, "add", "-A")
    g(s, "commit", "-q", "--allow-empty", "-m", m, env={"GIT_AUTHOR_DATE": f"{TICK[0]} +0000", "GIT_COMMITTER_DATE": f"{TICK[0]} +0000"})
    h = g(s, "rev-parse", "HEAD").strip()
    NAMES[h] = m
    MADE.append((h, g(s, "symbolic-ref", "--short", "HEAD").strip()))


def c_git(s, *a, show=True):
    if a[0] == "commit" or (a[0] == "tag" and "-a" in a):
        EXTRA.update(GIT_COMMITTER_DATE=f"{TICK[0]} +0000", GIT_AUTHOR_DATE=f"{TICK[0]} +0000")
    c, o, e = run(["git", *[x.replace("@", W + "/s/") if x.startswith(("@", "courier::@")) else x for x in a]], W if s == "." else W + "/" + s)
    EXTRA.pop("GIT_COMMITTER_DATE", None)
    EXTRA.pop("GIT_AUTHOR_DATE", None)
    if show:
        print(f"{s}$ git {' '.join(a)}")
        sys.stdout.write(tidy(o, s if s != "." else SCHOOLS[0]))
        if c:
            print(f"git said no, {c if c in (0, 1) else 'badly'}")
        for x in tidy(e, s if s != "." else SCHOOLS[0]).split("\n"):
            if "[rejected]" in x or "[remote rejected]" in x or "belongs to" in x or "deleted" in x:
                print(re.sub(r"\s+", " ", x.strip()))


def c_quietly(*a):
    """quietly do ... / quietly git ...: nothing is printed but a failure"""
    if a[0] == "git":
        c_git(*a[1:], show=False)
    else:
        do(a[1], " ".join(shlex.quote(x) for x in a[2:]), show=False)


# ---- what has become of it ----
def c_refs(s, *pat):
    print(f"{s} has")
    for x in g(s, "for-each-ref", "--format=%(objectname) %(refname)", *(pat or ("refs/heads", "refs/remotes", "refs/tags"))).splitlines():
        h, n = x.split(" ", 1)
        if not n.endswith("/HEAD"):
            print("  ", n[5:], name(h, s))


def c_files(s, rev="main"):
    print(f"files of {s} {rev}")
    for x in g(s, "ls-tree", "-r", "-z", rev).split("\0"):
        if x:
            m, p = x.split("\t", 1)
            b = subprocess.run(["git", "cat-file", "blob", m.split()[2]], cwd=W + "/" + s, env=ENV, capture_output=True).stdout
            print("  ", p, hashlib.sha256(b).hexdigest()[:10])


def c_cat(s, p, rev="main"):
    print(f"{p} in {s}:")
    sys.stdout.write(g(s, "show", f"{rev}:{p}").rstrip("\n") + "\n")


def c_disk(s):
    """files on the disk as in the checked out branch?"""
    x = g(s, "status", "--porcelain")
    print(f"disk of {s}:", "clean" if not x else x.replace("\n", " "))


def c_same(b="main"):
    h = {run(["git", "rev-parse", "--verify", "-q", b], W + "/" + s)[1] or b"none" for s in SCHOOLS}
    print(f"{b}:", "the same everywhere" if len(h) == 1 else f"{len(h)} different ones")


def c_all(b="main"):
    """every commit that somebody made on this branch, and every line that was to be remembered, is at every school; no marks of git; joins within bounds"""
    bad = []
    made = {h for h, x in MADE if x == b}
    for s in SCHOOLS:
        have = set(g(s, "rev-list", b).split())
        if made - have:
            bad.append(f"{s} has not {', '.join(sorted(name(h, s) for h in made - have)[:3])}")
        blobs = "\n".join(subprocess.run(["git", "cat-file", "blob", x.split()[2]], cwd=W + "/" + s, env=ENV, capture_output=True).stdout.decode("utf-8", "replace") for x in g(s, "ls-tree", "-r", b).splitlines())
        if "<<<<<<<" in blobs or ">>>>>>>" in blobs:
            bad.append(f"marks of git at {s}")
        words = set(blobs.split("\n"))
        lost = [x for x in LINES if x not in words]
        if lost:
            bad.append(f"{s} has not the line {lost[0]!r}")
        j = len(have - {h for h, _ in MADE})
        if j > 4 * len(made) + 10:
            bad.append(f"{j} joins for {len(made)} commits at {s}")
    print(f"{b}: {len(made)} commits, {len(LINES)} lines,", "all there" if not bad else "; ".join(bad[:3]))


def c_healthy(s):
    c, o, e = run(["git", "fsck", "--connectivity-only", "--no-dangling"], W + "/" + s)
    print(f"{s} is", "healthy" if c == 0 else "not healthy: " + (o + e).decode()[:200])


# ---- things that happen to sticks ----
def c_copy(a, b):
    shutil.rmtree(stick(b), ignore_errors=True)
    shutil.copytree(stick(a), stick(b))


def c_empty(st):
    shutil.rmtree(stick(st) + "/courier", ignore_errors=True)


def c_die(s):
    """the computer of a school is gone, with everything on it"""
    shutil.rmtree(W + "/" + s)
    SCHOOLS.remove(s)


def place(st, p):
    """a letter of the kind that lies in courier/lessons/ is found under its old place too"""
    f = f"{stick(st)}/{p}"
    return f if os.path.exists(f) else f.replace("/courier/", "/courier/lessons/")


def c_cut(st, p, n):
    f = place(st, p)
    b = open(f, "rb").read()
    open(f, "wb").write(b[:int(n)] if int(n) >= 0 else b[:len(b) // 2])


def c_flip(st, p, word):
    """one byte behind the first WORD of this file is another one"""
    f = place(st, p)
    b = bytearray(open(f, "rb").read())
    i = b.index(word.encode()) + len(word)
    b[i] ^= 1
    open(f, "wb").write(b)


def c_list(st):
    print(f"on {st}:", " ".join(sorted(os.path.relpath(os.path.join(d, f), stick(st)) for d, _, fs in os.walk(stick(st)) for f in fs)))


def c_text(st, p):
    f = f"{stick(st)}/{p}"
    print(open(f, encoding="utf-8").read().rstrip("\n") if os.path.exists(f) else f"no {p}")


def c_tight(s, st, free, *cmd):
    """tight SCHOOL STICK BYTES COMMAND...: with so few bytes free"""
    was = {os.path.join(d, f): open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(stick(st)) for f in fs}
    c, o, e = run([BIN, *args(s, " ".join(cmd))], W + "/" + s, {"COURIER_ROOM": free})
    said = re.fullmatch(r"no room on the stick: [1-9]\d* bytes too many", e.decode().strip())
    same = was == {os.path.join(d, f): open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(stick(st)) for f in fs}
    print(f"{free} bytes free: exit {c},", "it says so," if said else "it says something else," if e else "nothing said,", "the stick is as it was" if same else "the stick has changed")


# ---- bytes ----
def c_mark(m, s):
    """what the school has at this moment, for `size`"""
    MARKS[m] = [x for x in g(s, "for-each-ref", "--format=%(objectname)", "refs/heads", "refs/remotes", "refs/tags").split()]


def c_size(st, s, *marks):
    """size STICK SCHOOL MARK...: the letter of SCHOOL against what is missing at all of these marks"""
    p = [x for x in found(st) if os.path.basename(x).startswith(s + ".")][-1]
    L = letter(p)
    want = {h for d in [L["refs"], *L["news"].values()] for h in d.values()}
    sets = [set(g(s, "rev-list", "--stdin", data="".join(h + "\n" for h in MARKS[m]).encode()).split()) for m in marks]
    both = set.intersection(*sets) if sets else set()
    c, o, e = run(["git", "pack-objects", "--revs", "--stdout", "--thin", "--delta-base-offset", "-q"], W + "/" + s, data="".join(h + "\n" for h in want).encode() + "".join(f"^{h}\n" for h in both).encode())
    most, n = 3 * len(o) + 2000, os.path.getsize(p)
    print("size:", "within" if n <= most else f"{n} bytes, at most {most}")


def c_secret(st, *t):
    """secret STICK TEXT: is TEXT anywhere in what the letters carry: in their bytes, or in an object of their packs"""
    t = " ".join(t).encode()
    hit = []
    for p in found(st):
        L = letter(p)
        if t in open(p, "rb").read():
            hit.append("in the open")
        d = W + "/look.git"
        shutil.rmtree(d, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "--bare", d], env=ENV, check=True)
        n = int.from_bytes(L.get("pack", b"")[8:12], "big")
        if not n:
            continue
        rest = {"GIT_ALTERNATE_OBJECT_DIRECTORIES": os.pathsep.join(f"{W}/{s}/.git/objects" for s in SCHOOLS)}      # for packs that build on something
        c, o, e = run(["git", "index-pack", "--stdin", "--fix-thin"], d, rest, L["pack"])
        ids = []
        for f in os.listdir(d + "/objects/pack"):
            if f.endswith(".idx"):
                rows = sorted((int(x.split()[0]), x.split()[1]) for x in run(["git", "show-index"], d, data=open(f"{d}/objects/pack/{f}", "rb").read())[1].decode().splitlines())
                ids += [f"{h} {run(['git', 'cat-file', '-t', h], d, rest)[1].decode().strip()}" for _, h in rows[:n]]
        if not ids:
            hit.append("the pack can not be read")
        for x in ids:
            h, k = x.split()
            if t in run(["git", "cat-file", k, h], d, rest)[1]:
                hit.append(f"in a {k}")
    print(f"secret on {st}:", ", ".join(sorted(set(hit))) or "not to be seen")


def c_differ(a, b, n):
    """is the sealed NAME on two sticks another text of bytes"""
    x = [{h for p in found(q) for d in [letter(p)["refs"], *letter(p)["news"].values()] for r, h in d.items() if r == "refs/sealed/" + n} for q in (a, b)]
    print("sealed twice:", "other bytes" if x[0] and x[1] and not x[0] & x[1] else "the same bytes")


def c_oldread(s, st):
    """the program of last year: only courier/SCHOOL.N.letter with `courier letter 1`, words it does not know are skipped"""
    for p in sorted(x for x in found(st) if os.path.dirname(x) == stick(st) + "/courier"):
        L = letter(p)
        if L["kind"] != 1 or L["bad"] or L["from"] == s:
            continue
        c, o, e = run(["git", "index-pack", "--stdin", "--fix-thin"], W + "/" + s, data=L["pack"]) if int.from_bytes(L["pack"][8:12], "big") else (0, b"", b"")
        miss = [h for d in [L["refs"], *L["news"].values()] for h in d.values() if run(["git", "cat-file", "-e", h], W + "/" + s)[0]]
        print(f"old program at {s}: {L['from']} {L['number']}:", "can not be used" if c or miss else "fine, " + ", ".join(f"{k} {name(d['refs/heads/main'], s)}" for k, d in [(L["from"], L["refs"]), *L["news"].items()] if "refs/heads/main" in d))


# ---- the boat ----
def state(reader, st, who):
    """what a copy of the reader has of WHO after reading this stick"""
    d = "copy-" + reader
    shutil.rmtree(W + "/" + d, ignore_errors=True)
    shutil.copytree(W + "/" + reader, W + "/" + d, symlinks=True)
    c, o, e = run([BIN, "read", st], W + "/" + d)
    if c:
        return f"exit {c} {(e.decode().strip() or 'no word')[-90:]}"
    if run(["git", "fsck", "--connectivity-only"], W + "/" + d)[0]:
        return "a repository that is not healthy"
    return g(d, "for-each-ref", "--format=%(refname) %(objectname)", f"refs/remotes/{who}").strip()


def c_pulls(who, reader, st, *cmd):
    """pulls SCHOOL READER STICK COMMAND...: the command with the stick pulled out at the first, second, third ... thing"""
    S, R = stick(st), W + "/" + who
    for x in (S, R):
        shutil.rmtree(x + ".was", ignore_errors=True)
        shutil.copytree(x, x + ".was", symlinks=True)

    def back(a, b):
        shutil.rmtree(b, ignore_errors=True)
        shutil.copytree(a, b, symlinks=True)

    def others():
        out = {}
        for d, _, fs in os.walk(S):
            for f in fs:
                if not f.startswith(who + ".") and f != "visits.txt":
                    out[os.path.relpath(os.path.join(d, f), S)] = open(os.path.join(d, f), "rb").read()
        return out
    mine = lambda: {os.path.relpath(p, S): open(p, "rb").read() for p in found(st) if os.path.basename(p).startswith(who + ".")}
    line = " ".join(cmd)
    was, before, theirs = state(reader, S, who), mine(), others()
    if do(who, line, show=False):
        return print("it does not even work with a patient captain")
    then = state(reader, S, who)
    bad, k = [], 0
    while k < 3000:
        k += 1
        back(S + ".was", S)
        back(R + ".was", R)
        c, o, e = run([BIN, *args(who, line)], R, {"COURIER_PULL": str(k)})
        if c == 0:
            break
        say = lambda t: bad.append(f"k={k}: {t}")
        if c != 9:
            say(f"exit {c}")
        if any(others().get(p) != b for p, b in theirs.items()):
            say("something that is not ours has changed")
        left = mine()
        tries = [("", None)]
        if before and all(left.get(p) == b for p, b in before.items()):
            tries.append((" when the last file is cut", True))
        half = {}
        for t, cut in tries:
            if cut:
                for d, _, fs in os.walk(S):
                    for f in fs:
                        p = os.path.join(d, f)
                        q = os.path.join(S + ".was", os.path.relpath(p, S))
                        if not os.path.exists(q) or open(q, "rb").read() != open(p, "rb").read():
                            half[p] = open(p, "rb").read()
                            open(p, "wb").write(half[p][:len(half[p]) // 2])
            got = state(reader, S, who)
            if got not in (was, then):
                say(f"another school finds neither the old nor the new letter{t}: {got[:100]}")
        for p, b in half.items():
            open(p, "wb").write(b)
        if run(["git", "fsck", "--connectivity-only"], R)[0]:
            say("our repository is not healthy")
        if do(who, line, show=False):
            say("the second time it does not work")
        elif state(reader, S, who) != then:
            say("after the second time it is not there")
        new = mine()
        if any(p in new and p not in before and new[p] != b for p, b in left.items()):
            say("a number was used twice")
        if len(new) != 1:
            say(f"{len(new)} letters of ours")
    print("pulled out", "often enough," if k > 4 else f"only {k - 1} times,", "fine each time" if not bad else f"{len(bad)} times bad")
    for x in bad[:3]:
        print("  ", x)


def c_twice(who, st, other):
    """twice SCHOOL STICK OTHER: pulled out, the stick has gone with the boat, then something new is written and goes on another stick"""
    S, R = [stick(st), stick(other)], W + "/" + who
    for x in (*S, R):
        shutil.rmtree(x + ".was", ignore_errors=True)
        shutil.copytree(x, x + ".was", symlinks=True)
    ours = lambda t: {os.path.basename(p): open(p, "rb").read() for p in found(t) if os.path.basename(p).startswith(who + ".")}
    bad, k, seen = [], 0, 0
    while k < 3000:
        k += 1
        for x in (*S, R):
            shutil.rmtree(x, ignore_errors=True)
            shutil.copytree(x + ".was", x, symlinks=True)
        c, o, e = run([BIN, "send", S[0]], R, {"COURIER_PULL": str(k)})
        gone = ours(st)
        seen += len(gone) > 1 or (c == 9 and gone != {os.path.basename(p): open(p, "rb").read() for p in sorted(sum([[os.path.join(d, f) for f in fs] for d, _, fs in os.walk(S[0] + ".was")], [])) if os.path.basename(p).startswith(who + ".")})
        run(["git", "commit", "-q", "--allow-empty", "-m", "Written while the stick was away"], R, {"GIT_AUTHOR_DATE": "1772400000 +0000", "GIT_COMMITTER_DATE": "1772400000 +0000"})
        if do(who, "send " + other, show=False):
            bad.append(f"k={k}: the other stick gets nothing")
        for f, b in ours(other).items():
            if f in gone and gone[f] != b:
                bad.append(f"k={k}: {f} is something else on each stick")
        if c == 0:
            break
    print("every number is one letter" if not bad and seen else f"{len(bad)} times bad" if bad else "never pulled out with the new letter on it")
    for x in bad[:3]:
        print("  ", x)


def main():
    for no, x in enumerate(open(SCRIPT, encoding="utf-8"), 1):
        x = x.rstrip("\n")
        if not x or x.startswith("#"):
            continue
        w, _, rest = x.partition(" ")
        if w == "do":
            s, _, r = rest.partition(" ")
            do(s, r)
        elif w == "say":
            print("--", rest)
        elif "c_" + w in globals():
            try:
                globals()["c_" + w](*(shlex.split(rest) if w not in ("write", "line", "commit", "school", "teacher", "remember") else rest.split(" ")))
            except (OSError, IndexError, subprocess.TimeoutExpired, AttributeError, KeyError) as e:
                print(f"line {no}, {w}: can not be done: {type(e).__name__}")
        else:
            raise SystemExit(f"line {no}: {w}?")


main()
