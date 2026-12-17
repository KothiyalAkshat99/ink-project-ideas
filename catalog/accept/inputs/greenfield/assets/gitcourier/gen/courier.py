#!/usr/bin/env python3
"""Reference for gitcourier in Python (standard library and git). REF_STAGE=n: the product after session n. REF_BUG=name: a wrong one.
The cipher is a stand-in (HMAC-SHA256 as a key stream): Python has no AES, and the checks only look at what is sealed from outside."""
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta

ST, BUG = int(os.environ.get("REF_STAGE") or 10), os.environ.get("REF_BUG", "")
NAME = re.compile(r"[a-z][a-z0-9-]*\Z")
GENV = {k: v for k, v in os.environ.items()}


class Fail(Exception):
    pass


def git(*a, data=None, ok=False, env=None, cwd=None):
    r = subprocess.run(["git", *a], input=data, capture_output=True, env={**GENV, **(env or {})}, cwd=cwd)
    if r.returncode and not ok:
        raise Fail(f"git {a[0]}: " + r.stderr.decode(errors="replace").strip()[-300:])
    return r if ok else r.stdout


def lines(b):
    return b.decode(errors="surrogateescape").splitlines()


def now():
    return os.environ.get("COURIER_NOW") or time.strftime("%Y-%m-%d %H:%M")


# ---- the stick ----
class Stick:
    def __init__(s, path):
        s.path, s.dir = path, os.path.join(path, "courier")
        if not os.path.isdir(path):
            raise Fail(f"no stick at {path}")
        s.k = int(os.environ.get("COURIER_PULL") or 0) if ST >= 5 else 0

    def thing(s):
        if s.k == 1:
            sys.stdout.flush()
            os._exit(9)
        s.k -= s.k > 0

    def mkdir(s, d):
        if not os.path.isdir(d):
            s.mkdir(os.path.dirname(d))
            s.thing()
            os.mkdir(d)

    def write(s, p, data):
        s.mkdir(os.path.dirname(p))
        s.thing()
        with open(p, "wb", buffering=0) as f:
            for i in range(0, len(data), 4096):
                s.thing()
                f.write(data[i:i + 4096])
            os.fsync(f.fileno())

    def delete(s, p):
        s.thing()
        os.remove(p)

    def put(s, p, data):
        if BUG == "inplace":
            return s.write(p, data)
        s.write(p[:-7] + ".part", data)
        s.thing()
        os.replace(p[:-7] + ".part", p)

    def files(s, repo=None):
        """[(path, repository, school, number)]"""
        out = []
        dirs = [(s.dir, "lessons")]
        if ST >= 9 and BUG != "blind" and os.path.isdir(s.dir):
            dirs += [(os.path.join(s.dir, d), d) for d in sorted(os.listdir(s.dir)) if NAME.match(d) and os.path.isdir(os.path.join(s.dir, d))]
        for d, r in dirs:
            if repo and r != repo:
                continue
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                m = re.fullmatch(r"([a-z][a-z0-9-]*)\.([1-9]\d*)\.letter", f)
                if m and os.path.isfile(os.path.join(d, f)):
                    out.append((os.path.join(d, f), r, m[1], int(m[2])))
        return out


class Block:
    def __init__(b, school, number, written):
        b.school, b.number, b.written = school, number, written
        b.refs, b.has, b.thanks, b.by, b.speaks = {}, [], {}, "", 1

    def rows(b, own):
        o = [f"from {b.school}", f"number {b.number}", f"written {b.written}"] if own else [f"news {b.school} {b.number} {b.written}"]
        if b.by and 3 <= ST < 8:
            o.append(f"by {b.by}")
        if b.speaks > 1:
            o.append(f"speaks {b.speaks}")
        return o, [f"ref {h} {n}" for n, h in sorted(b.refs.items())] + [f"thanks {c} {t}" for c, t in sorted(b.thanks.items())] + [f"has {h}" for h in sorted(b.has)]


class Letter:
    """kind: ok, broken, newer"""
    def __init__(l, path, repo, school, number):
        l.path, l.repo, l.school, l.number, l.kind = path, repo, school, number, "broken"
        l.own, l.news, l.needs, l.gone, l.version = None, {}, [], {}, 1
        with open(path, "rb") as f:
            raw = f.read()
        l.raw = raw
        m = re.match(rb"courier letter (\d+)\n", raw)
        if not m:
            return
        if int(m[1]) > (2 if ST >= 9 else 1):
            l.kind = "newer"
            return
        l.version = int(m[1])
        at = raw.find(b"\nend\n")
        if at < 0:
            return
        l.pack = raw[at + 5:]
        s = re.match(rb"courier letter \d+\nsum ([0-9a-f]{64})\n", raw)
        if s and ST >= 5 and hashlib.sha256(raw[s.end():]).hexdigest().encode() != s[1]:
            return
        if len(l.pack) < 32 or hashlib.sha1(l.pack[:-20]).digest() != l.pack[-20:]:
            return
        b = None
        try:
            for x in raw[:at].decode("utf-8", "surrogateescape").split("\n")[1:]:
                w, _, v = x.partition(" ")
                if w == "from":
                    b = l.own = Block(v, 0, "")
                elif w == "number":
                    b.number = int(v)
                elif w == "written":
                    b.written = v
                elif w == "by":
                    b.by = v
                elif w == "speaks" and ST >= 9:
                    b.speaks = int(v)
                elif w == "needs" and ST >= 7:
                    l.needs.append(v)
                elif w == "ref":
                    h, _, n = v.partition(" ")
                    b.refs[n] = h
                elif w == "has" and ST >= 7:
                    b.has.append(v)
                elif w == "thanks" and ST >= 4:
                    c, _, t = v.partition(" ")
                    b.thanks[c] = t
                elif w == "news" and ST >= 3:
                    n, k, t = v.split(" ", 2)
                    b = l.news[n] = Block(n, int(k), t)
                elif w == "gone" and ST >= 7:
                    n, k = v.split()
                    l.gone[n] = int(k)
        except (ValueError, AttributeError):
            return
        if l.own and l.own.school == school and l.own.number == number:
            l.kind = "ok"


