"""motion_judge.py KEYS MOTION.tsv : are these arms? KEYS has one line per key moment: ms, hand, go|hold, palm x y z, fingers x y z, bow x y z"""
import sys, math
def sub(a, b): return [x - y for x, y in zip(a, b)]
def norm(a): return math.sqrt(sum(x * x for x in a))
def ang(a, b): return math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, b)) / (norm(a) * norm(b) or 1e-9)))))
def main():
    keys = {'D': [], 'I': []}
    for l in open(sys.argv[1]): f = l.split(); keys[f[1]].append((int(f[0]), f[2], *(list(map(float, f[i:i + 3])) for i in (3, 6, 9))))
    rows = {'D': [], 'I': []}; bad = []
    for n, l in enumerate(open(sys.argv[2], encoding='utf-8').read().splitlines(), 1):
        f = l.split('\t')
        if len(f) != 14 or f[1] not in rows: return [f'line {n}: not 14 columns']
        v = list(map(float, f[2:]))
        if not all(map(math.isfinite, v)): return [f'line {n}: a number that is none']
        if int(f[0]) != 20 * len(rows[f[1]]) or (f[1] == 'D') != (n % 2 == 1): return [f'line {n}: times go 0, 20, 40 and D comes before I']
        rows[f[1]].append((v[:3], v[3:6], v[6:9], v[9:]))
    end = max(k[-1][0] for k in keys.values()); want = -(-end // 20) + 1
    for k in 'DI':
        R = rows[k]; K = keys[k]; S = [18 if k == 'D' else -18, 14, 0]; B = []
        if len(R) != want: return [f'{k}: {len(R)} moments, {want} wanted']
        for i, (E, W, P, F) in enumerate(R):
            t = i * 20; a, b, c = norm(sub(E, S)), norm(sub(W, E)), norm(sub(sub(P, W), [8 * x for x in F]))
            if abs(a - 28) > .1 or abs(b - 26) > .1 or c > .1 or abs(norm(F) - 1) > .01: B.append(f'{k} at {t}: a bone has another length'); break
            d = ang(sub(E, S), sub(W, E))
            if not 1.9 <= d <= 150.1: B.append(f'{k} at {t}: the elbow is bent {d:.0f} degrees'); break
            w = ang(sub(W, E), F)
            if w > 85.1: B.append(f'{k} at {t}: the wrist is bent {w:.0f} degrees'); break
            if i and norm(sub(E, R[i - 1][0])) > 15: B.append(f'{k} at {t}: the elbow jumps {norm(sub(E, R[i - 1][0])):.0f} cm'); break
        for t, kind, p, f, _ in K:
            ii = [t // 20] if t % 20 == 0 else [t // 20, t // 20 + 1]; tol = 1 if len(ii) == 1 else 3
            for i in ii:
                if i < len(R) and norm(sub(R[i][2], p)) > tol: B.append(f'{k} at {t}: the palm is {norm(sub(R[i][2], p)):.1f} cm from where it should be')
                if len(ii) == 1 and ang(R[i][3], f) > 10: B.append(f'{k} at {t}: the fingers point somewhere else')
        K2 = K + ([(end, 'hold', K[-1][2], K[-1][3], [0, 0, 0])] if K[-1][0] < end else [])
        for a, b in zip(K2, K2[1:]):
            i0, i1 = -(-a[0] // 20), b[0] // 20
            if b[1] == 'hold':
                if any(norm(sub(R[i][j], R[i0][j])) > .05 for i in range(i0, min(i1, len(R) - 1) + 1) for j in range(4)): B.append(f'{k} between {a[0]} and {b[0]}: it should be still')
                continue
            T = (b[0] - a[0]) / 1000; bow = norm(b[4]); L = max(10, norm(sub(sub(b[2], [8 * x for x in b[3]]), sub(a[2], [8 * x for x in a[3]]))) + 2 * bow); top = 24 * L / T ** 2 * 1.02 + 5; q = 0; qt = 0
            for i in range(max(1, i0), min(i1, len(R) - 2) + 1):
                A = norm([x - 2 * y + z for x, y, z in zip(R[i - 1][1], R[i][1], R[i + 1][1])]) / .0004; nb = [s for s in zip(K2, K2[1:]) if s[0][0] < i * 20 + 20 and s[1][0] > i * 20 - 20 and s[1][1] == 'go']
                lim = max([top] + [24 * max(10, norm(sub(sub(y[2], [8 * u for u in y[3]]), sub(x[2], [8 * u for u in x[3]]))) + 2 * norm(y[4])) / ((y[0] - x[0]) / 1000) ** 2 * 1.02 + 5 for x, y in nb])
                if A / lim > q: q, qt = A / lim, i * 20
            if q > 1: B.append(f'{k} at {qt}: not smooth, {q:.1f} times too sudden')
            if bow:
                i = round((a[0] + b[0]) / 40); u = [x / bow for x in b[4]]; m = [(x + y) / 2 for x, y in zip(a[2], b[2])]; g = sum(x * y for x, y in zip(sub(R[i][2], m), u))
                if g < bow / 2 - .3: B.append(f'{k} at {i * 20}: that is no bow')
        bad += B[:3]
    return bad
try: r = main()
except (ValueError, IndexError, OSError) as e: r = [f'cannot be read: {e}']
print('\n'.join(r) if r else 'a person could do this')
