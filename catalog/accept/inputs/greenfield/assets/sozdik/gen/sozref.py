"""Reference model of sozdik: follows samples/docs only. Python stdlib. Also usable as a command line (same commands)."""
import sys, os, re, hashlib, random, json, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
VOW = 'аоуыяёюэеөүи'
ABC = 'абвгдеёжзийклмнңоөпрстуүфхцчшщъыьэюя'
BACK = 'аоуыяёю'
def key(w): return [ABC.index(c) if c in ABC else 99 + ord(c) for c in w]
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG', '')

NOUNS = open(os.path.join(HERE, 'nouns.rules'), encoding='utf-8').read()

class Rules:
    def __init__(s): s.sets = {}; s.forms = {}; s.soft = {}; s.write = {}; s.slots = {}; s.order = []; s.errors = []

TOK = re.compile(r'\s+|(->)|([|:=])|(\{[^}\s]*\}?)|("[^"]*"?)|([^\s|:={"#]+)|(#.*)')
def parse(text):
    R = Rules(); tags = []
    for ln, line in enumerate(text.splitlines(), 1):
        toks = []; p = 0
        while p < len(line):
            m = TOK.match(line, p)
            if not m: toks.append((p + 1, line[p])); p += 1; continue
            if m[6] is not None: break
            if m[0].strip(): toks.append((p + 1, m[0]))
            p = m.end()
        if not toks: continue
        end = len(line.split('#')[0].rstrip() if '"' not in line else line.rstrip()) + 1
        err = []
        def bad(col, msg):
            if not err: err.append((ln, col, msg))
        i = 1
        def nxt():
            nonlocal i
            t = toks[i] if i < len(toks) else (end, None); i += 1; return t
        def want(x):
            c, t = nxt()
            if t != x: bad(c, f'expected {x}'); return False
            return True
        def letters(stop):
            """letters and {sets} up to one of stop (or the end); -> [(col, letter)]"""
            nonlocal i
            out = []; n0 = i
            while i < len(toks) and toks[i][1] not in stop:
                c, t = nxt()
                if t.startswith('{'):
                    if not t.endswith('}') or t[1:-1] not in R.sets: bad(c, f'no letters called {t}'); return out
                    out += [(c, x) for x in R.sets[t[1:-1]]]
                elif len(t) == 1 and t.isalpha(): out.append((c, t))
                else: bad(c, f'one letter expected, not {t}'); return out
            if i == n0: bad(toks[i][0] if i < len(toks) else end, 'letters expected')
            return out
        kw = toks[0][1]
        if kw == 'letters':
            c, name = nxt()
            if name is None or not re.fullmatch(r'[a-z]+', name): bad(c, 'a name in small latin letters expected')
            elif name in R.sets: bad(c, f'{name} is already defined')
            if not err and want('='):
                R.sets[name] = [x for _, x in letters(())]
            if name and name not in R.sets: R.sets[name] = []
            if not err and i < len(toks): bad(toks[i][0], 'unexpected')
        elif kw == 'form':
            c, name = nxt()
            if name is None or not re.fullmatch(r'[A-Z]', name): bad(c, 'one capital latin letter expected')
            elif name in R.forms: bad(c, f'{name} is already defined')
            by = None
            if not err and want('by'):
                c, by = nxt()
                if by not in ('vowel', 'letter'): bad(c, 'vowel or letter expected')
            if not err: want(':')
            mp = {}
            while not err:
                ls = letters(('->', '|'))
                if err or not want('->'): break
                c, t = nxt()
                if t is None or len(t) != 1 or not t.isalpha(): bad(c, 'one letter expected'); break
                for cc, l in ls:
                    if l in mp: bad(cc, f'{l} is already decided'); break
                    mp[l] = t
                if i < len(toks): want('|')
                else: break
            if name and re.fullmatch(r'[A-Z]', name) and name not in R.forms: R.forms[name] = (by, mp, ' '.join(t for _, t in toks))
        elif kw == 'soften':
            a = nxt(); ok = a[1] is not None and len(a[1]) == 1 and a[1].isalpha()
            if not ok: bad(a[0], 'one letter expected')
            if not err: want('->')
            if not err:
                b = nxt()
                if b[1] is None or len(b[1]) != 1 or not b[1].isalpha(): bad(b[0], 'one letter expected')
            if not err and want('before'):
                R.soft[a[1]] = (b[1], {x for _, x in letters(())})
        elif kw == 'write':
            two = []
            for _ in range(2):
                a = nxt()
                if err: break
                if a[1] is None or len(a[1]) != 1 or not a[1].isalpha(): bad(a[0], 'one letter expected')
                two.append(a[1])
            if not err and want('->'):
                b = nxt()
                if b[1] is None or len(b[1]) != 1 or not b[1].isalpha(): bad(b[0], 'one letter expected')
                else: R.write[tuple(two)] = b[1]
        elif kw == 'slot':
            c, name = nxt()
            if name is None or not re.fullmatch(r'[A-Z0-9]+', name): bad(c, 'a name in capital latin letters expected')
            elif name in R.slots: bad(c, f'{name} is already defined')
            opts = []
            if not err and want(':'):
                while not err:
                    c, t = nxt()
                    if t == 'none': opts.append(None)
                    elif t is None or not re.fullmatch(r'[A-Z0-9]+', t): bad(c, 'a tag or none expected')
                    else:
                        tag = t; tc = c; c, q = nxt()
                        if q is None or q[0] != '"': bad(c, 'an ending in quotes expected'); break
                        if len(q) < 2 or q[-1] != '"': bad(c, 'the quote is never closed'); break
                        for k, ch in enumerate(q[1:-1]):
                            if re.match('[A-Z]', ch) and ch not in R.forms: bad(c + 1 + k, f'no form called {ch}'); break
                        after = []
                        if not err and i < len(toks) and toks[i][1] == 'after':
                            nxt()
                            if i >= len(toks) or toks[i][1] == '|': bad(toks[i][0] if i < len(toks) else end, 'a tag expected after after')
                            while not err and i < len(toks) and toks[i][1] != '|':
                                c, a = nxt()
                                if a not in tags: bad(c, f'no tag {a} in the slots above')
                                after.append(a)
                        if not err and not after and any(o and o[0] == tag and not o[2] for o in opts): bad(tc, f'{tag} is already in this slot')
                        opts.append((tag, q[1:-1], tuple(after)))
                    if err: break
                    if i < len(toks): want('|')
                    else: break
            if name and re.fullmatch(r'[A-Z0-9]+', name) and name not in R.slots:
                R.slots[name] = opts; tags += [o[0] for o in opts if o]
        elif kw == 'order':
            if R.order: bad(toks[0][0], 'order is already given')
            if len(toks) == 1: bad(end, 'a slot expected')
            for c, t in toks[1:]:
                if t not in R.slots: bad(c, f'no slot {t}')
                R.order.append(t)
        else: bad(toks[0][0], f'unknown word {kw}')
        R.errors += err
    if not R.order and not R.errors: R.errors.append((len(text.splitlines()) + 1, 1, 'no order line'))
    return R