def letters(stick, repo=None):
    return [Letter(*f) for f in stick.files(repo)]


def best_own(ls):
    """the newest whole letter of each school"""
    out = {}
    for l in ls:
        if l.kind == "ok" and (l.school not in out or l.number > out[l.school].number):
            out[l.school] = l
    return [out[k] for k in sorted(out)]


# ---- the repository ----
class Repo:
    def __init__(r, named=True):
        g = git("rev-parse", "--absolute-git-dir", ok=True)
        if g.returncode:
            raise Fail("not inside a repository")
        r.git = g.stdout.decode().strip()
        r.me = git("config", "courier.school", ok=True).stdout.decode().strip()
        if named and not NAME.match(r.me):
            raise Fail("who are you? git config courier.school NAME")
        r.name = (git("config", "courier.repository", ok=True).stdout.decode().strip() or "lessons") if ST >= 9 else "lessons"
        r.file = os.path.join(r.git, "courier.json")
        s = json.load(open(r.file)) if os.path.exists(r.file) else {}
        r.last, r.gone, r.seen, r.sealed, r.mythanks, r.keep = s.get("last", 0), s.get("gone", {}), s.get("seen", []), s.get("sealed", {}), s.get("thanks", {}), s.get("stick", {})
        r.schools = {}
        for k, v in s.get("schools", {}).items():
            r.schools[k] = b = Block(k, v["number"], v["written"])
            b.refs, b.has, b.thanks, b.by, b.speaks = v["refs"], v["has"], v["thanks"], v["by"], v["speaks"]
            b.tips = v.get("sent", [])

    def save(r):
        d = {"last": r.last, "gone": r.gone, "seen": r.seen, "sealed": r.sealed, "thanks": r.mythanks, "stick": r.keep,
             "schools": {k: dict(number=b.number, written=b.written, refs=b.refs, has=b.has, thanks=b.thanks, by=b.by, speaks=b.speaks, sent=getattr(b, "tips", [])) for k, b in r.schools.items()}}
        with open(r.file + ".new", "w") as f:
            json.dump(d, f)
        os.replace(r.file + ".new", r.file)

    def refs(r, *what):
        return {n: h for h, n in (x.split(" ", 1) for x in lines(git("for-each-ref", "--format=%(objectname) %(refname)", *what)))}

    def have(r, shas):
        shas = list(dict.fromkeys(shas))
        out = lines(git("cat-file", "--batch-check=%(objecttype)", data="".join(s + "\n" for s in shas).encode())) if shas else []
        return {s for s, t in zip(shas, out) if not t.endswith("missing")}

    def commits(r, tips):
        tips = r.have(tips)
        return set(lines(git("rev-list", "--stdin", data="".join(t + "\n" for t in tips).encode()))) if tips else set()

    def independent(r, tips):
        """commits only, those that are in no other one"""
        tips = list(r.have(tips))
        if not tips:
            return []
        c = lines(git("rev-parse", *[t + "^{commit}" for t in tips], ok=True).stdout)
        c = sorted({x for x in c if re.fullmatch("[0-9a-f]{40}", x)})
        return sorted(set(lines(git("merge-base", "--independent", *c)))) if len(c) > 1 else c


def open_refs(refs):
    return {n: h for n, h in refs.items() if not n.startswith("refs/sealed/")}


def my_refs(r):
    out = {n: h for n, h in r.refs("refs/heads", "refs/tags").items()}
    for n, s in r.sealed.items():
        h = out.pop("refs/heads/" + n, None)
        if h and h != s["commit"]:
            raise Fail(f"{n} has changed, seal it again")
        out["refs/sealed/" + n] = s["blob"]
    return out


def has_lines(r):
    return r.independent(list(r.refs("refs/heads", "refs/tags").values()) + [h for b in r.schools.values() for n, h in open_refs(b.refs).items()])


def write_letter(r, stick, refs, to=None, whole=False, unit=True):
    """the one place where a letter is made"""
    old = [f for f in stick.files(r.name) if f[2] == r.me]
    number = max([r.last] + [f[3] for f in old]) + 1
    me = Block(r.me, number, now())
    me.refs, me.thanks, me.by = refs, r.mythanks, git("config", "user.name", ok=True).stdout.decode().strip()
    me.speaks = 2 if ST >= 9 else 1
    if to is not None:
        for s in to:
            if s != r.me and not NAME.match(s):
                raise Fail(f"{s} is no school")
    people = sorted(r.schools) if to is None else [s for s in to if s != r.me]
    needs = []
    if ST >= 7:
        me.has = has_lines(r)
        if people and not whole and all(p in r.schools and (r.schools[p].has or BUG == "sent") for p in people) and BUG != "full":
            each = [r.commits(getattr(r.schools[p], "tips", []) + r.schools[p].has if BUG == "sent" else [h for n, h in open_refs(r.schools[p].refs).items()] if BUG == "narrow" else r.schools[p].has) for p in people]
            if all(each):
                both = set.intersection(*each)
                needs = r.independent(both) if both else []
    two = ST >= 9 and (r.name != "lessons" or BUG == "only2" or (all(p in r.schools and r.schools[p].speaks >= 2 for p in people) if people else not any("/" not in os.path.relpath(f[0], stick.dir) and f[2] != r.me for f in stick.files("lessons"))))
    head, tail = me.rows(True)
    body = head + [f"needs {x}" for x in needs] + tail
    if ST >= 3:
        for s in sorted(r.schools):
            a, b = r.schools[s].rows(False)
            body += a + b
        body += [f"gone {s} {n}" for s, n in sorted(r.gone.items())]
    wants = set(refs.values()) | ({h for b in r.schools.values() for h in b.refs.values()} if ST >= 3 else set())
    pack = git("pack-objects", "--revs", "--stdout", "--thin", "--delta-base-offset", "-q", data="".join(f"{w}\n" for w in sorted(wants)).encode() + "".join(f"^{x}\n" for x in needs).encode())
    data = ((["repository " + r.name] if two else []) + body + ["end"])
    data = "".join(x + "\n" for x in data).encode("utf-8", "surrogateescape") + pack
    data = f"courier letter {2 if two else 1}\n".encode() + (b"sum " + hashlib.sha256(data).hexdigest().encode() + b"\n" if ST >= 5 else b"") + data
    if ST >= 5 and os.environ.get("COURIER_ROOM"):
        room = int(os.environ["COURIER_ROOM"])
        if len(data) > room:
            raise Fail(f"no room on the stick: {len(data) - room} bytes too many")
    r.last = number
    for p in people:
        if p in r.schools:
            r.schools[p].tips = list(wants & r.commits(wants)) if BUG == "sent" else []
    if BUG != "forgetful":
        r.save()
    if BUG == "early":
        for f in old:
            stick.delete(f[0])
    stick.put(os.path.join(stick.dir, *([r.name] if two else []), f"{r.me}.{number}.letter"), data)
    if BUG != "early":
        for f in old:
            stick.delete(f[0])
    v = os.path.join(stick.dir, "visits.txt")
    if ST >= 8 and os.path.exists(v):
        stick.delete(v)
    r.save()
    return number


