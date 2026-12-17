#!/usr/bin/env python3
"""Reference magpie in Python (standard library): makes truth/ and shows that every check can be met. Never shown to anyone who builds the product.
REF_LETTERS=0: before session 3 (words compared as written). REF_RECENT=1: before session 7 (`recent` exists). BAD=<name>: one deliberate mistake."""
import bisect, hashlib, os, re, struct, sys
from fractions import Fraction
BAD = os.environ.get("BAD", ""); KEYS = os.environ.get("REF_LETTERS") != "0"; RECENT = os.environ.get("REF_RECENT") == "1"
class Err(Exception):
    def __init__(s, m, rc=2): super().__init__(m); s.rc = rc
SIGNS = "՛՜՞"; WORD = re.compile(r"[^\W_" + SIGNS + r"](?:[" + SIGNS + r"]*[^\W_])*")
ARM = dict(zip("աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆ", "a b g d e z e _ t zh i l kh ts k h dz gh ch m y n sh o ch p j r s v t r ts v p k o f".split())); ARM["ը"] = ""; ARM["և"] = "ev"
RUS = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya".split())); RUS["ъ"] = RUS["ь"] = ""
LAT = dict(zip("éèêöü", "eeeou")); ONE = {**ARM, **RUS, **LAT}
STEP3 = [("dzh", "j"), ("dj", "j"), ("zh", "j"), ("j", "j"), ("shch", "s"), ("sh", "s"), ("tch", "c"), ("ch", "c"), ("dz", "z"), ("ts", "z"), ("tz", "z"), ("kh", "h"), ("x", "h"), ("gh", "g"), ("ph", "p"), ("th", "t"), ("ck", "k"), ("q", "k"), ("w", "v"), ("ye", "e"), ("yi", "i"), ("ie", "e"), ("oo", "u"), ("ou", "u"), ("y", "i")]
MEMO = {}
def small(w): return re.sub("[" + SIGNS + "]", "", w).lower().replace("եւ", "և")
def key(w):
    k = MEMO.get(w)
    if k is None: k = MEMO[w] = makekey(w)
    return k
def makekey(w):
    w = small(w)
    if not KEYS: return w
    s = "".join(ONE.get(c, c) for c in w.replace("ու", "u")); o = []; i = 0
    while i < len(s):
        for a, b in STEP3:
            if s.startswith(a, i): o.append(b); i += len(a); break
        else: o.append(s[i]); i += 1
    s = re.sub(r"(.)\1+", r"\1", "".join(o)); return s or w
def words(t): return [(m.group(), m.start()) for m in WORD.finditer(t)]
AB = "ԱաԲբԳգԴդԵեԶզԷէԸըԹթԺժԻիԼլԽխԾծԿկՀհՁձՂղՃճՄմՅյՆնՇշՈոՉչՊպՋջՌռՍսՎվՏտՐրՑցՒւՓփՔքՕօՖֆ"
A8 = {0xA2: "և", 0xA3: "։", 0xA4: ")", 0xA5: "(", 0xA6: "»", 0xA7: "«", 0xA8: "—", 0xA9: ".", 0xAA: "՝", 0xAB: ",", 0xAC: "-", 0xAD: "֊", 0xAE: "…", 0xAF: "՜", 0xB0: "՛", 0xB1: "՞", 0xFE: "՚", **{0xB2 + i: c for i, c in enumerate(AB)}}
def decode(b, enc):
    if b.startswith(b"\xef\xbb\xbf"): b = b[3:]
    t = "".join(chr(x) if x < 128 else A8.get(x, "?") for x in b) if enc == "armscii-8" else b.decode({"koi8-r": "koi8-r", "windows-1251": "cp1251"}.get(enc, "utf-8"), "replace").replace("�", "?")
    return t.replace("\r\n", "\n")
def parse(t, path):
    h, sep, body = t.partition("\n\n"); d = {}
    L = h.split("\n")
    if sep and all(re.match(r"(title|date|source):", l) for l in L) or not sep and all(re.match(r"(title|date|source):", l) for l in L if l):
        for l in L:
            if l: k, v = l.split(":", 1); d[k] = v.strip()
    else: body = t
    return {"path": path, "title": d.get("title", os.path.basename(path)[:-4]), "date": d.get("date", "0000-00-00"), "source": d.get("source", ""), "text": body}