def join(R, stem, ending, hard=False):
    """stem + ending by the letter forms; None when a form has no case for what stands before. hard: root marked !"""
    used = set(); s = stem; first = True; k = 0
    items = re.findall(r'\((.)\)|(.)', ending)
    for opt, ch in items:
        c = opt or ch
        def value(c):
            if c in R.forms and re.match('[A-Z]', c):
                used.add(c); by, mp, _ = R.forms[c]
                if by == 'vowel': v = next((x for x in reversed(s) if x in VOW), None)
                else: v = s[-1]
                return mp.get(v)
            return c
        v = value(c)
        if v is None: return None, used, None
        if opt and (v in VOW) == (s[-1] in VOW): continue
        if first and not hard and s[-1] in R.soft and v in R.soft[s[-1]][1] and BUG != 'nosoft':
            used.add('soft:' + s[-1]); s = s[:-1] + R.soft[s[-1]][0]
        if (s[-1], v) in R.write: s = s[:-1] + R.write[s[-1], v]
        else: s += v
        first = False
    return s, used, None

def paths(R):
    """every way through the slots: list of [(tag, ending)]"""
    res = [[]]
    for sl in R.order:
        new = []
        for p in res:
            last = p[-1][0] if p else None
            tags = []
            for o in R.slots[sl]:
                if o is None: new.append(p); continue
                if o[0] in tags: continue
                tags.append(o[0])
                alts = [x for x in R.slots[sl] if x and x[0] == o[0]]
                pick = next((x for x in alts if last in x[2]), None) or next((x for x in alts if not x[2]), None)
                if pick: new.append(p + [(pick[0], pick[1])])
        res = new
    return res