def counts(refs):
    n = {k: sum(x.startswith(f"refs/{k}/") for x in refs) for k in ("heads", "tags", "sealed")}
    return f"{n['heads']} branches" + (f", {n['tags']} tags" if n["tags"] else "") + (f", {n['sealed']} sealed" if n["sealed"] else "")


def send(r, stick, to=None, whole=False):
    refs = my_refs(r)
    return [f"{r.me} {write_letter(r, stick, refs, to, whole)}: {counts(refs)}"]


def take_pack(r, l):
    """the objects of a letter into the repository; False if something is missing"""
    if l.needs and len(r.have(l.needs)) < len(l.needs):
        return False
    if int.from_bytes(l.pack[8:12], "big"):
        p = git("index-pack", "--stdin", "--fix-thin", data=l.pack, ok=True)
        if p.returncode:
            return False
    want = {h for b in [l.own, *l.news.values()] for h in b.refs.values()}
    if len(r.have(want)) < len(want):
        return False
    return not git("rev-list", "--objects", "--quiet", "--stdin", "--not", "--all", data="".join(w + "\n" for w in want).encode(), ok=True).returncode


def take_all(r, ls):
    """letters in any order: what one needs may be in another one"""
    ok, more = set(), True
    while more:
        more = False
        for l in ls:
            if l.path not in ok and take_pack(r, l):
                ok.add(l.path)
                more = True
    return ok


def set_school(r, b):
    """the refs of a school as its block says"""
    up, old = [], r.refs(f"refs/remotes/{b.school}", f"refs/courier/{b.school}")
    want = {}
    for n, h in b.refs.items():
        want[f"refs/courier/{b.school}/{n[5:]}"] = h
        if n.startswith("refs/heads/"):
            want[f"refs/remotes/{b.school}/{n[11:]}"] = h
    for n in old:
        k = n[len(f"refs/remotes/{b.school}/"):] if n.startswith("refs/remotes/") else None
        if n not in want and not (k and "refs/sealed/" + k in b.refs):
            up.append(f"delete {n}\n")
    up += [f"update {n} {h}\n" for n, h in want.items() if old.get(n) != h]
    if up:
        git("update-ref", "--stdin", data="".join(sorted(up)).encode())


def read(r, stick, quiet=False):
    out, tail = [], []
    ls = letters(stick, r.name)
    for l in ls:
        if l.kind == "broken" and l.school != r.me and ST >= 5:
            out.append(f"{l.school} {l.number}: broken")
        if l.kind == "newer" and l.school != r.me:
            out.append(f"{l.school} {l.number}: a newer letter, get the new program")
        if l.kind == "ok":
            r.last = max([r.last] + [b.number for b in [l.own, *l.news.values()] if b.school == r.me])
    good = [l for l in ls if l.kind == "ok" and l.school != r.me]
    if BUG == "late":                                  # only what stands in a letter of its own
        for l in good:
            l.news = {}
    gone = {}
    for l in good:
        for s, n in l.gone.items():
            gone[s] = max(gone.get(s, 0), n)
    cand = {}
    for l in good:
        for b in [l.own, *l.news.values()]:
            if b.school != r.me:
                cand.setdefault(b.school, []).append((b.number, b is l.own, l.path, b, l))
    before = set(lines(git("rev-list", "--all")))
    useful = [l for l in good if any(b.school != r.me and b.number > max(r.schools[b.school].number if b.school in r.schools else 0, r.gone.get(b.school, 0)) for b in [l.own, *l.news.values()])]
    done = take_all(r, useful)
    direct = {l.school: l for l in best_own(good)}
    for s in sorted(cand):
        have = max(r.schools[s].number if s in r.schools else 0, r.gone.get(s, 0))
        missing, took = None, False
        tries = sorted(cand[s], key=lambda c: (c[0], c[1], c[2]), reverse=True)
        for n, own, _, b, l in tries:
            if n <= have:
                break
            if l.path not in done:
                missing = missing or n
                continue
            b.by = b.by if ST < 8 else ""
            r.schools[s] = b
            r.gone.pop(s, None)
            set_school(r, b)
            new = r.commits(open_refs(b.refs).values()) - before
            before |= new
            tail.append(f"{s} {n}: {len(new)} new commits")
            for t, h in sorted(b.refs.items()):
                if t.startswith("refs/tags/"):
                    mine = r.refs(t).get(t)
                    if not mine:
                        git("update-ref", t, h)
                    elif mine != h:
                        tail.append(f"tag {t[10:]} is another one at {s}")
            took = True
            break
        if not took:
            if missing:
                tail.append(f"{s} {missing}: needs more than we have")
            elif tries:
                tail.append(f"{s} {tries[0][0]}: nothing new")
    for s, n in gone.items():
        if s != r.me and (s not in r.schools or r.schools[s].number <= n) and r.gone.get(s, 0) < n:
            forget(r, s, n)
    r.save()
    if not tail and not out:
        out = ["no letters"]
    return out + tail


