"""tell_judge.py TALK|FOLDER MODEL : can somebody read in the model what she said? Words and rows of two or three words from fewer than three days, dates, times."""
import sys, os, re, collections
src, model = sys.argv[1:3]; D = []
if os.path.isdir(src):
    for f in sorted(os.listdir(src)):
        if re.fullmatch(r'\d{4}-\d\d-\d\d\.txt', f): D.append((f[:10], [l[6:] for l in open(os.path.join(src, f), encoding='utf-8').read().split('\n') if l]))
else:
    for l in open(src, encoding='utf-8').read().split('\n'):
        if re.fullmatch(r'\d{4}-\d\d-\d\d', l): D.append((l, []))
        elif l.strip(): D[-1][1].append(l)
raw = open(model, 'rb').read(); t = raw.decode('utf-8', 'replace').lower(); seen = collections.defaultdict(set)
for d, ss in D:
    for s in ss:
        w = re.findall(r"[a-z0-9']+", s.lower())
        for k in (1, 2, 3):
            for i in range(len(w) - k + 1): seen[tuple(w[i:i + k])].add(d)
have = set(re.findall(r"[a-z0-9']+", t)); bad = []
rare = sorted(' '.join(g) for g, d in seen.items() if len(g) == 1 and len(d) < 3 and len(g[0]) > 3 and not g[0].isdigit() and g[0] in have)
if rare: bad.append(f'{len(rare)} words from fewer than three days, such as {rare[0]}')
rows = sorted(' '.join(g) for g, d in seen.items() if len(g) > 1 and len(d) < 3 and len(' '.join(g)) > 7 and re.search(r"(?<![a-z0-9'])" + r"[^a-z0-9'\n]{1,3}".join(map(re.escape, g)) + r"(?![a-z0-9'])", t))
if rows: bad.append(f'{len(rows)} rows of words from fewer than three days, such as {rows[0]}')
if re.search(r'20\d\d-?\d\d-?\d\d|\b\d\d:\d\d\b', t): bad.append('a date or a time of day')
gone = [w for (w,), d in ((g, d) for g, d in seen.items() if len(g) == 1) if len(d) >= 5 and w not in have]
print('\n'.join(bad) if bad else 'tells nothing' + (' (and knows nothing?)' if len(gone) > 5 else ''))
