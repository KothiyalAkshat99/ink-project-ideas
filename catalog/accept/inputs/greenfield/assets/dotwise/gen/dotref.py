"""Reference model of dotwise: follows samples/docs only. Python stdlib. Also usable as a command line."""
import sys, os, re, json, hashlib
STAGE = int(os.environ.get('REF_STAGE') or 10); BUG = os.environ.get('REF_BUG', '')
DIG = dict(zip('1234567890', 'abcdefghij'))
PUN = {',': '1', ';': '2', ':': '3', '.': '4', '!': '6', '?': '8', "'": "'", '’': "'", '‘': ",8", '-': '-', '–': ',-', '—': ',-', '(': '"<', ')': '">', '“': '8', '”': '0',
       '/': '_/', '&': '@&', '@': '@a', '%': '.0', '*': '"9', '…': '444', '=': '"7', '+': '"6', '[': '.<', ']': '.>', '#': '_?', '\\': '_*', '°': '^j'}
MARK = {'ê': '@e', 'ô': '@o', 'š': '@s'}
WORD = dict(zip('but can do every from go have just knowledge like more not people quite rather so that us very will it you as'.split(), 'bcdefghjklmnpqrstuvwxyz'))
WORD.update({'child': '*', 'shall': '%', 'this': '?', 'which': ':', 'out': '\\', 'still': '/', 'and': '&', 'for': '=', 'of': '(', 'the': '!', 'with': ')'})
LOWW = {'be': '2', 'were': '7', 'his': '8', 'was': '0', 'enough': '5', 'in': '9'}
PART = [('and', '&'), ('for', '='), ('the', '!'), ('with', ')'), ('ing', '+'), ('of', '('), ('ch', '*'), ('gh', '<'), ('sh', '%'), ('th', '?'), ('wh', ':'), ('ed', '$'), ('er', ']'), ('ou', '\\'), ('ow', '['), ('st', '/'), ('ar', '>'), ('en', '5'), ('in', '9')]
MID = [('ea', '1'), ('bb', '2'), ('cc', '3'), ('ff', '6'), ('gg', '7')]
START = [('con', '3'), ('dis', '4'), ('be', '2')]
TAILS = {'s', 'd', 't', 'll', 're', 've'}
def isl(c): return c.isalpha()