def forget(r, s, n):
    b = Block(s, 0, "")
    set_school(r, b)
    r.schools.pop(s, None)
    r.gone[s] = n


# ---- joining ----
def merge_two(r, a, sa, b, sb, branch, two):
    p = git("merge-tree", "--write-tree", "-z", "--no-messages", "--allow-unrelated-histories", a, b, ok=True)
    if p.returncode not in (0, 1):
        raise Fail("git merge-tree: " + p.stderr.decode()[-200:])
    parts = p.stdout.decode("utf-8", "surrogateescape").split("\0")
    tree = parts[0]
    if p.returncode:
        st = {}
        for x in parts[1:]:
            m = re.match(r"(\d+) ([0-9a-f]+) (\d)\t(.*)\Z", x, re.S)
            if m:
                st.setdefault(m[4], {})[int(m[3])] = (m[1], m[2])
        if ST == 3 and os.environ.get("REF_PLAIN"):
            raise Fail(f"can not join {branch}: " + ", ".join(sorted(st)))
        ix = {"GIT_INDEX_FILE": os.path.join(r.git, "courier.index")}
        if os.path.exists(ix["GIT_INDEX_FILE"]):
            os.remove(ix["GIT_INDEX_FILE"])
        git("read-tree", tree, env=ix)
        for path in sorted(st):
            v, info = st[path], []
            keep = v.get(2) or v.get(3)
            info.append(f"{keep[0]} {keep[1]}\t{path}\0" if keep else f"0 {'0' * 40}\t{path}\0")
            if 2 in v and 3 in v and v[2] != v[3]:
                d, f = os.path.split(path)
                stem, dot, ext = f.rpartition(".")
                stem, ext = (stem, "." + ext) if dot and stem else (f, "")
                k = 1
                while True:
                    other = os.path.join(d, f"{stem}.{sb}{'.' + str(k) if k > 1 else ''}{ext}")
                    x = lines(git("ls-files", "-s", "--", ":(literal)" + other, env=ix))
                    if not x or x[0].split()[1] == v[3][1]:
                        break
                    k += 1
                info.append(f"{v[3][0]} {v[3][1]}\t{other}\0")
                two.append(path)
            git("update-index", "-z", "--add", "--index-info", data="".join(info).encode("utf-8", "surrogateescape"), env=ix)
        tree = git("write-tree", env=ix).decode().strip()
        os.remove(ix["GIT_INDEX_FILE"])
    when = max(int(x) for x in lines(git("show", "-s", "--format=%ct", a, b)))
    if BUG == "ours":
        when = int(datetime.strptime(now(), "%Y-%m-%d %H:%M").timestamp()) + len(r.me)
    e = {"GIT_AUTHOR_NAME": "gitcourier", "GIT_AUTHOR_EMAIL": "gitcourier@stick", "GIT_AUTHOR_DATE": f"{when} +0000", "GIT_COMMITTER_NAME": "gitcourier", "GIT_COMMITTER_EMAIL": "gitcourier@stick", "GIT_COMMITTER_DATE": f"{when} +0000"}
    return git("commit-tree", tree, "-p", a, "-p", b, data=f"join {branch}\n".encode(), env=e).decode().strip()


def join(r, branch="main"):
    ref = "refs/heads/" + branch
    heads = {s: b.refs[ref] for s, b in r.schools.items() if ref in b.refs}
    mine = r.refs(ref).get(ref)
    if mine:
        heads[r.me] = mine
    if not heads:
        return ["nothing to join"]
    left = set(r.independent(heads.values()))
    order = []
    for s in sorted(heads, key=(lambda s: (s != r.me, s)) if BUG == "ours" else None):
        if heads[s] in left:
            left.remove(heads[s])
            order.append((s, heads[s]))
    acc, name, two = order[0][1], order[0][0], []
    for s, h in order[1:]:
        acc = merge_two(r, acc, name, h, s, branch, two)
    had = r.commits([mine]) if mine else set()
    news = [s for s in sorted(heads) if heads[s] not in had]
    if not news:
        return ["nothing to join"]
    move(r, branch, mine, acc)
    return ["joined " + ", ".join(news)] + [f"two versions: {p}" for p in sorted(set(two))]


def move(r, branch, old, new):
    ref = "refs/heads/" + branch
    bare = git("rev-parse", "--is-bare-repository").strip() == b"true"
    if not bare and git("symbolic-ref", "-q", "HEAD", ok=True).stdout.decode().strip() == ref:
        top = git("rev-parse", "--show-toplevel").decode().rstrip("\n")
        if old:
            if git("merge", "--ff-only", "-q", new, ok=True, cwd=top).returncode:
                raise Fail(f"{branch} has changes that are not committed")
        else:
            if git("read-tree", "-m", "-u", new, ok=True, cwd=top).returncode:
                raise Fail(f"{branch} has changes that are not committed")
            git("update-ref", ref, new)
    else:
        git("update-ref", ref, new)


def first_main(r):
    best = None
    for s in sorted(r.schools):
        h = r.schools[s].refs.get("refs/heads/main")
        if h:
            n = len(r.commits([h]))
            if not best or n > best[0]:
                best = (n, s, h)
    if not best:
        return []
    move(r, "main", None, best[2])
    return [f"main is the one of {best[1]}"]


def visit(r, stick):
    out = read(r, stick)
    if not r.refs("refs/heads/main"):
        out += first_main(r)
    out += join(r) + send(r, stick)
    if ST < 8:
        v = os.path.join(stick.dir, "visits.txt")
        old = open(v, "rb").read() if os.path.exists(v) else b""
        stick.write(v, old + f"{now()} {r.me} {git('config', 'user.name').decode().strip()}\n".encode())
    return out


