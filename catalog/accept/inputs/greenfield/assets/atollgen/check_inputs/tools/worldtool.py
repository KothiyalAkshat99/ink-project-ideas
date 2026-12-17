"""Reads what `atoll` writes and tests the rules of Kalea's pages (standard library). Prints `ok` or the first things that are wrong.
 home MAP | rivers MAP [least] | rain MAP | world MAP | inside BIG SMALL.. | same A B | different A B | islands MAP CSV
 history DIR MAP [big] | story DIR DIR | names DIR NAMESDIR | namesany DIR | oldnames CSV DIR
 handout MAP CAMPAIGN OUT | seen MAP CAMPAIGN OUT | atlas ATLAS HISTORYDIR|- MAP.. | gens OLD NEW NOW CAMPAIGN | reefs MAP yes|no | route MAP OUT X Y X Y [foot]
 pick MAP|DIR WHAT          for the adapter: cells, islands and places to try things with"""
import sys, re, os, csv, heapq

D = {'1': (-1, 1), '2': (0, 1), '3': (1, 1), '4': (-1, 0), '6': (1, 0), '7': (-1, -1), '8': (0, -1), '9': (1, -1)}
N8 = list(D.values())


class Bad(Exception): pass


class Map:
    def __init__(s, path, first='atoll map'):
        t = open(path, encoding='utf-8').read().splitlines(); s.path = os.path.basename(path)
        if not t or t[0].strip() != first: raise Bad(f'{s.path}: the first line is not `{first}`')
        s.head = {}; s.p = {}; cur = None
        for l in t[1:]:
            if l.startswith('['): cur = l.strip('[] \r'); s.p[cur] = []; continue
            if not l.strip(): continue
            if cur is None: k, v = l.split(' ', 1); s.head[k] = v.strip()
            else: s.p[cur].append(l.rstrip('\r'))
        s.x, s.y, s.w, s.h = map(int, s.head['box'].split()); sc = int(s.head.get('scale', 1)); W, H = s.w // sc, s.h // sc
        for k, v in s.p.items():
            v = s.p[k] = [list(l) if k in ('water', 'down') else list(map(int, l.split())) for l in v]
            if len(v) != H or any(len(r) != W for r in v): raise Bad(f'{s.path}: [{k}] is not {W} wide and {H} high')
    def __getitem__(s, k):
        if k not in s.p: raise Bad(f'{s.path}: no part [{k}]')
        return s.p[k]


def pieces(m):
    """islands: lists of (y, x); whether they touch the edge"""
    h = m['height']; W, H = m.w, m.h; seen = [bytearray(W) for _ in range(H)]; out = []
    for y in range(H):
        for x in range(W):
            if h[y][x] > 0 and not seen[y][x]:
                q = [(y, x)]; seen[y][x] = 1; edge = False
                for a, b in q:
                    if a in (0, H - 1) or b in (0, W - 1): edge = True
                    for dx, dy in N8:
                        c, d = a + dy, b + dx
                        if 0 <= c < H and 0 <= d < W and h[c][d] > 0 and not seen[c][d]: seen[c][d] = 1; q.append((c, d))
                out.append((q, edge))
    return out


def check_water(m):
    h, w = m['height'], m['water']; f = m.p.get('flow')
    for y in range(m.h):
        for x in range(m.w):
            c, v = w[y][x], h[y][x]; good = c in '~r' if v <= 0 else (c == ('=' if f and f[y][x] else '.'))
            if not good: raise Bad(f'{m.path}: water {c!r} on {v} m at {m.x + x},{m.y + y}')


def home(m):
    h = m['height']; check_water(m); W, H = m.w, m.h; b = []
    if any(h[y][x] > 0 for y in range(H) for x in range(W) if x in (0, W - 1) or y in (0, H - 1)): b.append('land at the edge of the home box')
    if h[128][128] <= 0: b.append('(128,128) is not land')
    P = sorted((len(q) for q, _ in pieces(m)), reverse=True); n = sum(P)
    if not W * H / 12 <= n <= W * H * .6: b.append(f'{n} cells of land')
    if n and P[0] < .8 * n: b.append('land in many pieces')
    top = max(map(max, h)); d = [abs(h[y][x] - h[y][x + 1]) for y in range(H) for x in range(W - 1) if h[y][x] > 0 and h[y][x + 1] > 0]
    if top < 400: b.append(f'highest {top} m')
    if d and sum(d) / len(d) >= top / 50: b.append('land like spilled noise')
    return b