def scan(root):
    out = {}; tr = 0
    for a, ds, fs in os.walk(root):
        ds.sort()
        for f in sorted(fs):
            if f.endswith(".txt") and f != "letters.txt":
                p = os.path.join(a, f); e = "utf-8"; d = a
                while True:
                    if os.path.exists(d + "/letters.txt"): e = open(d + "/letters.txt").read().strip(); break
                    if os.path.abspath(d) == os.path.abspath(root): break
                    d = os.path.dirname(d)
                out[os.path.relpath(p, root)] = (open(p, "rb").read(), e)
    return out
# ---- the store, written with a counted hook before every change
STEP = [0]; STOP = int(os.environ.get("MAGPIE_STOP_AT", "0"))
def hook():
    STEP[0] += 1
    if STEP[0] == STOP: os._exit(75)
def write(p, b, n=65536):
    hook(); f = open(p, "wb", buffering=0)
    for i in range(0, len(b), n): hook(); f.write(b[i:i + n])
    f.close()
def rename(a, b): hook(); os.rename(a, b)
def delete(p): hook(); os.remove(p)
def vi(n):
    o = bytearray()
    while n > 127: o.append(n & 127 | 128); n >>= 7
    o.append(n); return bytes(o)
def vd(b, i):
    n = s = 0
    while True:
        c = b[i]; i += 1; n |= (c & 127) << s; s += 7
        if c < 128: return n, i
PIECES = ("docs", "post", "words", "top", "text")
def build(D):   # list of notes, sorted by path -> the five files
    P = {}
    for i, d in enumerate(D):
        c = {}
        for w, _ in words(d["title"]): k = key(w); c[k] = c.get(k, 0) + 5
        for w, _ in words(d["text"]): k = key(w); c[k] = c.get(k, 0) + 1
        for k, v in c.items(): P.setdefault(k.encode(), []).append((i, v))
    post = bytearray(); W = bytearray(); top = bytearray()
    for j, k in enumerate(sorted(P)):
        L = P[k]; start = len(post); B = []
        for x in range(0, len(L), 128):
            b = bytearray(); last = 0
            for i, v in L[x:x + 128]: b += vi(i - last) + vi(v); last = i
            B.append((L[x][0], L[min(x + 127, len(L) - 1)][0], bytes(b)))
        o = 0; post += struct.pack("<I", len(B))
        for a, z, b in B: post += struct.pack("<III", a, z, o); o += len(b)
        for _, _, b in B: post += b
        if j % 64 == 0: top += vi(len(k)) + k + struct.pack("<I", len(W))
        W += vi(len(k)) + k + struct.pack("<III", start, len(post) - start, len(L))
    recs = []; text = bytearray()
    for d in D:
        t = d["text"].encode(); recs.append("\0".join([d["path"], d["date"], d["title"], d["source"], d["stamp"]]).encode() + struct.pack("<II", len(text), len(t))); text += t
    o = 4 + 4 * (len(recs) + 1); docs = struct.pack("<I", len(recs))
    for r in recs + [b""]: docs += struct.pack("<I", o); o += len(r)
    return {"docs": docs + b"".join(recs), "post": bytes(post), "words": bytes(W), "top": bytes(top), "text": bytes(text)}
def commit(st, D):
    old = gen(st); n = int(old) + 1 if old else 1
    for f in sorted(os.listdir(st)):   # what an earlier stop left behind
        if f.startswith("g") and f.split(".")[0] != f"g{old}" or f.endswith(".new"): delete(f"{st}/{f}")
    B = build(D)
    if BAD == "inplace" and old: n = int(old)
    for k in PIECES: write(f"{st}/g{n}.{k}", B[k])
    write(f"{st}/current.new", str(n).encode()); rename(f"{st}/current.new", f"{st}/current")
    if old and BAD not in ("keepold", "inplace"):
        for k in PIECES: delete(f"{st}/g{old}.{k}")
def gen(st):
    try: return open(st + "/current").read()
    except OSError: return ""