# ---- looking ----
def look(stick, repo, everything, ways):
    ls = letters(stick)
    names = sorted({l.repo for l in ls if l.kind == "ok"} | {"lessons"}, key=lambda n: (n != "lessons", n)) if everything else [repo]
    out = []
    for n in names:
        mine = best_own(l for l in ls if l.repo == n)
        rows = []
        for l in mine:
            b = l.own
            rows.append(f"{l.school:<12}{l.number:>5}  {b.written}  " + ", ".join(x[11:] for x in sorted(b.refs) if x.startswith("refs/heads/")) + (f" ({b.by})" if b.by and ST < 8 else ""))
        if n != "lessons" and everything:
            rows = ["", n + ":"] + rows
        elif not rows and (not everything or names == ["lessons"]):
            rows = ["no letters"]
        out += rows
        if ways:
            best = {}
            for l in mine:
                best[l.school] = (l.number, {s: b.number for s, b in l.news.items()})
            out += [""] + [f"{s}: " + ", ".join(f"{k} {v}" for k, v in sorted(w.items(), key=lambda x: (-x[1], x[0]))) if w else f"{s}: nothing" for s, (_, w) in sorted(best.items())]
    v = os.path.join(stick.dir, "visits.txt")
    if ST < 8 and os.path.exists(v):
        out += [""] + open(v, encoding="utf-8").read().splitlines()[-10:]
    return [x.rstrip() for x in (out[1:] if out and out[0] == "" else out)]


def who(r):
    ours = set(r.refs("refs/heads", "refs/tags").values())
    for b in r.schools.values():
        ours |= set(open_refs(b.refs).values())
    every, out = r.commits(x for x in ours if x), []
    for s, b in sorted(r.schools.items()):
        n = len(every - r.commits(b.has))
        out.append(f"{s:<12}{b.number:>5}  {b.written}  " + ("never said" if not b.has else f"{n} behind" if n else "up to date") + (" (old)" if b.speaks < 2 and ST >= 9 else ""))
    return out


def clean(stick):
    out = []
    ls = letters(stick)
    newest = {}
    for l in ls:
        if l.kind == "ok":
            newest[l.repo, l.school] = max(newest.get((l.repo, l.school), 0), l.number)
    bad = [l.path for l in ls if l.kind == "broken" or (l.kind == "ok" and l.number < newest[l.repo, l.school])]
    for d, _, fs in os.walk(stick.dir):
        bad += [os.path.join(d, f) for f in fs if f.endswith(".part")]
    for p in sorted(bad, key=lambda p: os.path.relpath(p, stick.dir)):
        stick.delete(p)
        out.append("away " + os.path.relpath(p, stick.dir))
    return out or ["clean"]


def wash(path):
    s = Stick(path)
    n, v = 0, 0
    f = os.path.join(s.dir, "visits.txt")
    if os.path.exists(f):
        v = len(open(f, "rb").read().splitlines())
        s.delete(f)
    for l in letters(s):
        if l.kind != "ok":
            continue
        at = l.raw.index(b"\nend\n")
        head = l.raw[:at].split(b"\n")
        less = [x for x in head if not x.startswith(b"by ")]
        if len(less) < len(head):
            n += 1
            rest = l.raw[at:]
            if less[1].startswith(b"sum "):
                less[1] = b"sum " + hashlib.sha256(b"\n".join(less[2:]) + rest).hexdigest().encode()
            s.put(l.path, b"\n".join(less) + rest)
    return [f"{path}: {n} letters, {v} visits" if n or v else f"{path}: clean"]


# ---- sealed ----
def stream(key, nonce, data):
    out = bytearray()
    for i in range(0, len(data), 32):
        k = hmac.digest(key, nonce + i.to_bytes(8, "big"), "sha256")
        out += bytes(a ^ b for a, b in zip(data[i:i + 32], k))
    return bytes(out)


def lock(key, data):
    n = os.urandom(12)
    c = stream(key, n, data)
    return n + c + hmac.digest(key, n + c, "sha256")


def unlock(key, data):
    if len(data) < 44 or not hmac.compare_digest(hmac.digest(key, data[:-32], "sha256"), data[-32:]):
        return None
    return stream(key, data[:12], data[12:-32])


def derive(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)


def first_line(f):
    return open(f, encoding="utf-8").read().split("\n")[0]


def seal(r, name, password, each):
    h = r.refs("refs/heads/" + name).get("refs/heads/" + name)
    if not h:
        raise Fail(f"no branch {name}")
    key, salt = os.urandom(32), os.urandom(16)
    doors = {"": derive(password, salt)} if password is not None else {s: derive(p, salt + s.encode()) for s, p in each.items()}
    bundle = git("bundle", "create", "-q", "-", "refs/heads/" + name) if BUG != "plain" else b""
    head = json.dumps({"salt": salt.hex(), "doors": {s: lock(k, key).hex() for s, k in doors.items()}}).encode()
    blob = b"courier sealed\n" + head + b"\n" + lock(key, h.encode() + bundle)
    b = git("hash-object", "-w", "--stdin", data=blob).decode().strip()
    git("update-ref", "refs/courier/own/sealed/" + name, b)
    r.sealed[name] = {"commit": h, "blob": b, "key": key.hex()}
    r.save()
    return [f"{name} is sealed"]


def unseal(r, name, password):
    ok = [(s, b.refs["refs/sealed/" + name]) for s, b in sorted(r.schools.items()) if "refs/sealed/" + name in b.refs]
    if not ok:
        raise Fail("nothing sealed with that name")
    for s, blob in ok:
        try:
            _, head, body = git("cat-file", "blob", blob).split(b"\n", 2)
            head = json.loads(head)
            salt = bytes.fromhex(head["salt"])
            for d, door in head["doors"].items():
                if d in ("", r.me):
                    key = unlock(derive(password, salt + d.encode()), bytes.fromhex(door))
                    data = key and unlock(key, body)
                    if data:
                        with tempfile.NamedTemporaryFile(dir=r.git, suffix=".bundle") as f:
                            f.write(data[40:])
                            f.flush()
                            git("bundle", "unbundle", f.name)
                        git("update-ref", f"refs/remotes/{s}/{name}", data[:40].decode())
                        return [f"{name} of {s} is open"]
        except (ValueError, KeyError):
            pass
    raise Fail(f"{name} does not open")