def rivers(m, least=1):
    h, f, dn = m['height'], m['flow'], m['down']; check_water(m); b = []; inflow = {}
    for y in range(m.h):
        for x in range(m.w):
            if bool(f[y][x]) != (dn[y][x] != '.'): raise Bad(f'flow and down do not agree at {m.x + x},{m.y + y}')
            if not f[y][x]: continue
            if f[y][x] < 0 or h[y][x] <= 0: raise Bad(f'a river on the sea at {m.x + x},{m.y + y}')
            dx, dy = D[dn[y][x]]; X, Y = x + dx, y + dy
            if not (0 <= X < m.w and 0 <= Y < m.h): continue
            if h[Y][X] > 0 and not f[Y][X]: b.append(f'the river at {m.x + x},{m.y + y} stops on land'); continue
            if h[Y][X] > h[y][x]: b.append(f'uphill at {m.x + x},{m.y + y}')
            if h[Y][X] > 0: inflow[Y, X] = inflow.get((Y, X), 0) + f[y][x]
    for (y, x), v in inflow.items():
        if f[y][x] < v: b.append(f'flow {f[y][x]} at {m.x + x},{m.y + y} but {v} runs into it')
    st = [bytearray(m.w) for _ in range(m.h)]
    for y in range(m.h):
        for x in range(m.w):
            p = []; a, c = y, x
            while 0 <= a < m.h and 0 <= c < m.w and f[a][c] and not st[a][c]: st[a][c] = 1; p.append((a, c)); dx, dy = D[dn[a][c]]; a, c = a + dy, c + dx
            if 0 <= a < m.h and 0 <= c < m.w and st[a][c] == 1: b.append(f'a circle at {m.x + c},{m.y + a}')
            for a, c in p: st[a][c] = 2
    big = 0
    for q, e in pieces(m):
        if e or len(q) < 2000: continue
        big += 1; n = sum(1 for y, x in q if f[y][x])
        if not len(q) / 100 <= n <= len(q) / 4: b.append(f'{n} river cells on an island of {len(q)}')
    if big < least: b.append('no large island')
    return b


def rain(m):
    h, r = m['height'], m['rain']; b = []; n = 0
    if any(r[y][x] and h[y][x] <= 0 or r[y][x] < 0 for y in range(m.h) for x in range(m.w)): b.append('rain at sea')
    for q, e in pieces(m):
        t = max(h[y][x] for y, x in q)
        if e or len(q) < 2000 or t < 600: continue
        hy, hx = min((y, x) for y, x in q if h[y][x] == t); A = [r[y][x] for y, x in q if (x - hx) - (y - hy) > 0]; B = [r[y][x] for y, x in q if (x - hx) - (y - hy) < 0]; n += 1
        if A and B and sum(A) / len(A) < 1.5 * sum(B) / len(B): b.append(f'island at {m.x + hx},{m.y + hy}: {sum(A) / len(A):.0f} to the wind, {sum(B) / len(B):.0f} behind')
    return b if n else ['no island to test']


def world(m):
    b = rivers(m, 2); P = pieces(m); n = sum(len(q) for q, _ in P)
    if sum(len(q) >= 500 for q, _ in P) < 4: b.append('fewer than four islands')
    if n > m.w * m.h / 2: b.append('more land than sea')
    return b


def inside(M, S):
    for s in S:
        if s.head['seed'] != M.head['seed']: return ['another seed']
        for k in M.p:
            a, c = M[k], s[k]
            for y in range(s.h):
                if a[s.y - M.y + y][s.x - M.x:s.x - M.x + s.w] != c[y]: x = next(i for i in range(s.w) if a[s.y - M.y + y][s.x - M.x + i] != c[y][i]); return [f'[{k}] at {s.x + x},{s.y + y}: {a[s.y - M.y + y][s.x - M.x + x]} in one box, {c[y][x]} in another']
    return []


def islands(m):
    h = m['height']; R = []
    for q, e in pieces(m):
        if not e: t = max(h[y][x] for y, x in q); y, x = min(c for c in q if h[c[0]][c[1]] == t); R.append((-len(q), m.y + y, m.x + x, t))
    return 'x,y,height,land\n' + ''.join(f'{x},{y},{t},{-n}\n' for n, y, x, t in sorted(R))


