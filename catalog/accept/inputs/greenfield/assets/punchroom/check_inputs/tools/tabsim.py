"""a second tabulator for the judges: plain lists instead of a board; writes the board that says the same. Not from the reference."""
import random
HOLE = {c: (z, d) for z, s in (('12', 'ABCDEFGHI'), ('11', 'JKLMNOPQR')) for d, c in enumerate(s, 1)}; HOLE.update({c: ('0', d) for d, c in enumerate('STUVWXYZ', 2)}); HOLE.update({str(d): ('', d) for d in range(10)}); HOLE.update({' ': ('', 0), '}': ('11', 0), '{': ('12', 0), '-': ('11', 0), '&': ('12', 0)})
def digits(card, a, b): return int(''.join(str(HOLE[c][1]) for c in card.ljust(80)[a - 1:b]))
def xin(card, c): return HOLE[card.ljust(80)[c - 1]][0] == '11'
class Plan:
    """show: [(from, to, print)], counters: {n: (level, keep, from, to, x column or None, print of wheel 1)}, minor/major: columns"""
    def __init__(p, show, counters, minor, major, tabulate=False): p.show, p.counters, p.minor, p.major, p.tabulate = show, counters, minor, major, tabulate
    def board(p, r):
        L = [f'card {a}-{b} -> print {q}-{q + b - a}' for a, b, q in p.show]
        for n, (lv, keep, a, b, x, q) in p.counters.items():
            L += [f'card {a}-{b} -> counter {n}.{9 - (b - a + 1)}-8', f'counter {n} at {lv}' + (' keep' if keep else ''), f'total {n}.1-8 -> print {q}-{q + 7}', f'cr {n}.1-2 -> print {q + 9}-{q + 10}']
            if x: L.append(f'x {x} -> minus {n}')
        L += [f'card {c} -> minor {i}' for i, c in enumerate(p.minor, 1)] + [f'card {c} -> major {i}' for i, c in enumerate(p.major, 1)] + (['tabulate'] if p.tabulate else []); r.shuffle(L); return '\n'.join(L) + '\n'
    def run(p, deck):
        """-> list of (line, is total, after card), states after each card: wheels"""
        W = {n: [0] * 8 for n in p.counters}; out = []; st = [{n: '0' * 8 for n in W}]; last = [0]
        def turn(w, t):
            c = 0
            for i in range(7, -1, -1): s = w[i] + t[i] + c; w[i] = s % 10; c = s // 10
            i = 7
            while c and i >= 0: s = w[i] + c; w[i] = s % 10; c = s // 10; i -= 1
        def total(level, k):
            N = [n for n in p.counters if p.counters[n][0] == level]
            if not N: return
            l = [' '] * 140
            for n in N:
                w = W[n]; neg = w[0] == 9; s = ''.join(str(9 - d if neg else d) for d in w).lstrip('0') or '0'; q = p.counters[n][5] - 1; l[q:q + 8] = s.rjust(8)
                if neg: l[q + 9:q + 11] = 'CR'
                if not p.counters[n][1]: W[n] = [0] * 8
            out.append((''.join(l).rstrip(), True, k))
        key = lambda c, cols: [c.ljust(80)[x - 1] for x in cols]
        for k, c in enumerate(deck):
            if k:
                d = deck[k - 1]; big = key(c, p.major) != key(d, p.major)
                if big or key(c, p.minor) != key(d, p.minor): total('minor', k)
                if big: total('major', k)
            for n, (lv, keep, a, b, x, q) in p.counters.items():
                t = [int(y) for y in f'{digits(c, a, b):08}']; turn(W[n], [9 - y for y in t] if x and xin(c, x) else t)
            if not p.tabulate:
                l = [' '] * 140
                for a, b, q in p.show: l[q - 1:q + b - a] = c.ljust(80)[a - 1:b]
                out.append((''.join(l).rstrip(), False, k + 1))
            st.append({n: ''.join(map(str, w)) for n, w in W.items()}); last.append(len(out))
        for lv in ('minor', 'major', 'final'): total(lv, len(deck))
        return out, st, last, {n: ''.join(map(str, w)) for n, w in W.items()}
NAMES = 'ABEL STOVE CO,BAKER & SONS,CASSANO HARDWARE,DELCO ROW CAFE,EASTWOOD FEED,FIVE OAKS PHARMACY,GEM CITY TYPEWRITER,HUFFMAN CYCLE,IRONGATE TOOL,JUNE MARIE HATS,KUHNS BROS,LINDEN LAUNDRY,MIAMI VALLEY PAPER,NORTH MAIN SHOES,OAKWOOD PIANO,PATTERSON PRESS,RIVERSIDE LUMBER,SALEM AVE GROCERY,TROTWOOD SEED,WAYNE GLASS'.split(',')
def deck(r, n, big=False):
    """name 1-20, department 21-23, item 24-28, amount 30-35 with X in 35, 50-57 a large amount with X in 57"""
    o = []; dep = sorted(r.randrange(100, 999) for _ in range(max(2, n // 30)))
    for i in range(n):
        d = dep[i * len(dep) // n]; a = r.choice([r.randrange(0, 999), r.randrange(0, 99999), r.randrange(0, 999999)]); s = f'{a:06}'
        if r.random() < .2: s = s[:5] + '}JKLMNOPQR'[int(s[5])]
        if r.random() < .04: s = '      '
        b = f'{r.randrange(0, 99999999 if r.random() < .5 else 9999):08}' if big else ''
        if big and r.random() < .35: b = b[:7] + '}JKLMNOPQR'[int(b[7])]
        o.append(f'{r.choice(NAMES):20}{d}{r.randrange(100, 99999):05} {s}{"":14}{b}'.rstrip())
    return o
def plan(r, big=False): return Plan([(1, 20, 1), (21, 23, 23), (30, 35, 30)], {1: ('minor', False, 30, 35, 35, 40), 4: ('major', False, 30, 35, 35, 55), **({7: ('minor', True, 50, 57, 57, 70), 9: ('final', False, 50, 57, 57, 85)} if big else {7: ('final', False, 30, 35, None, 70)})}, [21, 22, 23], [21], False)