# ---- as a git remote ----
def remote(stick):
    r = Repo(named=False)
    ls = [l for l in best_own(letters(stick, r.name))]
    best = {}
    for l in ls:
        for b in [l.own]:
            best[b.school] = (b, l)
    pushes = []

    def say(*x):
        for y in x:
            sys.stdout.write(y + "\n")
        sys.stdout.flush()
    for x in sys.stdin:
        x = x.rstrip("\n")
        if x == "capabilities":
            say("fetch", "push", "")
        elif x.startswith("list"):
            out, head = {}, None
            for s, (b, l) in sorted(best.items()):
                for n, h in b.refs.items():
                    if n.startswith("refs/heads/"):
                        out[f"refs/heads/{s}/{n[11:]}"] = h
                    elif n.startswith("refs/tags/"):
                        out.setdefault(n, h)
                if "refs/heads/main" in b.refs and not head:
                    head = f"@refs/heads/{s}/main HEAD"
            if x == "list for-push" and r.me in best:
                for n, h in best[r.me][0].refs.items():
                    if n.startswith("refs/heads/"):
                        out[n] = h
            say(*([head] if head else []), *[f"{h} {n}" for n, h in sorted(out.items())], "")
        elif x.startswith("fetch "):
            for x in iter(lambda: sys.stdin.readline().rstrip("\n"), ""):
                pass
            done = take_all(r, [l for _, l in best.values()])
            for s, (b, l) in sorted(best.items()):
                if l.path not in done:
                    sys.stderr.write(f"{s} {b.number}: needs more than we have\n")
            say("")
        elif x.startswith("push "):
            pushes = [x[5:]] + [y[5:] for y in iter(lambda: sys.stdin.readline().rstrip("\n"), "")]
            if not NAME.match(r.me):
                raise Fail("who are you? git config courier.school NAME")
            refs, res, wrote = dict(best[r.me][0].refs) if r.me in best else {}, [], False
            for p in pushes:
                force, p = p.startswith("+"), p.lstrip("+")
                src, _, dst = p.partition(":")
                n = dst
                if dst.startswith(f"refs/heads/{r.me}/"):
                    n = "refs/heads/" + dst[len(f"refs/heads/{r.me}/"):]
                other = dst[11:].split("/")[0] if dst.startswith("refs/heads/") and "/" in dst[11:] else None
                if n == dst and other and (other in best or other in r.schools):
                    res.append(f"error {dst} that belongs to {other}")
                    continue
                if not src:
                    refs.pop(n, None)
                else:
                    h = git("rev-parse", src).decode().strip()
                    old = refs.get(n)
                    if old and not force and n.startswith("refs/heads/") and (old not in r.have([old]) or git("merge-base", "--is-ancestor", old, h, ok=True).returncode):
                        res.append(f"error {dst} non-fast-forward")
                        continue
                    refs[n] = h
                wrote = True
                res.append(f"ok {dst}")
            if wrote:
                write_letter(r, stick, refs)
            say(*res, "")
        elif not x:
            return


def stick_path(name):
    if not os.path.isdir(name):
        u = git("config", f"remote.{name}.url", ok=True).stdout.decode().strip()
        if u.startswith("courier::"):
            return u[9:]
    return name