def sha(n): return hashlib.sha256(("source: " + n).encode()).hexdigest()
class Store:
    read = 0
    def __init__(s, st):
        s.st = st; s.name = os.path.basename(os.path.normpath(st)); s.g = gen(st); s.fh = {}; Store.read += len(s.g); s.memo = {}
        if not s.g: raise Err(f"there is no store in {st}, run `magpie index` first", 3)
        s.n = struct.unpack("<I", s.r("docs", 0, 4))[0]; s.all = None
    def r(s, f, o, n):
        if f not in s.fh: s.fh[f] = open(f"{s.st}/g{s.g}.{f}", "rb", buffering=0)
        if BAD == "readall" and f in ("words", "post") and f not in s.memo: s.memo[f] = s.fh[f].read(); Store.read += len(s.memo[f])
        s.fh[f].seek(o); b = s.fh[f].read(n); Store.read += len(b); return b
    def size(s, f): return os.path.getsize(f"{s.st}/g{s.g}.{f}")
    def doc(s, i, rec=None):
        if rec is None: a, b = struct.unpack("<II", s.r("docs", 4 + 4 * i, 8)); rec = s.r("docs", a, b - a)
        o, n = struct.unpack("<II", rec[-8:]); p, d, t, so, stamp = rec[:-8].decode().split("\0"); return {"path": p, "date": d, "title": t, "source": so, "stamp": stamp, "at": (o, n), "i": i}
    def docs(s, ids):
        if len(ids) < 100: return [s.doc(i) for i in ids]
        if s.all is None: b = s.r("docs", 0, s.size("docs")); O = struct.unpack(f"<{s.n + 1}I", b[4:8 + 4 * s.n]); s.all = [s.doc(i, b[O[i]:O[i + 1]]) for i in range(s.n)]
        return [s.all[i] for i in ids]
    def text(s, d): return s.r("text", *d["at"]).decode()
    def range(s, k, longer):   # [(post offset, length, df)]
        k = k.encode()
        if "top" not in s.memo:
            b = s.r("top", 0, s.size("top")); i = 0; T = []; O = []
            while i < len(b): n, i = vd(b, i); T.append(b[i:i + n]); O.append(struct.unpack("<I", b[i + n:i + n + 4])[0]); i += n + 4
            s.memo["top"] = T, O + [s.size("words")]
        T, O = s.memo["top"]; j = max(0, bisect.bisect_left(T, k) - 1); out = []
        while j < len(T) and (T[j] <= k or T[j].startswith(k)):
            b = s.r("words", O[j], O[j + 1] - O[j]); i = 0; j += 1
            while i < len(b):
                n, i = vd(b, i); w = b[i:i + n]; i += n; e = struct.unpack("<III", b[i:i + 12]); i += 12
                if w == k or longer and w.startswith(k): out.append(e)
        return out
    def post(s, e, only=None):   # {doc: points}, only=sorted list of docs wanted
        o, n, df = e; out = {}
        def block(b, i, end):
            last = 0
            while i < end: a, i = vd(b, i); v, i = vd(b, i); last += a; out[last] = v
        if n < 4000 or only is None:
            b = s.r("post", o, n); m = struct.unpack("<I", b[:4])[0]; H = [struct.unpack("<III", b[4 + 12 * i:16 + 12 * i]) for i in range(m)]; q = 4 + 12 * m
            for i in range(m): block(b, q + H[i][2], q + H[i + 1][2] if i + 1 < m else n)
        else:
            m = struct.unpack("<I", s.r("post", o, 4))[0]; b = s.r("post", o + 4, 12 * m); H = [struct.unpack("<III", b[12 * i:12 + 12 * i]) for i in range(m)]; q = 4 + 12 * m; A = [h[0] for h in H]
            for i in sorted({bisect.bisect_right(A, d) - 1 for d in only}):
                if i >= 0 and any(H[i][0] <= d <= H[i][1] for d in only): z = q + H[i + 1][2] if i + 1 < m else n; c = s.r("post", o + q + H[i][2], z - q - H[i][2]); block(c, 0, len(c))
        return out