class Book:
    def __init__(s, contracted=False, parts=(), names=(), tables=None, w=40, h=25):
        s.con = contracted; s.parts = [p for p in parts]; s.names = {n.lower() for n in names}; s.tables = tables or {}; s.w = w; s.h = h; s.bad = []
    # -- one letter run
    def letters(s, w, con, lang):
        """cells of a run of letters, capitals included"""
        low = w.lower(); T = s.tables.get(lang)
        if con and not (w.islower() or w.isupper() or (w[0].isupper() and w[1:].islower())): con = False
        def plain(x, mk=True): return ''.join((T or {}).get('letter', {}).get(c) or MARK.get(c) or c for c in x)
        if w.isupper() and len(w) > 1: return ',,' + (s.body(low, lang) if con else plain(low))
        if con: return (',' if w[0].isupper() else '') + s.body(low, lang)
        out = ''; i = 0
        while i < len(w):
            j = i
            while j < len(w) and w[j].isupper(): j += 1
            if j - i >= 2: out += ',,' + plain(w[i:j].lower()) + (",'" if j < len(w) else ''); i = j
            elif j - i == 1: out += ',' + plain(w[i].lower()); i = j
            else: out += plain(w[i]); i += 1
        return out
    def body(s, low, lang):
        T = s.tables.get(lang)
        if lang != 'en' and not T: return ''.join(MARK.get(c, c) for c in low)
        if low in s.names: return ''.join((T or {}).get('letter', {}).get(c) or MARK.get(c, c) for c in low)
        if T: part, mid, start, parts = T['part'], T['middle'], T['start'], []
        else:
            part, mid, start, parts = PART, MID, START, s.parts
            
        cuts = set()
        for p in parts:
            x = p.replace('.', '')
            if low.startswith(x) and BUG != 'noparts':
                k = 0
                for ch in p:
                    if ch == '.': cuts.add(k)
                    else: k += 1
        out = ''; i = 0; signs = []
        while i < len(low):
            hit = None
            for group, ok in ((start, i == 0), (part, True), (mid, i > 0)):
                if not ok: continue
                for a, b in group:
                    if not low.startswith(a, i) or any(i < c < i + len(a) for c in cuts): continue
                    e = i + len(a)
                    if group is start and e >= len(low): continue
                    if group is mid and e >= len(low): continue
                    if not T and a == 'ing' and i == 0: continue
                    hit = (a, b); break
                if hit: break
            if hit: out += hit[1]; i += len(hit[0]); signs.append(1)
            else: c = low[i]; out += (T or {}).get('letter', {}).get(c) or MARK.get(c, c); i += 1
        if all(c in '1234567890' for c in out): return ''.join(MARK.get(c, c) for c in low)
        return out
    def cells(s, text, lang='en', where=None):
        """cells of a piece of text: {tn: ...} {en: ...} and $...$ understood"""
        ch = []; st = [lang]; i = 0   # [(char, lang) or ('$', cells)]
        while i < len(text):
            m = re.match(r'\{([a-z]{2}): ?', text[i:])
            if m: st.append(m[1]); i += m.end(); continue
            if text[i] == '}' and len(st) > 1: st.pop(); i += 1; continue
            if text[i] == '$' and STAGE >= 5 and '$' in text[i + 1:]:
                j = text.index('$', i + 1); ch.append(('$', math_out(text[i + 1:j]))); i = j + 1; continue
            ch.append((text[i], st[-1])); i += 1
        out = ''; i = 0; n = len(ch)
        C = lambda k: ch[k][0] if 0 <= k < n else ' '
        while i < n:
            c, lg = ch[i]
            if c == '$': out += lg; i += 1; continue
            if c == ' ': out += ' '; i += 1; continue
            if c.isdigit():
                j = i
                while C(j).isdigit() or (C(j) in '.,' and C(j + 1).isdigit()): j += 1
                out += '#' + ''.join(DIG.get(x) or {'.': '4', ',': '1'}[x] for x in (C(k) for k in range(i, j)))
                k = j
                while isl(C(k)): k += 1
                if k > j:
                    w = ''.join(C(x) for x in range(j, k)); out += (';' if w[0] in 'abcdefghij' else '') + s.letters(w, False, lg)
                i = k; continue
            if isl(c):
                j = i
                while j < n and isl(C(j)) and ch[j][1] == lg: j += 1
                w = ''.join(C(x) for x in range(i, j)); low = w.lower(); con = s.con and (lg == 'en' or lg in s.tables)
                if not con: out += s.letters(w, False, lg); i = j; continue
                L, Rr = C(i - 1), C(j); tail = ''
                if Rr in "'’":
                    k = j + 1
                    while isl(C(k)): tail += C(k); k += 1
                alone = not (isl(L) or L.isdigit() or L in "'’") and not (isl(Rr) or Rr.isdigit()) and (not tail or tail.lower() in TAILS)
                case = w.islower() or w.isupper() or (w[0].isupper() and w[1:].islower()); pre = ',,' if w.isupper() and len(w) > 1 else ',' if w[0].isupper() else ''
                T = s.tables.get(lg); WD = dict(T['word']) if T else WORD
                if alone and case and low in WD and low not in s.names: out += pre + WD[low]
                elif not T and alone and case and low in LOWW and L in ' \n' and Rr in ' \n': out += pre + LOWW[low]
                elif alone and len(low) == 1 and (low not in 'aio' if not T else low in WD.values()): out += ';' + pre + low
                else: out += s.letters(w, True, lg)
                i = j; continue
            if c == '"': out += '8' if C(i - 1) in ' (' else '0'
            elif c in PUN: out += PUN[c]
            else:
                out += '=='; s.bad.append(c)
            i += 1
        return out

# ---- maths (docs/MATHS.md)
OPS = {'+': '"6', '−': '"-', '-': '"-', '×': '"8', '÷': '"/', '·': '"4'}
REL = {'=': '"7', '<': '@<', '>': '@>', '≤': '_@<', '≥': '_@>', '≠': '"7@:', '≈': '_9'}
GRK = {'π': '.p', 'θ': '.?', 'α': '.a', 'β': '.b', 'λ': '.l', 'μ': '.m', 'Δ': ',.d', 'Σ': ',.s'}
class MathError(ValueError): pass
def m_parse(t):
    """-> list of nodes"""
    p = 0
    def ws():
        nonlocal p
        while p < len(t) and t[p] == ' ': p += 1
    def seq(end):
        nonlocal p
        out = []
        while True:
            ws()
            if p >= len(t):
                if end: raise MathError(p, f'{end} is missing')
                return out
            if t[p] == end: p += 1; return out
            c = t[p]
            if c in OPS or c in REL: out.append(('op', '−' if c == '-' else c)); p += 1; continue
            a = atom(); ws_p = p
            while p < len(t) and t[p] in '^_/':
                k = t[p]; p += 1; b = atom(); a = ({'^': 'sup', '_': 'sub', '/': 'frac'}[k], a, b)
            out.append(a)
    def atom():
        nonlocal p
        if p >= len(t): raise MathError(p, 'something is missing')
        c = t[p]
        if c.isdigit():
            m = re.match(r'\d+([.,]\d+)*', t[p:]); p += m.end(); return ('num', m[0])
        if c == '√': p += 1; return ('root', atom())
        if c == '{': p += 1; return ('grp', seq('}'))
        if c == '(': p += 1; return ('par', seq(')'))
        if re.match('[A-Za-z]', c) or c in GRK: p += 1; return ('let', c)
        raise MathError(p, f'no sign for {c}')
    return seq(None)