# ---- the screen ----
def screen(r, keys):
    mail = git("config", "user.email", ok=True).stdout.decode().strip()
    where, thanks = {}, {}
    for s, b in sorted(r.schools.items()):
        for c in r.commits(h for n, h in b.refs.items() if n.startswith("refs/heads/")):
            where.setdefault(c, s)
        for c, t in b.thanks.items():
            thanks.setdefault(c, []).append((s, t))
    for c, t in r.mythanks.items():
        thanks.setdefault(c, []).append((r.me, t))
    mine = r.commits(r.refs("refs/heads").values())
    for c in mine:
        if c in thanks:
            where.setdefault(c, r.me)
    info = {}
    if where:
        raw = git("log", "--no-walk=unsorted", "--stdin", "-z", "--format=%H%x01%P%x01%ct%x01%an%x01%ae%x01%s", data="".join(c + "\n" for c in where).encode()).decode("utf-8", "replace")
        for x in raw.split("\0"):
            if x:
                h, p, t, an, ae, s = x.strip("\n").split("\x01")
                others = any(sc != r.me for sc, _ in thanks.get(h, []))
                if len(p.split()) < 2 and (ae != mail or others):
                    info[h] = (int(t), an, s, where[h] if ae != mail else r.me)
    L = sorted(info, key=lambda h: (-info[h][0], h))
    at, top, mode, sel, scroll, typed = 0, 0, "list", 0, 0, None

    def files(h):
        p = git("rev-parse", h + "^", ok=True)
        base = p.stdout.decode().strip() if not p.returncode else "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
        git("hash-object", "-t", "tree", "-w", "--stdin", data=b"")
        st = git("diff", "--name-status", "--no-renames", "-z", base, h).decode("utf-8", "replace").split("\0")
        num = {}
        for x in git("diff", "--numstat", "--no-renames", "-z", base, h).decode("utf-8", "replace").split("\0"):
            if x:
                a, d, n = x.split("\t")
                num[n] = (a, d)
        return sorted((n, {"A": "+", "D": "-"}.get(k, "~"), num.get(n, ("-", "-"))) for k, n in zip(st[0::2], st[1::2]))

    def text(h, n, k):
        if k == "-":
            return ["Gone."]
        b = git("cat-file", "blob", f"{h}:{n}")
        if b"\0" in b:
            return [f"A picture, {len(b)} bytes."]
        out = []
        for x in b.decode("utf-8", "replace").splitlines():
            out += [x[i:i + 72] for i in range(0, max(len(x), 1), 72)]
        return out

    def seen(h):
        if h not in r.seen:
            r.seen.append(h)
            r.save()

    def draw():
        s = [""] * 20
        if typed is not None:
            s[0] = "Thanks for: " + info[L[at]][2]
            s[2] = "> " + typed
            s[19] = "enter send   back forget"
        elif mode == "list":
            n = f"{sum(h not in r.seen for h in L)} new"
            s[0] = "News" + n.rjust(68)
            for i, h in enumerate(L[top:top + 16]):
                _, an, sub, sc = info[h]
                s[2 + i] = ("> " if top + i == at else "  ") + ("* " if h not in r.seen else "  ")[0] + ("+" if h in thanks else " ") + f"{sc[:11]:<12}{an[:19]:<20}{sub}"[:68]
            if not L:
                s[2] = "Nothing yet. The ferry comes."
            s[19] = "enter read   t thank   quit"
        elif mode == "commit":
            h = L[at]
            s[0], s[1] = info[h][2], f"{info[h][3]}, {info[h][1]}"
            rows = [("> " if i == sel else "  ") + f"{k} {n}" + (f"  +{a} -{d}" if a != "-" else "") for i, (n, k, (a, d)) in enumerate(files(h))]
            t = [f"{a}: {b}" for a, b in sorted(thanks.get(h, []))]
            s[3:19] = ((rows + ([""] + t if t else []))[max(0, sel - 12):] + [""] * 16)[:16]
            s[19] = "enter read   t thank   back   quit"
        else:
            n, k, _ = files(L[at])[sel]
            s[0] = n
            s[2:18] = (text(L[at], n, k)[scroll:scroll + 16] + [""] * 16)[:16]
            s[19] = "back   quit"
        return "".join(x[:72].rstrip() + "\n" for x in s)

    for k in keys:
        if typed is not None:
            if k.startswith("type "):
                typed += k[5:]
            elif k == "enter" and typed.strip():
                h = L[at]
                r.mythanks[h] = typed.strip()
                thanks[h] = [x for x in thanks.get(h, []) if x[0] != r.me] + [(r.me, typed.strip())]
                r.save()
                typed = None
            elif k == "back":
                typed = None
        elif k == "quit":
            break
        elif k == "t" and L and mode in ("list", "commit") and ST >= 4:
            typed = ""
        elif k in ("down", "up"):
            d = 1 if k == "down" else -1
            if mode == "list" and L:
                at = min(max(at + d, 0), len(L) - 1)
                top = min(max(top, at - 15), at)
            elif mode == "commit":
                sel = min(max(sel + d, 0), max(len(files(L[at])) - 1, 0))
            elif mode == "file":
                n, c, _ = files(L[at])[sel]
                scroll = min(max(scroll + d, 0), max(len(text(L[at], n, c)) - 16, 0))
        elif k == "enter":
            if mode == "list" and L:
                mode, sel = "commit", 0
                seen(L[at])
            elif mode == "commit" and files(L[at]):
                mode, scroll = "file", 0
        elif k == "back":
            mode = {"file": "commit"}.get(mode, "list")
    return draw()


# ---- the ferry ----
DAYS = "Mon Tue Wed Thu Fri Sat Sun".split()


def timetable(f):
    trips, no, towns = [], [], []
    for i, x in enumerate(open(f, encoding="utf-8"), 1):
        w = x.split()
        if not w or w[0].startswith("#"):
            continue
        if w[0] == "no":
            no.append((w[1], " ".join(w[2:])))
            continue
        days = set()
        for p in w[4].split(","):
            a, _, b = p.partition("-")
            a, b = DAYS.index(a), DAYS.index(b or a)
            days |= {(a + k) % 7 for k in range((b - a) % 7 + 1)}
        trips.append((w[1], w[2], w[3], days, w[5], w[6]))
        towns += [w[2], w[3]]
    people = {t[0] for t in trips}
    return trips, {d for d, t in no if t not in people}, {(d, t) for d, t in no if t in people}, sorted(set(towns))


def runs(tt, a, b):
    """all trips that leave between a and b: (leaves, arrives, place in the file, name, from, to)"""
    trips, no, single, _ = tt
    out, d = [], a.replace(hour=0, minute=0)
    while d <= b:
        for i, (n, f, t, days, x, y) in enumerate(trips):
            k = d.strftime("%Y-%m-%d")
            if d.weekday() in days and k not in no and (k, n) not in single:
                go = d + timedelta(hours=int(x[:2]), minutes=int(x[3:]))
                come = d + timedelta(hours=int(y[:2]), minutes=int(y[3:]), days=y < x)
                if a <= go <= b:
                    out.append((go, come, i, n, f, t))
        d += timedelta(1)
    return sorted(out)


def spread(tt, src, t0):
    """{school: (when, trips, places in the file, names)}; a trip may end in the minute in which the next one leaves"""
    best = {src: (t0, 0, (), ())}
    rs = runs(tt, t0, t0 + timedelta(60))
    end = t0 + timedelta(60)
    # several labels are needed: a later arrival with fewer trips can win at the next place
    labels = {src: [best[src]]}
    changed = True
    while changed:
        changed = False
        for go, come, i, n, f, t in rs:
            if come > end:
                continue
            c = [l for l in labels.get(f, []) if l[0] <= go]
            for l in c:
                new = (come, l[1] + 1, l[2] + (i,), l[3] + (n,))
                have = labels.setdefault(t, [])
                if t == src or any(h[0] <= new[0] and h[1:3] <= new[1:3] for h in have):
                    continue
                labels[t] = [h for h in have if not (new[0] <= h[0] and new[1:3] <= h[1:3])] + [new]
                changed = True
    return {k: min(v, key=lambda l: l[:3]) for k, v in labels.items()}