def term(w): return key(w), len(small(w)) >= 4
def query(q):
    Q = {"w": [], "p": [], "nw": [], "np": [], "d": [], "from": [], "in": []}; i = 0
    while i < len(q):
        if q[i].isspace(): i += 1; continue
        neg = q[i] == "-" and i + 1 < len(q) and not q[i + 1].isspace(); i += neg; f = ""
        for p in ("from:", "in:"):
            if not neg and q.startswith(p, i): f = p[:-1]; i += len(p)
        quoted = i < len(q) and q[i] == '"'
        if quoted: j = q.find('"', i + 1); j = len(q) if j < 0 else j; t = q[i + 1:j]; i = j + 1
        else:
            j = i
            while j < len(q) and not q[j].isspace() and q[j] != '"': j += 1
            t = q[i:j]; i = j
        W = [w for w, _ in words(t)]; m = re.fullmatch(r"(\d{4}(?:-\d\d(?:-\d\d)?)?)\.\.(\d{4}(?:-\d\d(?:-\d\d)?)?)", t)
        if f == "in": Q["in"].append(t)
        elif f == "from": Q["from"] += [term(w) for w in W]
        elif m and not quoted and not neg: Q["d"].append((m[1], m[2] + "~"))
        elif quoted: Q["np" if neg else "p"].append([key(w) for w in W]) if W else None
        else: Q["nw" if neg else "w"] += [term(w) for w in W]
    if not any(Q[k] for k in ("w", "p", "d", "from", "in")): raise Err("say what you are looking for, not only what not" if Q["nw"] or Q["np"] else "nothing to look for")
    return Q
def phrase(ks, t): K = [key(w) for w, _ in words(t)]; return sum(K[i:i + len(ks)] == ks for i in range(len(K) - len(ks) + 1))
def fits(t, k): return k == t[0] or t[1] and k.startswith(t[0])
def find(s, Q):   # [(points, doc)]
    T = [(s.range(*w), 1) for w in Q["w"]]
    for p in Q["p"]: T += [(s.range(k, False), 0) for k in p]
    T.sort(key=lambda x: sum(e[2] for e in x[0])); C = None
    for es, cnt in T:
        only = sorted(C) if C is not None and len(C) < 400 else None; N = {}
        small_ = [e for e in es if e[1] < 4000]; lo = min((e[0] for e in small_), default=0); hi = max((e[0] + e[1] for e in small_), default=0)
        for e in es:
            for d, v in s.post(e, only).items():
                if C is None or d in C: N[d] = N.get(d, 0) + v
        C = {d: (C[d] if C is not None else 0) + v * cnt for d, v in N.items()}
        if not C: return []
    if C is None: C = dict.fromkeys(range(s.n), 0)
    for w in Q["nw"]:
        for e in s.range(*w):
            for d in s.post(e, sorted(C) if len(C) < 400 else None): C.pop(d, None)
    R = []
    for d in s.docs(sorted(C)):
        if any(not a <= d["date"] <= b for a, b in Q["d"]) or any(not d["path"].startswith(x) for x in Q["in"]): continue
        if Q["from"]:
            K = [key(w) for w, _ in words(d["source"])]
            if not all(any(fits(t, k) for k in K) for t in Q["from"]): continue
        pts = C[d["i"]]
        if Q["p"] or Q["np"]:
            t = s.text(d); z = [phrase(p, t) + 5 * phrase(p, d["title"]) for p in Q["p"]]
            if not all(z) or any(phrase(p, t) or phrase(p, d["title"]) for p in Q["np"]): continue
            pts += sum(z)
        R.append((pts, d))
    return R
def neg(d): return tuple(-ord(c) for c in d)
def order(R): return sorted(R, key=lambda r: (-r[0], neg(r[1]["date"]), r[1]["path"].encode()))
def fmt(R, lim, name=False): return [f"{p}  {d['date']}  {d['store'] + ':' if name else ''}{d['path']}  {d['title']}" for p, d in R[:lim]] + [f"{min(lim, len(R))} of {len(R)} notes"]
def load(st):
    try: s = Store(st)
    except Err: return {}
    return {d["path"]: {**d, "text": s.text(d)} for d in s.docs(range(s.n))} if s.n else {}
def forgotten(st):
    try: return set(open(st + "/forgotten").read().split())
    except OSError: return set()
def tidy(st):
    if not RECENT and os.path.exists(st + "/recent") and BAD != "keeprecent": delete(st + "/recent")