def simple(n): return n[0] in ('num', 'let')
def strip(n):
    while n[0] == 'grp' and len(n[1]) == 1 and n[1][0][0] != 'op': n = n[1][0]
    return n
def m_print(ns):
    out = ''
    def one(n):
        n = strip(n); k = n[0]
        if k in ('num', 'let'): return n[1]
        if k == 'grp': return '{' + m_print(n[1]) + '}'
        if k == 'par': return '(' + m_print(n[1]) + ')'
        if k == 'root': return '√' + part(n[1])
        return part(n[1], k == 'frac' or k != 'frac' and strip(n[1])[0] != 'frac') + {'sup': '^', 'sub': '_', 'frac': '/'}[k] + part(n[2])
    def part(n, left=False):
        n = strip(n); bare = n[0] in ('num', 'let', 'root', 'par', 'grp') or left and n[0] in ('sup', 'sub')
        return one(n) if bare else '{' + one(n) + '}'
    for i, n in enumerate(ns):
        if n[0] == 'op': out += n[1] if i == 0 and n[1] == '−' else (' ' if out and not out.endswith(' ') else '') + n[1] + ' '
        else: out += one(n)
    return out.strip()
def m_cells(ns):
    out = ''
    def g(n):   # inside of a group
        n = strip(n); return m_cells(n[1]) if n[0] == 'grp' else one(n)
    def item(n):
        n = strip(n)
        return one(n) if simple(n) or n[0] in ('root',) else '<' + g(n) + '>'
    def one(n):
        n = strip(n); k = n[0]
        if k == 'num': return '#' + ''.join(DIG.get(c) or {'.': '4', ',': '1'}[c] for c in n[1])
        if k == 'let': return GRK.get(n[1]) or (',' if n[1].isupper() else '') + n[1].lower()
        if k == 'grp': return '<' + m_cells(n[1]) + '>'
        if k == 'par': return '"<' + m_cells(n[1]) + '">'
        if k == 'root': return '%' + g(n[1]) + '+'
        if k == 'sup': return one(n[1]) + '9' + item(n[2])
        if k == 'sub': return one(n[1]) + '5' + item(n[2])
        a, b = strip(n[1]), strip(n[2])
        if a[0] == b[0] == 'num' and all(x.isdigit() for x in a[1] + b[1]): return one(a) + '/' + one(b)[1:]
        return '(' + g(a) + './' + g(b) + ')'
    for n in ns:
        c = OPS.get(n[1]) if n[0] == 'op' and n[1] in OPS else ' ' + REL[n[1]] + ' ' if n[0] == 'op' else one(n)
        if BUG != 'noletter' and re.search(r'#[a-j14/]+$', out) and c[0] in 'abcdefghij': out += ';'
        out += c
    return out.strip()
def math_out(t):
    c = m_cells(m_parse(t)); return ";;;" + c + ";'" if ' ' in c else ';;' + c