def plan(a):
    f = a[0]
    o = dict(zip(a[1::2], a[2::2])) if "--known" not in a else dict(zip([x for x in a[1:] if x != "--known"][0::2], [x for x in a[1:] if x != "--known"][1::2]))
    tt = timetable(f)
    src = o.get("--from")
    if src not in tt[3]:
        raise Fail(f"no {src} in {f}")
    F = lambda t: t.strftime("%Y-%m-%d %H:%M")
    P = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")
    out = []
    if "--at" in o:
        t0 = P(o["--at"])
        sp = spread(tt, src, t0)
        for s in sorted(tt[3], key=lambda s: (s not in sp, sp[s][0] if s in sp else t0, s != src, s)):
            if s not in sp:
                out.append(f"{s:<12}never")
                continue
            x = f"{s:<12}{F(sp[s][0])}" + ("  " + ", ".join(sp[s][3]) if s != src else "")
            if "--known" in a and s != src:
                back = spread(tt, s, sp[s][0]).get(src)
                x += " known " + (F(back[0]) if back else "never")
            out.append(x)
        return out
    t1 = P(o["--by"])
    rs = runs(tt, t1 - timedelta(60), t1)
    late = {src: t1}
    # backwards: the last moment at each place from which t is reached in time
    res = {}
    for t in tt[3]:
        need = {t: t1}
        for go, come, i, n, fr, to in sorted(rs, reverse=True):
            pass
        ch = True
        while ch:
            ch = False
            for go, come, i, n, fr, to in rs:
                if to in need and come <= need[to] and (fr not in need or go > need[fr]):
                    need[fr] = go
                    ch = True
        res[t] = t1 if t == src else need.get(src)
    del late
    for s in sorted(tt[3], key=lambda s: (res[s] is None, -(res[s] - datetime(1970, 1, 1)).total_seconds() if res[s] else 0, s != src, s)):
        if res[s] is None:
            out.append(f"{s:<12}never")
        else:
            out.append(f"{s:<12}{F(res[s])}" + ("  " + ", ".join(spread(tt, src, res[s])[s][3]) if s != src else ""))
    return out + ["", f"{'all':<12}" + ("never" if None in res.values() else F(min(res.values())))]


def main(a):
    if os.path.basename(sys.argv[0]).startswith("git-remote-courier") or a[:1] == ["--remote"]:
        a = a[1:] if a[:1] == ["--remote"] else a
        remote(Stick(a[1] if len(a) > 1 else a[0]))
        return []
    c, a = (a[0], a[1:]) if a else ("", [])

    def opt(name, flag=False):
        if name in a:
            i = a.index(name)
            v = True if flag else a[i + 1]
            del a[i:i + (1 if flag else 2)]
            return v
        return None
    if c == "send":
        to, whole = opt("--to"), opt("--whole", True)
        r = Repo()
        return send(r, Stick(stick_path(a[0])), to and to.split(","), whole)
    if c == "read":
        r = Repo()
        return read(r, Stick(stick_path(a[0])))
    if c == "visit" and ST >= 3:
        r = Repo()
        return visit(r, Stick(stick_path(a[0])))
    if c == "look":
        al, ways = opt("--all", True), opt("--ways", True)
        inside = git("rev-parse", "--git-dir", ok=True).returncode == 0
        r = Repo(named=False) if inside else None
        return look(Stick(stick_path(a[0])), r.name if r else "lessons", (al or not inside) and ST >= 9, ways)
    if c == "open":
        me = opt("--as")
        st, d = Stick(a[0]), a[1]
        st.path, st.dir = os.path.abspath(st.path), os.path.abspath(st.dir)
        if os.path.isdir(d) and os.listdir(d):
            raise Fail(f"{d} is not empty")
        if not NAME.match(me or ""):
            raise Fail("who are you? git config courier.school NAME")
        git("init", "-q", "-b", "main", d)
        os.chdir(d)
        git("config", "courier.school", me)
        r = Repo()
        return read(r, st) + first_main(r)
    if c == "stick" and ST >= 2:
        n, p = a
        if git("config", f"remote.{n}.url", ok=True).returncode:
            git("remote", "add", n, "courier::" + p)
        else:
            git("remote", "set-url", n, "courier::" + p)
        return [f"{n} is courier::{p}"]
    if c == "join" and ST >= 3:
        r = Repo()
        return join(r, *(a or ["main"]))
    if c == "news" and ST >= 4:
        f = opt("--keys")
        sys.stdout.write(screen(Repo(), [x.rstrip("\n") for x in open(f, encoding="utf-8")]))
        return []
    if c == "clean" and ST >= 5:
        return clean(Stick(stick_path(a[0])))
    if c == "seal" and ST >= 6:
        p, e = opt("--password"), opt("--for")
        return seal(Repo(), a[0], first_line(p) if p else None, dict(x.split(" ", 1) for x in open(e, encoding="utf-8").read().splitlines() if x) if e else None)
    if c == "unseal" and ST >= 6:
        p = opt("--password")
        return unseal(Repo(), a[0], first_line(p))
    if c == "publish" and ST >= 6:
        r = Repo()
        if not r.sealed.pop(a[0], None):
            raise Fail("nothing sealed with that name")
        git("update-ref", "-d", "refs/courier/own/sealed/" + a[0])
        r.save()
        return [f"{a[0]} is open for all"]
    if c == "who" and ST >= 7:
        return who(Repo())
    if c == "forget" and ST >= 7:
        r = Repo()
        if a[0] not in r.schools:
            raise Fail(f"no news of {a[0]}")
        forget(r, a[0], r.schools[a[0]].number)
        r.save()
        return [f"{a[0]} is gone"]
    if c == "wash" and ST >= 8:
        return [x for p in a for x in wash(p)]
    if c == "plan" and ST >= 10:
        return plan(a)
    raise Fail("gitcourier send|read|look|open|stick|join|visit|news|clean|seal|unseal|publish|who|forget|wash|plan")


if __name__ == "__main__":
    try:
        for line in main(sys.argv[1:]):
            print(line)
    except Fail as e:
        sys.stdout.flush()
        print(e, file=sys.stderr)
        sys.exit(1)