def index(root, st):
    os.makedirs(st, exist_ok=True); old = load(st); F = scan(root); no = forgotten(st); D = []; c = {"new": 0, "changed": 0, "same": 0}; tr = 0; tidy(st)
    for p in sorted(F, key=str.encode):
        b, e = F[p]; stamp = hashlib.sha1(e.encode() + b).hexdigest()
        if p in old and old[p]["stamp"] == stamp: c["same"] += 1; D.append(old[p]); continue
        d = parse(decode(b, e), p); d["stamp"] = stamp
        if sha(d["source"]) in no: continue
        tr += e != "utf-8"; c["changed" if p in old else "new"] += 1; D.append(d)
    gone = len(set(old) - {d["path"] for d in D})
    if c["new"] or c["changed"] or gone or not gen(st): commit(st, D)
    else:
        for f in os.listdir(st):
            if f.startswith("g") and f.split(".")[0] != f"g{gen(st)}" or f.endswith(".new"): delete(f"{st}/{f}")
    if tr: sys.stderr.write(f"translated: {tr}\n")
    sys.stderr.write(f"new: {c['new']}, changed: {c['changed']}, gone: {gone}, same: {c['same']}\n")
def wrap(t, w=78):
    o = []; l = ""
    for x in t.split():
        while True:
            if not l: l = x[:w]; x = x[w:]
            elif len(l) + 1 + len(x) <= w: l += " " + x; x = ""
            else: o.append(l); l = ""; continue
            if not x: break
            o.append(l); l = ""
    return o + [l] if l else o
def browse(s, keys):
    q = ""; sel = 0; topl = 0; view = None; S = []
    def res():
        if not q.strip(): return [(0, d) for d in s.docs(range(s.n))]
        try: return find(s, query(q))
        except Err: return []
    def screen():
        if view is not None: d, L, o = view; return [f"{d['path']}  {len(L)} lines"] + L[o:o + 19]
        o = ["> " + q + (f"  {len(R)} notes" if q else "")]; o = ["> " + q + f"  {len(R)} notes"] if q else ["> "]
        o.append("")
        if not R: return o
        for i in range(10): o.append((("* " if topl + i == sel else "  ") + f"{R[topl + i][1]['date']}  {R[topl + i][1]['title']}")[:78] if topl + i < len(R) else "")
        d = R[sel][1]; o += ["", f"from: {d['source'] or '-'}  {d['path']}"]; t = s.text(d); at = 0
        if q.strip():
            Q = query(q); W = words(t); K = [key(w) for w, _ in W]; hit = [W[i][1] for i, k in enumerate(K) if any(fits(x, k) for x in Q["w"])] + [W[i][1] for p in Q["p"] for i in range(len(K)) if K[i:i + len(p)] == p]
            at = min(hit, default=0)
        return o + wrap(t[at:])[:6]
    def emit(): L = [l.rstrip() for l in screen()]; S.extend(L + [""] * (20 - len(L)) + ["=" * 78])
    R = order(res()); emit()
    for k in keys:
        a, _, b = k.partition(" ")
        if a in ("type", "rub", "clear") and view is None: q = q + b if a == "type" else q[:-1] if a == "rub" else ""; sel = topl = 0; R = order(res())
        elif a == "down":
            if view: view = (view[0], view[1], min(view[2] + 1, max(0, len(view[1]) - 19)))
            elif sel + 1 < len(R): sel += 1; topl = max(topl, sel - 9)
        elif a == "up":
            if view: view = (view[0], view[1], max(view[2] - 1, 0))
            elif sel: sel -= 1; topl = min(topl, sel)
        elif a == "enter" and view is None and R: d = R[sel][1]; view = (d, [x for l in s.text(d).rstrip("\n").split("\n") for x in (wrap(l) or [""])], 0)
        elif a == "back": view = None
        emit()
        if a == "quit": break
    return "\n".join(S) + "\n"
def like(s, path, lim):
    D = s.docs(range(s.n)); X = [x for x in D if x["path"] == path]
    if not X: raise Err(f"no note {path}")
    x = X[0]; S = {d["i"]: {key(w) for w, _ in words(d["title"]) + words(s.text(d))} for d in D}; n = {}
    for ks in S.values():
        for k in ks: n[k] = n.get(k, 0) + 1
    R = []
    for d in D:
        if d is x or d["source"] and d["source"] == x["source"] and BAD != "samesource": continue
        v = sum((Fraction(1, n[k]) for k in S[x["i"]] & S[d["i"]] if 2 * n[k] <= s.n), Fraction(0))
        if v: R.append((f"{float(v):.3f}", v, d))
        z = abs(v * 1000 - int(v * 1000) - Fraction(1, 2))
        if 0 < z < Fraction(1, 10 ** 6) or v and z == 0: NEAR.append((path, d["path"], float(v)))
    R.sort(key=lambda r: (-float(r[0]), neg(r[2]["date"]), r[2]["path"].encode())); return [f"{f}  {d['date']}  {d['path']}  {d['title']}" for f, _, d in R[:lim]]