def m_read(c):
    """cells (without the marks around) -> nodes"""
    p = 0; RO = {v: k for k, v in {**OPS, '-': '"-'}.items()}; RO['"-'] = '−'; RR = {v: k for k, v in REL.items()}; RG = {v: k for k, v in GRK.items()}; RD = {v: k for k, v in DIG.items()}
    def seq(end):
        nonlocal p
        out = []
        while True:
            if p >= len(c):
                if end: raise MathError(p, 'not closed')
                return out
            if end and c.startswith(end, p): p += len(end); return out
            if c[p] == ' ': p += 1; continue
            q = next((x for x in sorted(RR, key=len, reverse=True) if c.startswith(x, p) and (p == 0 or c[p - 1] == ' ')), None)
            if q: out.append(('op', RR[q])); p += len(q); continue
            q = next((x for x in RO if c.startswith(x, p)), None)
            if q: out.append(('op', RO[q])); p += 2; continue
            if c[p] == ';': p += 1; continue
            if c[p] in '95': k = 'sup' if c[p] == '9' else 'sub'; p += 1; b = item(); out[-1] = (k, out[-1], b); continue
            out.append(item())
    def wrap(x): return x[0] if len(x) == 1 and x[0][0] != 'op' else ('grp', x)
    def item():
        nonlocal p
        x = c[p]
        if x == '#':
            m = re.match(r'#([a-j]+(?:[14][a-j]+)*)(?:/([a-j]+))?', c[p:]); p += m.end(); d = lambda s: ''.join(RD.get(y) or {'4': '.', '1': ','}[y] for y in s)
            return ('num', d(m[1])) if not m[2] else ('frac', ('num', d(m[1])), ('num', d(m[2])))
        g = next((y for y in sorted(RG, key=len, reverse=True) if c.startswith(y, p)), None)
        if g: p += len(g); return ('let', RG[g])
        if x == ',': p += 2; return ('let', c[p - 1].upper())
        if x.isalpha(): p += 1; return ('let', x)
        if c.startswith('"<', p): p += 2; return ('par', seq('">'))
        if x == '<': p += 1; return wrap(seq('>'))
        if x == '%': p += 1; return ('root', wrap(seq('+')))
        if x == '(': p += 1; a = wrap(seq('./')); b = wrap(seq(')')); return ('frac', a, b)
        raise MathError(p, f'what is {x} in {c}')
    return seq(None)
def norm_math(t): return m_print(m_parse(t))

# ---- print files and layout (docs/PAGES.md)
def blocks(text):
    """[(kind, text)] kinds: h1 h2 p item break"""
    out = []; cur = []; lang = 'en'
    def flush():
        if cur: out.append(('p', ' '.join(cur))); cur.clear()
    for l in text.split('\n'):
        l = ' '.join(l.split())
        if not l: flush()
        elif l.startswith('@lang ') and not out and not cur: lang = l[6:].strip()
        elif l == '---': flush(); out.append(('break', ''))
        elif l.startswith('# '): flush(); out.append(('h1', l[2:]))
        elif l.startswith('## '): flush(); out.append(('h2', l[3:]))
        elif l.startswith('* '): flush(); out.append(('item', l[2:]))
        elif out and not cur and out[-1][0] == 'item' and prev: out[-1] = ('item', out[-1][1] + ' ' + l); prev = l; continue
        else: cur.append(l)
        prev = l
    flush(); return out, lang
def wrap(cells, w, first, rest):
    lines = []; cur = ' ' * first; empty = True
    for x in cells.split():
        if not empty and len(cur) + 1 + len(x) <= w: cur += ' ' + x; continue
        if not empty: lines.append(cur); cur = ' ' * rest; empty = True
        while len(cur) + len(x) > w:
            k = w - len(cur) - 1; cur += x[:k] + '"'; x = x[k:]
            lines.append(cur); cur = ' ' * rest
        cur += x; empty = False
    if not empty: lines.append(cur)
    return lines