def rd(p): return list(csv.DictReader(open(p, encoding='utf-8', newline='')))


def replay(E):
    P = {}; n = 0
    for e in E:
        w, p = e['event'], e['place']; n += 1
        if w == 'found':
            if p in P: raise Bad(f'{p} is founded twice')
            P[p] = dict(people=e['people'], reach=int(e['reach']), state='lives', born=(int(e['year']), e['id']))
        elif w in ('grow', 'take', 'fall', 'settle'):
            if p not in P: raise Bad(f'{e["id"]}: {p} is not founded')
            q = P[p]
            if (q['state'] == 'ruin') != (w == 'settle'): raise Bad(f'{e["id"]}: {w} of {p}, which {"is a ruin" if q["state"] == "ruin" else "is lived in"}')
            if w == 'fall':
                if e['people'] != q['people']: raise Bad(f'{e["id"]}: the wrong people')
                q['state'] = 'ruin'
            else:
                if w == 'take' and (e['other'] != q['people'] or e['people'] == q['people']): raise Bad(f'{e["id"]}: taken from {e["other"]}, it belongs to {q["people"]}')
                if w == 'grow' and (int(e['reach']) <= q['reach'] or e['people'] != q['people']): raise Bad(f'{e["id"]}: grows from {q["reach"]} to {e["reach"]}')
                if w == 'take' and int(e['reach']) != q['reach']: raise Bad(f'{e["id"]}: reach changed by a take')
                q.update(people=e['people'], reach=int(e['reach']), state='lives')
    return P


