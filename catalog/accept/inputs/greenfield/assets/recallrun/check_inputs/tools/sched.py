"""the plan, worked out a second time for the judges (study days, once a day, undo, what is built on what); and a person who forgets, for logs"""
import random, math, datetime as dt, collections
E = dt.datetime(1970, 1, 1); D4 = 4 * 3600
def moment(s):
    t = int((dt.datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S') - E).total_seconds())
    if s.endswith('Z'): return t, None
    o = (int(s[-5:-3]) * 60 + int(s[-2:])) * (60 if s[-6] == '+' else -60); return t - o, o
def stamp(t, o=None): return (E + dt.timedelta(seconds=t + (o or 0))).strftime('%Y-%m-%dT%H:%M:%S') + ('Z' if o is None else f'{"+" if o >= 0 else "-"}{abs(o) // 3600:02}:{abs(o) // 60 % 60:02}')
def date(d): return (E + dt.timedelta(days=d)).strftime('%Y-%m-%d')
def night(t, o, where=()):
    if o is None:
        o = 23400
        for a, b in sorted(where):
            if a <= t: o = b
    return (t + o - D4) // 86400
def needs_of(decks):
    import os; N = collections.OrderedDict()
    for f in sorted(os.listdir(decks)):
        for l in open(f'{decks}/{f}', encoding='utf-8'):
            if l.startswith('card '): k = l[5:].strip(); N[k] = []
            elif l.startswith('needs '): N[k] = [x.strip() for x in l[6:].split(',')]
    return N
def plan(lines, names, o, where=(), N=None):
    """lines of a log -> what `plan` prints, offset o"""
    R = []; dead = []; P = {}
    for l in set(lines):
        w = l.split(); t, f = moment(w[0]); dev, num = w[1].rsplit('-', 1)
        if w[2] == 'undo': dead.append((t, dev, int(num), l, w[3]))
        else: R.append((t, dev, int(num), l, f, w[2], w[3]))
    R.sort(); gone = set()
    for t, _, _, _, name in sorted(dead):
        c = [r for r in R if f'{r[1]}-{r[2]}' == name and r[0] <= t and r[3] not in gone]
        if c: gone.add(c[-1][3])
    up = collections.defaultdict(list)
    for k, v in (N or {}).items():
        for x in v: up[x].append(k)
    for t, _, _, l, f, c, a in R:
        if l in gone or c not in names: continue
        d = night(t, f, where); p = P.setdefault(c, [0, None, None, 0, 0, None]); i = p[0]
        if a != 'again' and p[5] == d: continue
        p[3] += 1
        if a == 'again':
            p[0] = 0; p[1] = None; p[2] = t + 600; p[4] += 1; p[5] = None
            if i:
                seen = {c}; ring = [c]; k = 0
                while ring:
                    k += 2; ring = [y for x in ring for y in up[x] if y not in seen and not seen.add(y)]
                    for y in ring:
                        if y in P and P[y][1] is not None: P[y][1] = min(P[y][1], d + k)
            continue
        n = {'hard': max(1, i * 6 // 5), 'good': {0: 1, 1: 3}.get(i, i * 5 // 2), 'easy': 4 if not i else i * 7 // 2}[a]; p[0] = min(n, 365); p[1] = d + p[0]; p[2] = None; p[5] = d
    return ''.join(f'{c}  interval {P[c][0]}  due {date(P[c][1]) if P[c][2] is None else stamp(P[c][2], o)}  answers {P[c][3]}  again {P[c][4]}\n' for c in names if c in P)
def person(seed, cards, nights, per_night, t0, o=23400, again_rate=None):
    """a log: [(moment, card, answer, seconds, chance)], by nights. Each card has its own hardness, strength grows with each success and breaks with a lapse."""
    r = random.Random(seed); hard = {c: r.gauss(0, 1) for c in cards}; S = {}; last = {}; due = {}; iv = {}; out = []; fresh = list(cards); base = (t0 + o - D4) // 86400
    for n in range(nights):
        if r.random() < .12: continue
        day = base + n; t = day * 86400 + D4 - o + 15 * 3600 + r.randrange(7200); todo = sorted((c for c in due if due[c] <= day), key=lambda c: due[c]); r.shuffle(todo); todo = todo[:per_night]
        while fresh and len(todo) < per_night and sum(c not in S for c in todo) < 8: todo.append(fresh.pop(0))
        for c in todo:
            e = day - last[c] if c in last else 0; p = .55 if c not in S else .985 * math.exp(-.22 * (e / S[c]) ** .8); ok = r.random() < p; t += r.randrange(4, 30)
            if ok: a = 'hard' if r.random() < .15 + .1 * (p < .7) else 'good'; S[c] = min(900, (S[c] if c in S else 2.5 * math.exp(-1.1 * hard[c])) * (1 + 1.6 * math.exp(-1.2 * hard[c]) * (1.15 - p if e else .05) * 3)); 
            else: a = 'again'; S[c] = max(.4, S.get(c, 1) * .45)
            i = iv.get(c, 0); iv[c] = 0 if not ok else max(1, i * 6 // 5) if a == 'hard' else {0: 1, 1: 3}.get(i, min(365, i * 5 // 2)); due[c] = day + max(1, iv[c]); last[c] = day; out.append((t, c, a, r.randrange(2, 20), p))
    return out
def log(P, dev, o=23400, start=1): return [f'{stamp(t, o)} {dev}-{start + i} {c} {a} {s}' for i, (t, c, a, s, _) in enumerate(P)]