def num(n): return '#' + ''.join(DIG[c] for c in str(n))
def lay(B, kind, text, lang):
    c = B.cells(text, lang); w = B.w
    if kind == 'h1': return [' ' * ((w - len(l)) // 2) + l for l in wrap(c, w - 6, 0, 0)]
    if kind == 'h2': return wrap(c, w, 4, 4)
    if kind == 'item': return wrap(c, w, 0, 2)
    return wrap(c, w, 2, 0)
def paginate(B, laid):
    """laid: [(kind, lines)] -> (pages (lists of text lines), page number of every block)"""
    H = B.h - 1; pages = [[]]; at = []
    for i, (k, ls) in enumerate(laid):
        pg = pages[-1]
        if k == 'break':
            if pg: pages.append([])
            at.append(len(pages)); continue
        need = []
        if k in ('h1', 'h2') and pg and pg[-1] != '': need.append('')
        need += ls
        if k == 'h1': need.append('')
        if k in ('h1', 'h2'):
            j = i; tot = list(need)
            while j + 1 < len(laid) and laid[j + 1][0] in ('h1', 'h2'):   # headings that follow each other stay together
                j += 1; tot += ([''] if tot[-1] != '' else []) + laid[j][1] + ([''] if laid[j][0] == 'h1' else [])
            nxt = laid[j + 1] if j + 1 < len(laid) and laid[j + 1][0] != 'break' else None
            if pg and len(pg) + len(tot) + (1 if nxt else 0) > H and BUG != 'widow' and not (i and laid[i - 1][0] in ('h1', 'h2')): pages.append([]); pg = pages[-1]; need = need[1:] if need[0] == '' else need
        first = None
        for l in need:
            if len(pg) == H: pages.append([]); pg = pages[-1]
            if l == '' and not pg: continue
            pg.append(l)
            if l and first is None: first = len(pages)
        at.append(first)
    if pages and not pages[-1] and len(pages) > 1: pages.pop()
    return pages, at
REFR = re.compile(r'\[\[see ([^\]]+)\]\]')
def compose(B, bl, lang, contents=False, laycache=None, count=None):
    heads = [i for i, (k, _) in enumerate(bl) if k in ('h1', 'h2')]
    want = {bl[i][1]: 1 for i in heads}; first = 1
    def L(k, t):
        key = hashlib.sha1(repr((k, t, lang, B.con, B.w, B.h, sorted(B.names), B.parts)).encode()).hexdigest()
        if laycache is not None and key in laycache: return laycache[key]
        if count is not None: count[0] += 1
        r = lay(B, k, t, lang)
        if laycache is not None: laycache[key] = r
        return r
    for _ in range(10):
        sub = lambda t: REFR.sub(lambda m: f'page {want[m[1]]}' if m[1] in want else m[0], t) if STAGE >= 4 else t
        laid = [(k, L(k, sub(t)) if k != 'break' else []) for k, t in bl]
        pages, at = paginate(B, laid); front = []
        if contents:
            ls = [' ' * ((B.w - 8) // 2) + 'contents', '']
            for i in heads:
                ind = 0 if bl[i][0] == 'h1' else 2; t = [x.strip() for x in wrap(B.cells(bl[i][1], lang), B.w - 8 - ind, 0, 4)]
                for x in t[:-1]: ls.append(' ' * (ind if x is t[0] else ind + 4) + x)
                n = num(at[i] + first - 1 if BUG != 'front' else at[i]); s = ' ' * (ind if len(t) == 1 else ind + 4) + t[-1]; gap = B.w - len(s) - len(n)
                ls.append(s + (' ' + '"' * (gap - 2) + ' ' if gap >= 4 else ' ' * gap) + n)
            front = [ls[j:j + B.h - 1] for j in range(0, len(ls), B.h - 1)]
        new = {bl[i][1]: at[i] + len(front) for i in reversed(heads)}
        if new == want and first == len(front) + 1: break
        want, first = new, len(front) + 1
    return front + pages
def brf(B, pages):
    o = ''
    for n, p in enumerate(pages, 1):
        ls = [l.rstrip() for l in p] + [''] * (B.h - 1 - len(p)) + [num(n).rjust(B.w)]; o += ''.join(l + '\n' for l in ls) + '\f'
    return o
def dots(s):
    T = " a1b'k2l@cif/msp\"e3h9o6r^djg>ntq,*5<-u8v.%[$+x!&;:4\\0z7(_?w]#y)="
    return ''.join(chr(0x2800 + T.index(c)) if c in T else c for c in s)

# ---- reading braille back (docs/READING.md)
RP = {'1': ',', '2': ';', '3': ':', '4': '.', '6': '!', "'": '’', '-': '-'}
def read_word(x, old=False):
    """one word of cells, uncontracted -> print"""
    out = ''; i = 0; caps = 0; RD = {v: k for k, v in DIG.items()}; first = True
    RM = {'@e': 'ê', '@o': 'ô', '@s': 'š', '@&': '&', '@a': '@', '.0': '%', '"9': '*', '"7': '=', '"6': '+', '_/': '/', '"<': '(', '">': ')', ',-': '–'}
    while i < len(x):
        two = x[i:i + 2]
        if x[i] == '#':
            i += 1; m = re.match(r'(?:[a-j]+(?:[14](?=[a-j]))?)+', x[i:]); out += ''.join(RD.get(c) or {'4': '.', '1': ','}[c] for c in m[0]); i += m.end()
            if x[i:i + 1] == ';': i += 1
            first = False; continue
        if x.startswith('444', i): out += '…'; i += 3; continue
        if old and two == '--': out += '–'; i += 2; continue
        if two in RM and not (old and two in ('"<', '">', ',-')):
            ch = RM[two]; out += ch.upper() if caps else ch; caps = 0 if caps == 1 else caps; i += 2; first = first and ch == '('; continue
        if two == ",'": caps = 0; i += 2; continue
        if two == ',,': caps = 2; i += 2; continue
        if x[i] == ',' and not old: caps = 1; i += 1; continue
        c = x[i]
        if c.isalpha(): out += c.upper() if caps else c; caps = 0 if caps == 1 else caps; first = False
        else:
            caps = 0
            if c == '8': out += '“' if first else '?'
            elif c == '0': out += '”'
            elif old and c == '7': out += '(' if first else ')'
            elif c in RP: out += RP[c]
            else: out += '?'
        i += 1
    return out
def read_brf(text, old=False, tn=False):
    """pages -> print text with blocks"""
    ps = [p.split('\n') for p in text.split('\f') if p.strip()]; lines = []
    for p in ps:
        if p and p[-1] == '': p = p[:-1]
        p = p[1:] if old else p[:-1]
        while p and not p[-1].strip(): p = p[:-1]
        if p and p[0].strip() and not p[0].startswith(' ') : pass
        lines += p + ['\v']
    out = []
    w = 32 if old else 40
    i = 0
    L = [l for l in lines]
    while i < len(L):
        l = L[i]
        if l in ('', '\v'): i += 1; continue
        ind = len(l) - len(l.lstrip(' ')); body = l.strip()
        kind = 'p' if ind == 2 else 'h2' if ind == 4 and _blank(L, i - 1) and _second(L, i) else 'h1' if ind >= 3 else 'cont'
        if kind == 'h1':
            while i + 1 < len(L) and L[i + 1] not in ('', '\v') and L[i + 1].startswith('   '): i += 1; body += ' ' + L[i].strip()
            out.append(['h1', body])
        elif kind == 'cont' and out and out[-1][0] == 'p' and not (i and L[i - 1] == ''): out[-1][1] += ' ' + body
        elif kind == 'h2':
            while i + 1 < len(L) and L[i + 1].startswith('    ') and L[i + 1].strip(): i += 1; body += ' ' + L[i].strip()
            out.append(['h2', body])
        else: out.append(['p', body])
        i += 1
    res = []
    for k, b in out: res.append({'h1': '# ', 'h2': '## ', 'p': ''}[k] + ' '.join(read_words(b, old)))
    return '\n\n'.join(res) + '\n'
def _second(L, i):
    while i < len(L) and L[i].startswith('   '): i += 1
    return not (i < len(L) and L[i] == '')
def _blank(L, i): return i < 0 or L[i] in ('', '\v')
def read_words(b, old):
    """a paragraph of cells -> list of print words"""
    mm = []   # maths is lifted out first: placeholder letters from a private range stand for it
    k = 0
    while not old and ';;' in b[k:]:
        k = b.index(';;', k)
        if b.startswith(';;;', k): e = b.index(";'", k + 3); c = b[k + 3:e]; e += 2
        else:
            e = b.find(' ', k); e = len(b) if e < 0 else e; c = b[k + 2:e]
            while True:
                if c.endswith('">') and c.count('">') > c.count('"<'): c = c[:-2]
                elif c[-1] in "12346780'" : c = c[:-1]
                else: break
            e = k + 2 + len(c)
        mm.append('$' + m_print(m_read(c)) + '$'); b = b[:k] + chr(0x4e00 + len(mm) - 1) + b[e:]; k += 1
    out = []
    for t in b.split(' '):
        if old:
            for a, wd in (('96', 'into'), ('6', 'to'), ('0', 'by')):
                if t.startswith(a) and len(t) > len(a) and t[len(a)] not in '1234678': out.append(wd); t = t[len(a):]; break
        out.append(re.sub('[\u4e00-\u9fff]', lambda m: mm[ord(m[0]) - 0x4e00], read_word(t, old)))
    return out

# ---- text from strangers (docs/STRANGERS.md)
import unicodedata
DROP = '​‌‍⁠﻿­️︎‎‏'
SPACE = '    \t'
SAME = {'‑': '-', '‐': '-', '−': '-', '„': '“', '«': '“', '»': '”', '′': '’', '`': '’'}
def tame(text, report, own=''):
    """what a stranger's text means to us; report gets (line, col, char)"""
    res = []
    for n, l in enumerate(text.replace('\r\n', '\n').split('\n'), 1):
        parts = re.split(r'(\$[^$]*\$)', l); o = ''; col = 0
        if re.match(r'\s*[•▪‣◦]\s*', l): m = re.match(r'\s*[•▪‣◦]\s*', l); o = '* '; col = m.end(); parts = re.split(r'(\$[^$]*\$)', l[col:])
        for q in parts:
            if q.startswith('$') and len(q) > 1: o += q; col += len(q); continue
            for c in q:
                col += 1
                if c in DROP: continue
                if c in SPACE: o += ' '; continue
                c2 = SAME.get(c, c)
                if c2.isalpha() and not (c2.lower() in 'abcdefghijklmnopqrstuvwxyz' or c2.lower() in MARK or c2.lower() in own):
                    b = unicodedata.normalize('NFD', c2)[0]
                    if b.lower() in 'abcdefghijklmnopqrstuvwxyz': report.append((n, col, c)); o += b; continue
                    report.append((n, col, c)); o += ''; continue
                if not (c2.isalpha() or c2.isdigit() and c2 in DIG or c2 in PUN or c2 in ' "[]{}\'' or c2 in MARK): report.append((n, col, c)); o += ''; continue
                o += c2
        res.append(o)
    return '\n'.join(res)

def tables(path):
    T = {'letter': {}, 'word': [], 'part': [], 'start': [], 'middle': []}
    lang = None
    for l in open(path, encoding='utf-8'):
        f = l.split()
        if not f or l.startswith('# '): continue
        if f[0] == 'lang': lang = f[1]
        elif f[0] == 'letter': T['letter'][f[1]] = f[2]
        else: T[f[0]].append((f[1], f[2]))
    return lang, T

def book(opt, root):
    p = lambda f: [l.split('#')[0].strip() for l in open(os.path.join(root, 'tables', f), encoding='utf-8') if l.split('#')[0].strip()]
    tb = dict(tables(x) for x in opt.get('table', []))
    return Book(bool(opt.get('contracted')), p('parts.txt'), p('names.txt'), tb, int(opt.get('cells', 40)), int(opt.get('lines', 25)))
def ranges(ns):
    out = []
    for n in ns:
        if out and out[-1][1] == n - 1: out[-1][1] = n
        else: out.append([n, n])
    return ', '.join(str(a) if a == b else f'{a}-{b}' for a, b in out)

def capitals(t, names):
    out = []; start = True; n = 0
    for w in t.split(' '):
        m = re.match(r'([“(‘]*)(.*?)([”).,;:!?’…]*)$', w); core = m[2]; base = core.lower()
        if base in names: core = names[base]; n += 1
        elif start and core[:1].isalpha(): core = core[0].upper() + core[1:]
        start = bool(re.search(r'[.!?…]', m[3])) ; out.append(m[1] + core + m[3])
    return ' '.join(out), n

def main(argv):
    opt = {}; pos = []; flags = {'contracted', 'dots', 'contents', 'stats'}; i = 0
    while i < len(argv):
        x = argv[i]
        if x.startswith('--'):
            k = x[2:]
            if k in flags: opt[k] = True
            else:
                i += 1
                if k == 'table': opt.setdefault(k, []).append(argv[i])
                else: opt[k] = argv[i]
        else: pos.append(x)
        i += 1
    if not pos: print('usage: dotwise COMMAND ...'); return 0
    cmd, a = pos[0], pos[1:]; root = os.environ.get('DOT_ROOT') or os.getcwd(); B = book(opt, root)
    if cmd in ('braille', 'emboss'):
        rep = []; t = open(a[0], encoding='utf-8', newline='').read(); t = tame(t, rep, ''.join(c for x in B.tables.values() for c in x['letter'])) if STAGE >= 8 and BUG != 'wild' else t
        for l, c, ch in rep: print(f'{a[0]}:{l}:{c}: no sign for {ch} (U+{ord(ch):04X})', file=sys.stderr)
        bl, lang = blocks(t)
    if cmd == 'braille':
        ls = [l for k, x in bl if k != 'break' for l in lay(B, k, x, lang)]
        print('\n'.join(dots(l) if opt.get('dots') else l for l in ls))
    elif cmd == 'emboss':
        cache = None; cnt = [0]; old = None
        if opt.get('work'):
            os.makedirs(opt['work'], exist_ok=True); cp = os.path.join(opt['work'], 'state.json'); st = json.load(open(cp)) if os.path.exists(cp) else {}
            cache = st.get('lay', {}) if BUG != 'nowork' else {}; old = st.get('pages')
        pages = compose(B, bl, lang, opt.get('contents'), cache, cnt); txt = brf(B, pages); open(opt['out'], 'w', encoding='utf-8').write(txt)
        if opt.get('work'):
            now = txt.split('\f')[:-1]; json.dump({'lay': cache, 'pages': now}, open(cp, 'w'))
            ch = [n for n, p in enumerate(now, 1) if old is None or n > len(old) or old[n - 1] != p]; print('emboss again: ' + (ranges(ch) or 'nothing'))
            if old and len(old) > len(now): print('take away: ' + ranges(range(len(now) + 1, len(old) + 1)))
        if opt.get('stats'): print(f'stats: blocks={cnt[0]}', file=sys.stderr)
    elif cmd == 'read':
        if opt.get('code') == 'old' and STAGE >= 9: print('the old code is gone: use `dotwise library`', file=sys.stderr); return 2
        sys.stdout.write(read_brf(open(a[0], encoding='utf-8').read(), opt.get('code') == 'old'))
    elif cmd == 'library':
        names = {n.lower(): n for n in (l.split('#')[0].strip() for l in open(os.path.join(root, 'tables', 'names.txt'), encoding='utf-8')) if n}; R = []; tot = [0, 0, 0]
        os.makedirs(opt['out'], exist_ok=True)
        for f in sorted(os.listdir(a[0])):
            p = os.path.join(a[0], f); raw = open(p, encoding='utf-8').read(); o = os.path.join(opt['out'], f)
            if not f.endswith('.brf'): R.append(f'{f}: left alone, not braille'); tot[2] += 1; continue
            if not re.match(r' *#[a-j]+\n', raw): open(o, 'w', encoding='utf-8').write(raw); R.append(f'{f}: new code already, copied'); tot[1] += 1; continue
            bad = sorted({(n, c) for n, pg in enumerate(raw.split('\f')[:-1], 1) for c in pg if not c.isspace() and c not in "abcdefghijklmnopqrstuvwxyz#12346780'-9,"})
            joined = sum(1 for w in raw.split() if re.match(r'(96|6|0)[a-z#]', w)); t = read_brf(raw, True); bs = t.rstrip('\n').split('\n\n'); nn = 0; res = []
            for b in bs:
                m = re.match(r'(#+ )?(.*)', b, re.S); x, k = capitals(m[2], names); nn += k; res.append((m[1] or '') + x)
            if BUG == 'nojoin': joined = 0
            t = '\n\n'.join(res) + '\n'; bl, lang = blocks(t); pages = compose(B, bl, lang); open(o, 'w', encoding='utf-8').write(brf(B, pages)); open(o[:-4] + '.txt', 'w', encoding='utf-8').write(t)
            R.append(f"{f}: {raw.count(chr(12))} pages old, {len(pages)} new; {joined} words taken apart; {nn} names"); tot[0] += 1
            R += [f'  page {n}: unknown sign {c}' for n, c in bad]
        R.append(f'{tot[0]} converted, {tot[1]} copied, {tot[2]} left alone'); open(opt['report'], 'w', encoding='utf-8').write('\n'.join(R) + '\n')
    elif cmd == 'draw':
        open(opt['out'], 'w', encoding='utf-8').write(draw(B, open(a[0], encoding='utf-8').read()))
    else: print('unknown command', file=sys.stderr); return 2
    return 0

import math
def draw(B, text):
    W = H = 0; pts = set(); labels = []
    def seg(x1, y1, x2, y2):
        n = max(abs(x2 - x1), abs(y2 - y1)) or 1
        for k in range(n + 1): pts.add((round(x1 + (x2 - x1) * k / n), round(y1 + (y2 - y1) * k / n)))
    for l in text.splitlines():
        f = l.split()
        if not f or f[0].startswith('#'): continue
        if f[0] == 'size': W, H = int(f[1]), int(f[2]); continue
        if f[0] == 'label': labels.append((int(f[1]), int(f[2]), B.cells(' '.join(f[3:])))); continue
        v = [int(x) for x in f[1:]]
        if f[0] == 'line': seg(*v)
        elif f[0] == 'box': x, y, w, h = v; seg(x, y, x + w, y); seg(x, y + h, x + w, y + h); seg(x, y, x, y + h); seg(x + w, y, x + w, y + h)
        elif f[0] == 'circle':
            for k in range(720): pts.add((round(v[0] + v[2] * math.cos(k * math.pi / 360)), round(v[1] + v[2] * math.sin(k * math.pi / 360))))
    T = " a1b'k2l@cif/msp\"e3h9o6r^djg>ntq,*5<-u8v.%[$+x!&;:4\\0z7(_?w]#y)="
    g = [[0] * W for _ in range(H)]
    for x, y in pts:
        if 0 <= x < 2 * W and 0 <= y < 3 * H: g[y // 3][x // 2] |= 1 << (y % 3 + 3 * (x % 2))
    rows = [[T[c] for c in r] for r in g]
    for c, r, s in labels:
        for k, ch in enumerate(' ' + s + ' '):
            if 0 <= c - 1 + k < W and BUG != 'label': rows[r][c - 1 + k] = ch
    return ''.join(''.join(r).rstrip() + '\n' for r in rows) + '\f'

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