def history(d, m, big=False):
    E, L = rd(os.path.join(d, 'events.csv')), rd(os.path.join(d, 'places.csv')); O = Map(os.path.join(d, 'owners.txt')); b = []; ids = {}; h, f = m['height'], m['flow']; came = {}; seen = []
    if [(int(e['year']), e['id']) for e in E] != sorted((int(e['year']), e['id']) for e in E): b.append('events not sorted')
    P = replay(E); L_ = {p['place']: p for p in L}
    if len(L_) != len(L): b.append('a place twice in places.csv')
    if set(P) != set(L_): b.append(f'{len(set(P) ^ set(L_))} places only in one of the two files')
    for k in set(P) & set(L_):
        a, c = P[k], L_[k]
        if (a['people'], a['reach'], a['state']) != (c['people'], int(c['reach']), c['state']): b.append(f'{k}: played {a["people"]} {a["reach"]} {a["state"]}, file {c["people"]} {c["reach"]} {c["state"]}')
        if not 1 <= int(c['reach']) <= 40 or not 1 <= int(c['people']) <= 9: b.append(f'{k}: reach or people')
    for e in E:
        y, w, c = int(e['year']), e['event'], e['because']; pl = c == 'players'; r = ids.get(c); 
        if e['id'] in ids: b.append(f'id {e["id"]} twice')
        ids[e['id']] = e
        if pl: continue
        if w not in ('arrive', 'found', 'grow', 'war', 'take', 'eruption', 'drought', 'fall', 'settle'): b.append(f'event {w}?')
        if not c: b.append(f'{e["id"]}: {w} without a reason'); continue
        if w == 'arrive': came.setdefault(e['people'], y); 
        elif e['people'] and e['people'] not in came: b.append(f'{e["id"]}: people {e["people"]} have not arrived')
        if w == 'war' and (e['other'] not in came or e['other'] == e['people']): b.append(f'{e["id"]}: war against nobody')
        if y > 1000: b.append(f'{e["id"]}: the year {y}')
        if w == 'take' and not (r and r['event'] == 'war' and {r['people'], r['other']} == {e['people'], e['other']} and 0 <= y - int(r['year']) <= 30): b.append(f'{e["id"]}: {e["place"]} taken without a war')
        if w == 'fall' and not (r and 0 <= y - int(r['year']) <= 30 and (r['event'] in ('eruption', 'drought') or r['event'] == 'war' and e['people'] in (r['people'], r['other']))): b.append(f'{e["id"]}: {e["place"]} falls without a cause')
        if re.fullmatch(r'.*\d.*', c) and not r: b.append(f'{e["id"]}: because of {c}, which is not there')
        if w == 'found' and e['place'] in L_:
            X, Y = int(L_[e['place']]['x']) - m.x, int(L_[e['place']]['y']) - m.y
            if 3 <= X < m.w - 3 and 3 <= Y < m.h - 3:
                A = [(j, i) for j in range(Y - 3, Y + 4) for i in range(X - 3, X + 4)]
                if h[Y][X] <= 0: b.append(f'{e["place"]} lies in the sea')
                if c == 'river' and not any(f[j][i] for j, i in A): b.append(f'{e["place"]}: no river near')
                if c == 'coast' and all(h[j][i] > 0 for j, i in A): b.append(f'{e["place"]}: no coast near')
    LV = [(int(L_[k]['x']), int(L_[k]['y']), int(v['reach']) ** 2, v['born'], int(v['people'])) for k, v in P.items() if v['state'] == 'lives' and k in L_]; o = O['owner']
    LV.sort(key=lambda q: (q[0], q[1])); wrong = 0
    grid = {}
    for q in LV:
        r = int(q[2] ** .5)
        for gx in range((q[0] - r) // 32, (q[0] + r) // 32 + 1):
            for gy in range((q[1] - r) // 32, (q[1] + r) // 32 + 1): grid.setdefault((gx, gy), []).append(q)
    for y in range(O.h):
        for x in range(O.w):
            X, Y = O.x + x, O.y + y; own = 0
            if h[Y - m.y][X - m.x] > 0:
                c = [(((X - q[0]) ** 2 + (Y - q[1]) ** 2), q[3], q[4]) for q in grid.get((X // 32, Y // 32), ()) if (X - q[0]) ** 2 + (Y - q[1]) ** 2 <= q[2]]
                if c: own = min(c)[2]
            if own != o[y][x]:
                wrong += 1
                if wrong == 1: b.append(f'({X},{Y}) belongs to {o[y][x]}, by the rule to {own}')
    if big:
        c = lambda w: sum(e['event'] == w for e in E); yr = [int(e['year']) for e in E]
        if len(P) < 10 or sum(v['state'] == 'ruin' for v in P.values()) < 3 or c('war') < 2 or max(yr) - min(yr) < 500: b.append(f'{len(P)} places, {sum(v["state"] == "ruin" for v in P.values())} ruins, {c("war")} wars: too little has happened')
    return b


def story(a, c):
    A, C = ({p['place']: p for p in rd(os.path.join(q, 'places.csv'))} for q in (a, c)); k = set(A) & set(C); f = lambda q: {p: [e for e in rd(os.path.join(q, 'events.csv')) if e['place'] == p] for p in k}
    b = [] if k else ['no place in both']; b += [f'{p}: other values in another box' for p in sorted(k) if A[p] != C[p]]; x, y = f(a), f(c); return b + [f'{p}: another story in another box' for p in sorted(k) if x[p] != y[p]]


def names(d, nd):
    E, L = rd(os.path.join(d, 'events.csv')), rd(os.path.join(d, 'places.csv')); by = {e['place']: e['people'] for e in E if e['event'] == 'found' and e['because'] != 'players'}; N = {str(i): {l.strip() for l in open(os.path.join(nd, f'{i}.txt'), encoding='utf-8') if l.strip() and l[0] != '#'} for i in range(1, 10)}; b = []
    for p in L:
        if p['place'] in by and re.sub(r'^((Little|Far|\w+) )+(?=\S)', '', p['name']) not in {re.sub(r'^((Little|Far|\w+) )+(?=\S)', '', n) for n in N[by[p['place']]]}: b.append(f'{p["place"]}: {p["name"]!r} is not from list {by[p["place"]]}')
    return b + (['no names'] if not L else [])


def oldnames(t, d):
    O, L = rd(t), {p['place']: p for p in rd(os.path.join(d, 'places.csv'))}; b = []
    if {o['place'] for o in O} != {k for k in L}: b.append('not every place is in the list')
    for o in O:
        p = L.get(o['place'])
        if p and (o['x'], o['y'], o['name']) != (p['x'], p['y'], p['name']): b.append(f'{o["place"]}: other values than in places.csv')
        if not re.fullmatch('(?i)((ka|la|mo|ku|pa|ni|hi|wai|le|ma|no|ha|lu|pu|ke|lo)){2,4}', o['old']): b.append(f'{o["place"]}: {o["old"]!r} is no old name')
        if p and p['name'].lower() == o['old'].lower(): b.append(f'{o["place"]} still has its old name')
    return b


def camp(p):
    V = []; C = []; L = []
    for l in open(os.path.join(p, 'campaign.txt')).read().splitlines():
        w = l.split()
        if w and w[0] == 'visit': V.append(tuple(map(int, w[1:4])))
        if w and w[0] == 'change': C.append(w[1:])
        if w and w[0] == 'lift': L.append(tuple(map(int, w[1:3])))
    return V, C, L


def sight(V, x, y): return any((x - a) ** 2 + (y - b) ** 2 <= r * r for a, b, r in V)


def handout(m, cp, out):
    V, _, _ = camp(cp); T = open(out).read().splitlines(); h, w = m['height'], m['water']
    if len(T) != m.h: return [f'{len(T)} rows']
    n = 0
    for y in range(m.h):
        for x in range(m.w):
            e = '?' if not sight(V, m.x + x, m.y + y) else '^' if w[y][x] == '.' and h[y][x] >= 600 else w[y][x]
            if T[y][x:x + 1] != e: return [f'({m.x + x},{m.y + y}): {T[y][x:x + 1]!r} and not {e!r}']
            n += e != '?'
        if len(T[y]) != m.w: return ['a row is too long']
    return [] if n else ['nothing seen']


def seen(m, cp, out):
    V, _, _ = camp(cp); C = {(x, y) for a, b, r in V for x in range(a - r, a + r + 1) for y in range(b - r, b + r + 1) if (x - a) ** 2 + (y - b) ** 2 <= r * r}; n = sum(m['height'][y - m.y][x - m.x] > 0 for x, y in C); e = f'cells {len(C)}\nland {n}'; g = open(out).read().strip(); return [] if g == e else [f'{g!r} and not {e!r}']


def atlas(a, hd, M):
    s = int(a.head['scale']); b = []
    for m in M:
        for j in range(m.h // s):
            for i in range(m.w // s):
                C = [(m.y + j * s + v - m.y, i * s + u) for v in range(s) for u in range(s)]; H = [m['height'][y][x] for y, x in C]; want = (max(H), sum(v > 0 for v in H), max(m['flow'][y][x] for y, x in C)); Y, X = (m.y - a.y) // s + j, (m.x - a.x) // s + i; got = tuple(a[k][Y][X] for k in ('high', 'land', 'flow'))
                if got != want: return [f'block {X},{Y}: {got} and not {want}']
    if hd != '-':
        n = {}
        for p in rd(os.path.join(hd, 'places.csv')):
            if p['state'] == 'lives': k = ((int(p['y']) - a.y) // s, (int(p['x']) - a.x) // s); n[k] = n.get(k, 0) + 1
        m = M[0]
        for j in range((m.y - a.y) // s, (m.y + m.h - a.y) // s):
            for i in range((m.x - a.x) // s, (m.x + m.w - a.x) // s):
                if a['places'][j][i] != n.get((j, i), 0): return [f'block {i},{j}: {a["places"][j][i]} places and not {n.get((j, i), 0)}']
    return b


def reefcells(m): return {(y, x) for y in range(m.h) for x in range(m.w) if m['water'][y][x] == 'r'}
def around(q, k): return {(y + j, x + i) for y, x in q for j in (-k, 0, k) for i in (-k, 0, k)} | {(y + j, x) for y, x in q for j in range(-k, k + 1)} | {(y, x + i) for y, x in q for i in range(-k, k + 1)}


def reefs(m, yes):
    R = reefcells(m); h = m['height']; check_water(m)
    if not yes: return ['there are reefs'] if R else []
    b = []; n = 0
    for y, x in R:
        if not any(h[j][i] > 0 for j in range(max(0, y - 8), min(m.h, y + 9)) for i in range(max(0, x - 8), min(m.w, x + 9))) and 8 <= x < m.w - 8 and 8 <= y < m.h - 8: b.append(f'a reef far from land at {m.x + x},{m.y + y}'); break
    for q, e in pieces(m):
        if e or len(q) < 500: continue
        n += 1; B = min(y for y, _ in q) - 8, max(y for y, _ in q) + 8, min(x for _, x in q) - 8, max(x for _, x in q) + 8; k = sum(B[0] <= y <= B[1] and B[2] <= x <= B[3] for y, x in R)
        if k < 20: b.append(f'{k} reef cells around the island at {m.x + q[0][1]},{m.y + q[0][0]}')
    return b or ([] if n else ['no island'])


def gens(old, new, now, cp):
    """now: the map of a campaign of generation 1"""
    V, C, L = camp(cp); b = []; K = set(old.p) & set(now.p); P = pieces(old); known = set(); lifted = set(); free = 0; kept = 0; dug = {(int(c[2]), int(c[3])): int(c[4]) for c in C if c[1] == 'height'}; R = reefcells(now)
    diff = lambda M, y, x: next((k for k in K if M[k][y][x] != now[k][y][x] and not (k == 'height' and (now.x + x, now.y + y) in dug)), None)
    for y in range(now.h):
        for x in range(now.w):
            if sight(V, now.x + x, now.y + y) and not L and diff(old, y, x): b.append(f'({now.x + x},{now.y + y}) was seen and has another {diff(old, y, x)} now'); return b
    touched = {(int(c[2]), int(c[3])) for c in C if c[1] in ('height', 'found')}; far = V + [(x, y, 0) for x, y in touched]
    for q, e in P:
        if e or len(q) < 500: continue
        S = [(old.x + x, old.y + y) for y, x in q]
        if any(p in set(S) for p in L):
            n = sum(1 for y, x in around(q, 8) | around(q, 5) | around(q, 4) | around(q, 6) | around(q, 3) | around(q, 7) | around(q, 2) if (y, x) in R); lifted.add(S[0])
            if n < 20: b.append('the lifted island has no reefs')
        elif any(sight(V, *p) for p in S) or touched & set(S):
            kept += 1
            for y, x in around(q, 8) | around(q, 4) | around(q, 5) | around(q, 6):
                if 0 <= y < now.h and 0 <= x < now.w and diff(old, y, x): b.append(f'a known island is another one at {now.x + x},{now.y + y} ([{diff(old, y, x)}])'); break
        else:
            x0, x1, y0, y1 = min(p[0] for p in S), max(p[0] for p in S), min(p[1] for p in S), max(p[1] for p in S)
            if all(max(x0 - a - r, a - r - x1, y0 - c - r, c - r - y1) >= 256 for a, c, r in far):
                free += 1; n = sum(1 for y, x in R if y0 - 8 <= now.y + y <= y1 + 8 and x0 - 8 <= now.x + x <= x1 + 8)
                if n < 20: b.append(f'the unknown island at {x0},{y0} is still of the old kind')
    for (x, y), v in dug.items():
        if now['height'][y - now.y][x - now.x] != v: b.append(f'what they dug at {x},{y} is gone')
    if not kept + len(lifted): b.append('no known island')
    if not free: b.append('no unknown island')
    return b


def route(m, out, A, B, foot):
    h, w, f = m['height'], m['water'], m['flow']
    def cost(x, y, X, Y):
        a, c = h[y][x], h[Y][X]; s, t = a <= 0, c <= 0
        if w[Y][X] == 'r' or foot and (s or t): return None
        n = 5 if s and t else 30 if s != t else 15 + max(0, c - a) // 10 + (15 if f[Y][X] and not f[y][x] else 0); return n * 14 // 10 if x != X and y != Y else n
    L = open(out).read().split('\n'); L = [l for l in L if l.strip()]
    if not L or not L[0].startswith('minutes '): return ['no first line `minutes`']
    P = [tuple(map(int, l.split())) for l in L[1:]]; g = int(L[0].split()[1]); n = 0
    if not P or P[0] != A or P[-1] != B: return ['the way does not begin and end where it should']
    for (a, b), (c, d) in zip(P, P[1:]):
        if max(abs(a - c), abs(b - d)) != 1: return [f'a jump from {a},{b} to {c},{d}']
        k = cost(a - m.x, b - m.y, c - m.x, d - m.y)
        if k is None: return [f'one cannot go from {a},{b} to {c},{d}']
        n += k
    if n != g: return [f'the steps make {n} minutes and not {g}']
    s = (A[0] - m.x, A[1] - m.y); e = (B[0] - m.x, B[1] - m.y); Q = [(0, s)]; best = {s: 0}
    while Q:
        c, p = heapq.heappop(Q)
        if p == e: return [] if c == g else [f'{g} minutes, but there is a way with {c}']
        if c > best[p]: continue
        for dx, dy in N8:
            X, Y = p[0] + dx, p[1] + dy
            if 0 <= X < m.w and 0 <= Y < m.h:
                k = cost(p[0], p[1], X, Y)
                if k is not None and c + k < best.get((X, Y), 1 << 60): best[X, Y] = c + k; heapq.heappush(Q, (c + k, (X, Y)))
    return ['no way for the check']


def pick(p, what):
    if what == 'cells':        # dry land, sea, river in the middle of a map
        m = Map(p); h, f = m['height'], m['flow']; o = {}
        for y in range(m.h // 4, m.h):
            for x in range(m.w // 4, m.w): k = 'sea' if h[y][x] <= 0 else 'river' if f[y][x] else 'dry'; o.setdefault(k, (m.x + x, m.y + y, h[y][x]))
        return ' '.join('%s=%d,%d,%d' % ((k,) + v) for k, v in sorted(o.items()))
    if what == 'places':       # two living places (other peoples if possible) and a ruin
        L = rd(os.path.join(p, 'places.csv')); V = [q for q in L if q['state'] == 'lives']; R = [q for q in L if q['state'] == 'ruin']; return ' '.join([V[0]['place'], V[0]['people'], V[1]['place'], V[1]['people'], R[0]['place'] if R else '-'])
    if what == 'second':       # highest cell of a large island that is not the home island, and of a third one far from both
        m = Map(p); h = m['height']; T = []
        for q, e in sorted(pieces(m), key=lambda q: -len(q[0])):
            if e or len(q) and len(q[0]) if False else e or len(q) < 500: continue
            t = max((h[y][x], -y, -x) for y, x in q); T.append((m.x - t[2], m.y - t[1]))
        T = [t for t in T if not (0 <= t[0] < 256 and 0 <= t[1] < 256)]; return ' '.join('%d,%d' % t for t in T[:4])
    return '?'


def main(a):
    c, r = a[0], a[1:]; ok = lambda b: print('ok' if not b else '; '.join(b[:3])[:400])
    if c == 'same': ok([] if open(r[0], 'rb').read() == open(r[1], 'rb').read() else ['different'])
    elif c == 'different': A, B = Map(r[0]), Map(r[1]); n = sum(x != y for p, q in zip(A['height'], B['height']) for x, y in zip(p, q)); ok([] if n > A.w * A.h / 5 else ['almost the same world'])
    elif c == 'home': ok(home(Map(r[0])))
    elif c == 'rivers': ok(rivers(Map(r[0]), int(r[1]) if len(r) > 1 else 1))
    elif c == 'rain': ok(rain(Map(r[0])))
    elif c == 'world': ok(world(Map(r[0])))
    elif c == 'inside': ok(inside(Map(r[0]), [Map(x) for x in r[1:]]))
    elif c == 'islands': w = islands(Map(r[0])).split(); g = open(r[1]).read().split(); ok([] if w == g else [f'{next((x for x, y in zip(g, w) if x != y), "length")} and not {next((y for x, y in zip(g, w) if x != y), len(w))}'])
    elif c == 'history': ok(history(r[0], Map(r[1]), len(r) > 2))
    elif c == 'story': ok(story(r[0], r[1]))
    elif c == 'names': ok(names(r[0], r[1]))
    elif c == 'namesany': L = [p['name'] for p in rd(os.path.join(r[0], 'places.csv'))]; ok(['a place without a name'] if not all(L) else ['the same names again and again'] if len(set(L)) < min(12, len(L)) else [])
    elif c == 'oldnames': ok(oldnames(r[0], r[1]))
    elif c == 'handout': ok(handout(Map(r[0]), r[1], r[2]))
    elif c == 'seen': ok(seen(Map(r[0]), r[1], r[2]))
    elif c == 'atlas': ok(atlas(Map(r[0], 'atoll atlas'), r[1], [Map(x) for x in r[2:]]))
    elif c == 'gens': ok(gens(Map(r[0]), Map(r[1]), Map(r[2]), r[3]))
    elif c == 'reefs': ok(reefs(Map(r[0]), r[1] == 'yes'))
    elif c == 'route': ok(route(Map(r[0]), r[1], (int(r[2]), int(r[3])), (int(r[4]), int(r[5])), len(r) > 6))
    elif c == 'pick': print(pick(r[0], r[1]))


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except Bad as e: print(e)
    except (ValueError, OSError, KeyError, IndexError, TypeError) as e: print('cannot read:', type(e).__name__, e)