def forms(R, root, hard, PS=None):
    """[(surface, tags)] of one root"""
    memo = {(): root}; out = []
    for p in PS or paths(R):
        s = root
        for k in range(1, len(p) + 1):
            kk = tuple(p[:k])
            if kk not in memo:
                b = memo[kk[:-1]]
                memo[kk] = join(R, b, kk[-1][1], hard and k == 1)[0] if b is not None else None
            s = memo[kk]
            if s is None: break
        if s is not None: out.append((s, tuple(t for t, _ in p)))
    return out

def read_roots(path):
    out = []
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        w, _, g = l.partition('\t'); hard = w.endswith('!'); out.append((w.rstrip('!'), hard, g.strip()))
    return out

FOLD = str.maketrans('өүң', 'оун')
class Sozdik:
    def __init__(s, roots, R):
        s.R = R; s.PS = paths(R); s.roots = []; seen = set(); s.gloss = {}
        for w, h, g in roots:
            s.gloss.setdefault(w, []).append(g)
            if w not in seen: seen.add(w); s.roots.append((w, h))
        s.by = {}
        for w, h in s.roots: s.by.setdefault(w[:2], []).append((w, h))
        s.memo = {}
    def forms(s, w, h):
        if w not in s.memo: s.memo[w] = forms(s.R, w, h, s.PS)
        return s.memo[w]
    def cands(s, w, f=lambda x: x):
        for r, h in s.roots:
            t = f(r); n = len(t) - 1
            if w[:n] == t[:n] and len(w) >= len(t): yield r, h
    def analyse(s, w, f=lambda x: x):
        w = w.lower(); out = []
        for r, h in s.cands(w, f):
            for x, t in s.forms(r, h):
                if f(x) == w: out.append((r, t))
        return order(set(out))
def order(a): return sorted(a, key=lambda x: (-len(x[0]), len(x[1]), key(x[0]), x[1]))
def show(w, a, word=True): return f"{w}: " + (' | '.join(' '.join([r] + ['+' + t for t in ts]) for r, ts in a) or '?')

# ---- scripts (docs/SCRIPTS.md)
LAT = dict(zip('абвгдежзийклмнңоөпрстуүфхчшыэ', 'a b v g d e c z i j k l m n ꞑ o ɵ p r s t u y f h ç ş ь e'.split()))
LAT.update({'ё': 'jo', 'ю': 'ju', 'я': 'ja', 'ц': 'ts', 'щ': 'şç', 'ъ': '', 'ь': ''})
ARA = dict(zip('абвдежзийлмнңоөпрстуүфхчшыэ', 'ا ب ۋ د ە ج ز ى ي ل م ن ڭ و ۅ پ ر س ت ۇ ۉ ف ح چ ش ى ە'.split()))
ARA.update({'ё': 'يو', 'ю': 'يۇ', 'я': 'يا', 'ц': 'تس', 'щ': 'شچ', 'ъ': '', 'ь': ''})
def to_latin(w): return ''.join(LAT.get(c, c) for c in w)
def to_arabic(w):
    o = ''
    for i, c in enumerate(w):
        if c in 'кг':
            v = next((x for x in w[i + 1:] if x in VOW), None) or next((x for x in reversed(w[:i]) if x in VOW), 'а')
            b = v in BACK and BUG != 'harmony'
            o += ('ق' if b else 'ك') if c == 'к' else ('ع' if b else 'گ')
        else: o += ARA.get(c, c)
    return o
def script(w):
    if re.search('[؀-ۿ]', w): return 'arabic'
    if re.search('[а-щэюяъыёөүң]', w.lower()): return 'cyrillic'
    return 'latin'
def readings(D, w):
    w = w.lower(); sc = script(w)
    if sc == 'latin': w = w.replace('ƶ', 'c')
    if sc == 'cyrillic' or STAGE < 7: return D.analyse(w)
    f = to_arabic if sc == 'arabic' else to_latin
    if sc == 'arabic' and w.startswith('ئ'): w = w[1:]
    ix = D.__dict__.setdefault('ix' + sc, {f(r): 1 for r, h in D.roots}); out = []
    for r, h in D.roots:
        t = f(r)
        if w[:max(1, len(t) - 2)] != t[:max(1, len(t) - 2)]: continue
        for x, tg in D.forms(r, h):
            if f(x) == w: out.append((r, tg))
    return order(set(out))

