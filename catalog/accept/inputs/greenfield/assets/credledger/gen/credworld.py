"""Builders for the Quillfern mirrors: repositories with branches, merges, tags, forks and planted (synthetic)
credentials. Every secret body contains FAKE/Fake so nobody mistakes it for a live key."""
import datetime as dt
import random
from zoneinfo import ZoneInfo

import credgit as G

TOR = ZoneInfo("America/Toronto")
B62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
FIRST = ["Aisha", "Daniel", "Mei", "Omar", "Priya", "Tomasz", "Lucia", "Kwame", "Hannah", "Arjun", "Sofia", "Marc",
         "Leila", "Jonah", "Nadia", "Ravi", "Chloe", "Emeka", "Ines", "Samir", "Grace", "Viktor", "Yuki", "Ben"]
LAST = ["Okafor", "Tremblay", "Chen", "Haddad", "Novak", "Singh", "Roy", "Mensah", "Gagnon", "Patel", "Kowalski",
        "Lavoie", "Ahmed", "Fraser", "Nguyen", "Pelletier", "Osei", "Morin", "Bianchi", "Kaur", "Leblanc", "Ito"]


def ts(y, mo, d, h=10, mi=0):
    return int(dt.datetime(y, mo, d, h, mi, tzinfo=TOR).timestamp())


def tzs(t):
    off = dt.datetime.fromtimestamp(t, TOR).utcoffset()
    m = int(off.total_seconds() // 60)
    return ("-" if m < 0 else "+") + "%02d%02d" % (abs(m) // 60, abs(m) % 60)


class Secrets:
    def __init__(self, seed):
        self.r = random.Random(seed)

    def body(self, n):
        return "FAKE" + "".join(self.r.choice(B62) for _ in range(n - 4))

    def pgw_live(self):
        return "pgw_live_" + self.body(28)

    def pgw_test(self):
        return "pgw_test_" + self.body(28)

    def hook(self):
        return "qhs_" + self.body(40)

    def svc(self):
        return "qsvc." + self.body(16) + "." + "".join(self.r.choice(B62 + "_-") for _ in range(32))

    def dbpw(self):
        return "FakePw-" + "".join(self.r.choice(B62) for _ in range(13))


class People:
    def __init__(self, seed):
        r = random.Random(seed)
        names = set()
        while len(names) < 30:
            names.add((r.choice(FIRST), r.choice(LAST)))
        self.list = [(f"{a} {b}", f"{a.lower()}.{b.lower()}@quillfern.example") for a, b in sorted(names)]

    def __getitem__(self, i):
        n, e = self.list[i % len(self.list)]
        return f"{n} <{e}>"


class RB:
    """A repository built commit by commit. Branch state: (files dict, tip oid)."""

    def __init__(self, store, name, people, base=None):
        self.s, self.name, self.p = store, name, people
        self.br = {}
        self.fork_point = {}
        self.tags = {}
        self.extra_refs = {}
        self.garbage = []        # commits kept in the pack but not reachable
        if base is not None:
            for b, (files, tip) in base.br.items():
                self.br[b] = (dict(files), tip)
            self.tags = dict(base.tags)
            self.garbage = list(base.garbage)

    def commit(self, branch, changes, who, t, msg, author_t=None, parents=None):
        files, tip = self.br.get(branch, ({}, None))
        files = dict(files)
        for p, v in changes.items():
            if v is None:
                files.pop(p, None)
            elif isinstance(v, tuple):
                files[p] = v
            else:
                files[p] = ("100644", v.encode() if isinstance(v, str) else v)
        tree = self.s.tree_from_files(files)
        pars = parents if parents is not None else ([tip] if tip else [])
        a = self.p[who]
        c = self.s.commit(tree, pars, a, a, author_t or t, t, tzs(t), msg)
        self.br[branch] = (files, c)
        return c

    def branch(self, new, frm="main"):
        files, tip = self.br[frm]
        self.br[new] = (dict(files), tip)
        self.fork_point[new] = dict(files)

    def merge(self, into, frm, who, t, msg=None):
        files, tip = self.br[into]
        sf, stip = self.br[frm]
        base = self.fork_point.get(frm, {})
        out = dict(files)
        for p in set(sf) | set(base):
            if sf.get(p) != base.get(p):
                if p in sf:
                    out[p] = sf[p]
                else:
                    out.pop(p, None)
        tree = self.s.tree_from_files(out)
        a = self.p[who]
        c = self.s.commit(tree, [tip, stip], a, a, t, t, tzs(t), msg or f"Merge branch '{frm}'")
        self.br[into] = (out, c)
        return c

    def drop_branch(self, b, keep_as_garbage=True):
        files, tip = self.br.pop(b)
        if keep_as_garbage:
            self.garbage.append(tip)

    def tag(self, name, who, t, branch="main"):
        o = self.s.tag(self.br[branch][1], name, self.p[who], t, tzs(t), f"release {name}")
        self.tags[name] = o

    def refs(self):
        r = {f"refs/heads/{b}": tip for b, (f, tip) in self.br.items()}
        r.update({f"refs/tags/{n}": o for n, o in self.tags.items()})
        r.update(self.extra_refs)
        return r

    def objects(self):
        """oids the repository's pack holds: everything reachable plus the garbage commits' objects."""
        tips = list(self.refs().values()) + self.garbage
        return G.reachable(self.s, tips)


# ------------------------------------------------------------------ text
WORDS = ("account settlement ledger batch merchant payout refund dispute retry queue webhook signature token vault "
         "rotate secret config deploy region cluster replica schema migration audit report reconcile currency cad "
         "usd fee interchange acquirer issuer terminal device session customer consent notice privacy record").split()


def prose(r, n):
    out = []
    for _ in range(n):
        out.append(" ".join(r.choice(WORDS) for _ in range(r.randint(5, 12))).capitalize() + ".")
    return "\n".join(out) + "\n"


def code(r, n, lang="py"):
    out = []
    for i in range(n):
        a, b = r.choice(WORDS), r.choice(WORDS)
        if lang == "py":
            out.append(r.choice([f"def {a}_{b}(x):", f"    return {a}_{i} + {b}_{i}", f"{a.upper()}_{b.upper()} = {i}",
                                 f"# {a} {b} handling", f"import {a}_{b}"]))
        elif lang == "ts":
            out.append(r.choice([f"export function {a}{b.capitalize()}(x: number) {{", f"  return x + {i};", "}",
                                 f"// {a} {b}", f"const {a}{i} = '{b}';"]))
        else:
            out.append(r.choice([f'resource "{a}_{b}" "{a}{i}" {{', f'  name = "{b}-{i}"', "}", f"# {a} {b}"]))
    return "\n".join(out) + "\n"


def envfile(r, extra=()):
    lines = [f"{a.upper()}_{b.upper()}={r.randint(1, 999)}" for a, b in
             ((r.choice(WORDS), r.choice(WORDS)) for _ in range(r.randint(4, 8)))]
    for pos, ln in extra:
        lines.insert(min(pos, len(lines)), ln)
    return "\n".join(lines) + "\n"