NEAR = []
def main(a):
    pos = []; o = {"store": []}; i = 0
    while i < len(a):
        if a[i] == "--stats": o["stats"] = 1
        elif a[i] == "--store": o["store"].append(a[i + 1]); i += 1
        elif a[i].startswith("--") and a[i] != "--help": o[a[i][2:]] = a[i + 1]; i += 1
        else: pos.append(a[i])
        i += 1
    c = pos[0] if pos else "--help"; st = o["store"][0] if o["store"] else "store"; lim = int(o.get("limit", 0))
    if c == "index": index(pos[1], st)
    elif c == "find":
        Q = query(pos[1]); multi = len(o["store"]) > 1; SS = []; miss = 0; no = set(); seen = set(); R = []
        for x in o["store"] or ["store"]:
            try: SS.append(Store(x)); no |= forgotten(x) if multi else set()
            except Err:
                if not multi: raise
                sys.stderr.write(f"not there: {os.path.basename(os.path.normpath(x))}\n"); miss = 3
        for k, s in enumerate(SS):
            for p, d in order(find(s, Q)):
                if multi:
                    if d["source"] and sha(d["source"]) in no and BAD != "perstore": continue
                    h = hashlib.sha1("\0".join([d["title"], d["date"], s.text(d)]).encode()).digest()
                    if any(h == y[0] and y[1] != k for y in seen): continue
                    seen.add((h, k)); d["store"] = s.name
                R.append((p, d, k))
        R.sort(key=lambda r: (-r[0], neg(r[1]["date"]), r[2], r[1]["path"].encode())); R = [r[:2] for r in R]; out = fmt(R, lim or 10, multi); print("\n".join(out))
        if RECENT:
            L = [x for x in (open(st + "/recent", encoding="utf-8").read().split("\x01") if os.path.exists(st + "/recent") else []) if x and x.split("\n")[0].rsplit("  ", 1)[0] != pos[1]]
            write(st + "/recent.new", "\x01".join([f"{pos[1]}  {len(R)} notes\n" + "".join(f"    {l}\n" for l in out[:-1][:3])] + L[:19]).encode()); rename(st + "/recent.new", st + "/recent")
        if "stats" in o: sys.stderr.write(f"stats: read={Store.read}\n")
        return miss
    elif c == "recent":
        if not RECENT: raise Err("`recent` is gone: it kept lines of notes where nobody looked")
        print((open(st + "/recent", encoding="utf-8").read() if os.path.exists(st + "/recent") else "").replace("\x01", ""), end="")
    elif c == "browse":
        t = browse(Store(st), [l for l in open(o["keys"], encoding="utf-8").read().split("\n") if l]); open(o["dump"], "w", encoding="utf-8").write(t)
    elif c == "like": print("\n".join(like(Store(st), pos[1], lim or 5)))
    elif c in ("forget", "remember"):
        n = o["source"].strip(); D = load(st); no = forgotten(st); tidy(st); h = sha(n)
        if c == "forget" and h not in no:
            txt = "".join(x + "\n" for x in sorted(no | {h if BAD != "nameinlist" else n}))
            if BAD != "comeback": write(st + "/forgotten.new", txt.encode()); rename(st + "/forgotten.new", st + "/forgotten")
        if c == "remember" and h in no: write(st + "/forgotten.new", "".join(x + "\n" for x in sorted(no - {h})).encode()); rename(st + "/forgotten.new", st + "/forgotten")
        if c == "forget":
            K = [d for d in D.values() if d["source"].strip() != n]; commit(st, sorted(K, key=lambda d: d["path"].encode())); print(f"forgotten: {len(D) - len(K)} notes")
    else: print("magpie index|find|browse|like|forget|remember")
    return 0
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Err as e: sys.stderr.write(f"magpie: {e}\n"); sys.exit(e.rc)