# ---- texts (docs/TEXTS.md, docs/PAGES.md)
LOOK = dict(zip('aceopxyABCEHKMOPTXY', 'асеорхуАВСЕНКМОРТХУ'))
def tokens(text):
    """[(line, col, word as printed, word repaired)]"""
    text = text.lstrip('﻿') if STAGE >= 8 else text
    L = '[^\\W\\d_]'
    res = []
    lines = text.replace('\r\n', '\n').split('\n')
    if STAGE < 8 or BUG == 'nopages':
        for n, l in enumerate(lines, 1):
            for m in re.finditer(L + '+(?:-' + L + '+)*', l): res.append((n, m.start() + 1, m[0], m[0]))
        return res
    M = '[̀-ͯ]'; W = f'{L}(?:{L}|{M}|­)*'
    carry = None
    for n, l in enumerate(lines, 1):
        for m in re.finditer(f'{W}(?:-{W})*(-|­)?(?=(\\s*)$)?', l):
            w = m[0]; col = m.start() + 1; hy = m[1]; last = l[m.end():].strip() == ''
            if carry and m.start() == len(l) - len(l.lstrip()):
                pn, pc, pw = carry; carry = None
                res.append((pn, pc, pw + w, repair(pw + w))); continue
            if last and (w.endswith('-') or w.endswith('­')) and n < len(lines): carry = (n, col, w[:-1]); continue
            w = w.rstrip('-'); res.append((n, col, w, repair(w)))
    if carry: res.append((carry[0], carry[1], carry[2], repair(carry[2])))
    return res
def repair(w):
    w = unicodedata.normalize('NFC', w.replace('­', '').replace('́', ''))
    if re.search('[а-щэюяъыёөүңА-ЩЭЮЯЪЫЁӨҮҢ]', w): w = ''.join(LOOK.get(c, c) for c in w)
    return w
def read_words(path):
    ws = []
    for l in open(path, encoding='utf-8'):
        l = l.split('\t')[0].strip()
        if l and not l.startswith('#'): ws.append(l)
    return ws
def known(D, w, loose=False):
    parts = [w] if readings(D, w) else w.split('-')
    for p in parts:
        if not (D.analyse(p.lower().translate(FOLD), lambda x: x.translate(FOLD)) if loose else readings(D, p)): return False
    return True

# ---- suggestions (docs/SUGGEST.md)
KB = {('о', 'ө'), ('у', 'ү'), ('н', 'ң')}
def suggest(D, w, kb=True, limit=2, top=5):
    w = w.lower(); n = len(w); cnt = 0; best = {}
    def step(pp, p, pc, c):
        nonlocal cnt
        cnt += 1; r = [p[0] + 1]
        for j in range(1, n + 1):
            x = 0 if w[j - 1] == c or (kb and (w[j - 1], c) in KB) else 1
            v = min(p[j] + 1, r[j - 1] + 1, p[j - 1] + x)
            if pp and j > 1 and w[j - 1] == pc and w[j - 2] == c: v = min(v, pp[j - 2] + 1)
            r.append(v)
        return r
    trie = {}
    for r, h in D.roots:
        t = trie
        for c in r[:-1]: t = t.setdefault(c, {})
        t.setdefault('$', []).append((r, h))
    def walk(t, pre, pp, p):
        for r, h in t.get('$', []):
            sub = {}
            for x, tg in D.forms(r, h):
                q = sub
                for c in x[len(pre):]: q = q.setdefault(c, {})
                q.setdefault('$', []).append((x, len(tg)))
            tail(sub, pre, pp, p)
        for c, u in t.items():
            if c != '$':
                r = step(pp, p, pre[-1:] , c)
                if min(r) <= limit: walk(u, pre + c, p, r)
    def tail(t, pre, pp, p):
        for x, k in t.get('$', []):
            if p[n] <= limit: best[x] = min(best.get(x, (9, 9)), (p[n], k))
        for c, u in t.items():
            if c != '$':
                r = step(pp, p, pre[-1:], c)
                if min(r) <= limit: tail(u, pre + c, p, r)
    walk(trie, '', None, list(range(n + 1)))
    res = sorted(best, key=lambda x: (best[x], key(x)))
    return [(x, best[x][0]) for x in res[:top]], cnt

def rhyme_tail(w):
    v = [i for i, c in enumerate(w) if c in VOW]
    return w[v[-2] if len(v) > 1 else (v[0] if v else 0):]

def load(a, opt):
    rp = opt.get('rules')
    R = parse(open(rp, encoding='utf-8').read() if rp else NOUNS)
    if R.errors:
        for l, c, m in R.errors: print(f'{rp}:{l}:{c}: {m}', file=sys.stderr)
        sys.exit(2)
    roots = read_roots(opt.get('roots', 'roots/nouns.txt'))
    return roots, R

def main(argv):
    opt = {}; pos = []; flags = {'loose', 'stats', 'changes'}; i = 0
    while i < len(argv):
        x = argv[i]
        if x.startswith('--'):
            k = x[2:]
            if k in flags: opt[k] = True
            else:
                i += 1
                if k in opt: opt.setdefault('more_' + k, []).append(argv[i])
                else: opt[k] = argv[i]
        else: pos.append(x)
        i += 1
    if not pos: print('usage: sozdik COMMAND ...'); return 0
    cmd, a = pos[0], pos[1:]
    roots, R = load(a, opt); D = Sozdik(roots, R)
    if cmd == 'analyse':
        Ds = [D] + [Sozdik(*load(a, {'roots': r, 'rules': f})) for r, f in zip(opt.get('more_roots', []), opt.get('more_rules', []))]
        for w in a: print(show(w, order({x for d in Ds for x in readings(d, w)})))
    elif cmd == 'make':
        root = a[0]; tg = tuple(t[1:] for t in a[1:]); h = next((h for r, h in D.roots if r == root), None)
        if h is None: print(f'{root} is not in the dictionary', file=sys.stderr); return 2
        f = [x for x, t in D.forms(root, h) if t == tg]
        if not f: print('no such form', file=sys.stderr); return 2
        print(f[0])
    elif cmd == 'check':
        if opt.get('loose') and STAGE >= 6: print('--loose is gone: see `sozdik suggest`', file=sys.stderr); return 2
        loose = opt.get('loose'); lw = []; aside = 0
        if opt.get('words'):
            for w in read_words(opt['words']):
                if w.startswith('~'):
                    if STAGE < 6: lw.append(w[1:].translate(FOLD))
                    else: aside += 1
                    continue
                D.roots.append((w.rstrip('!'), w.endswith('!')))
        LD = Sozdik([(w, False, '') for w in lw], R) if lw else None
        toks = tokens(open(a[0], encoding='utf-8', newline='').read()); bad = 0
        for l, c, raw, w in toks:
            if known(D, w, loose) or (LD and LD.analyse(w.translate(FOLD).lower(), lambda x: x.translate(FOLD))): continue
            bad += 1; print(f'{l}:{c}: {w}')
        print(f'{len(toks)} words, {bad} unknown')
        if aside: print(f'{aside} loose lines of the word list were left aside', file=sys.stderr)
    elif cmd == 'table':
        rt = a[0]; h = next((h for r, h in D.roots if r == rt), None)
        if h is None: print(f'{rt} is not in the dictionary', file=sys.stderr); return 2
        for x in D.gloss[rt]: print(f'# {rt}: {x}')
        fs = {t: x for x, t in D.forms(rt, h)}
        owners = [None] + list(dict.fromkeys(o[0] for o in R.slots['OWNER'] if o)); cases = [None] + list(dict.fromkeys(o[0] for o in R.slots['CASE'] if o))
        print('\t'.join(['owner', 'case', 'one', 'many']))
        for o in owners:
            for c in cases:
                t = tuple(x for x in (o, c) if x); print('\t'.join([o or '-', c or '-', fs[t], fs[('PL',) + t]]))
    elif cmd == 'suggest':
        for w in a:
            s, n = suggest(D, w, kb=BUG != 'nokb'); print(f'{w}: ' + (' '.join(x for x, _ in s) or '-'))
            if opt.get('stats'): print(f'stats: compared={n}', file=sys.stderr)
    elif cmd == 'words':
        out = []; folds = {}
        for r, h in D.roots: folds.setdefault(r.translate(FOLD), []).append(r)
        for l in open(a[0], encoding='utf-8').read().splitlines():
            if not l.startswith('~'): out.append(l); continue
            w = l[1:].strip(); f = sorted(folds.get(w.translate(FOLD), []), key=key)
            if f: print(f'~{w} -> ' + ' '.join(f)); out += f
            else: print(f'~{w} -> ?'); out.append(f'# ~{w}')
        open(opt['out'], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    elif cmd == 'write':
        for w in a:
            print(w + ': ' + ' | '.join(dict.fromkeys({'latin': to_latin, 'arabic': to_arabic, 'cyrillic': str}[opt['to']](x) for x in surf(D, w))) if surf(D, w) else w + ': ?')
    elif cmd == 'build': return build(D, R, roots, opt)
    elif cmd == 'rhyme':
        t = rhyme_tail(a[0]); print('\n'.join(sorted((r for r, _ in D.roots if r != a[0] and rhyme_tail(r) == t), key=key)))
    elif cmd == 'chain': return chain(D, opt)
    else: print('unknown command', file=sys.stderr); return 2
    return 0
def surf(D, w):
    res = []
    for r, t in readings(D, w):
        h = dict(D.roots)[r]; res += [x for x, tt in D.forms(r, h) if tt == t]
    return sorted(set(res), key=key)

def build(D, R, roots, opt):
    cdir = opt['cache']; out = opt['out']; cp = os.path.join(cdir, 'cache.json')
    old = json.load(open(cp)) if os.path.exists(cp) and BUG != 'nocache' else {}
    new = {}; made = kept = 0; allf = set(); PS = D.PS
    for r, h in D.roots:
        for p in PS:
            # what this form depends on: the root, its mark, the endings on its way and the forms (letters) they use
            pid = r + ('!' if h else '') + '/' + '+'.join(t for t, _ in p)
            fs = sorted({c for _, e in p for c in e if 'A' <= c <= 'Z'})
            dep = hashlib.md5(repr(([e for _, e in p], [sorted(R.forms[c][1].items()) for c in fs], R.soft.get(r[-1]) and (R.soft[r[-1]][0], sorted(R.soft[r[-1]][1])) if p else 0, sorted(R.write.items()) if p and r[-1] in [a for a, _ in R.write] else 0)).encode()).hexdigest()[:10]
            if pid in old and old[pid][0] == dep: new[pid] = old[pid]; kept += 1
            else:
                s = r
                for k, (_, e) in enumerate(p): s = join(R, s, e, h and k == 0)[0] if s is not None else None
                new[pid] = [dep, s]; made += 1
            if new[pid][1]: allf.add(new[pid][1])
    os.makedirs(cdir, exist_ok=True); json.dump(new, open(cp, 'w'))
    txt = '\n'.join(sorted(allf, key=key)) + '\n'
    if opt.get('changes') and os.path.exists(out):
        prev = set(open(out, encoding='utf-8').read().split())
        for x in sorted(prev - allf, key=key): print('-', x)
        for x in sorted(allf - prev, key=key): print('+', x)
    open(out, 'w', encoding='utf-8').write(txt)
    if opt.get('stats'): print(f'stats: made={made} kept={kept}', file=sys.stderr)
    return 0

def chain(D, opt):
    rnd = random.Random(int(opt['seed'])); words = [r for r, _ in D.roots if len(r) > 1 and '-' not in r]; first = {w[0] for w in words}
    def need(w): return next((c for c in reversed(w) if c in first), None)
    used = set(); let = None; strikes = 0
    for l in open(opt['keys'], encoding='utf-8'):
        w = l.strip().lower()
        if not w: continue
        print(f'you: {w}')
        if w == '.': print('bye'); return 0
        why = 'not a word I know' if w not in words else 'already said' if w in used else f'must begin with {let}' if let and w[0] != let else ''
        if why:
            strikes += 1; print(f'no: {why}')
            if strikes == 3: print('I win'); return 0
            continue
        used.add(w); let = need(w)
        c = sorted((x for x in words if x not in used and x[0] == let), key=key)
        if not c: print('you win'); return 0
        m = rnd.choice(c); used.add(m); let = need(m); print(f'me: {m}')
        if BUG == 'chainend': let = m[-1]
    print('bye'); return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
