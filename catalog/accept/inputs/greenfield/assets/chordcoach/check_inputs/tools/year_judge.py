"""year_judge.py PROGRAM WORKDIR FROM WEEKS SEED LIMIT [NEXT] : a year of exercises, every one read and held against the rules; nothing twice; at most LIMIT chords looked at. NEXT: FROM of a second year with --after"""
import sys, os, re, subprocess, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import songlib as B
def one(prog, out, start, weeks, seed, limit, after, rows, tunes):
    r = subprocess.run([*prog.split(), 'year', '--from', start, '--weeks', weeks, '--seed', seed, '--out', out, '--stats', *(['--after', after] if after else [])], capture_output=True, text=True, timeout=500)
    if r.returncode: return f'exit code {r.returncode}: {r.stderr[:200]}'
    m = re.search(r'looked at (\d+) chords', r.stderr); d0 = dt.date.fromisoformat(start); want = []; hist = []
    for w in range(int(weeks)):
        mon = d0 + dt.timedelta(7 * w); fm = next(dt.date(mon.year, 5, d) for d in range(1, 8) if dt.date(mon.year, 5, d).weekday() == 6); here = [f'{w + 1:02}/{x}.song' for x in 'abcd']
        if any(fm - dt.timedelta(7) <= mon + dt.timedelta(i) < fm for i in (0, 2)) and mon < fm and fm - mon <= dt.timedelta(7): hist.append([]); continue
        want += here; now = []
        for i, f in enumerate(here):
            p = f'{out}/{f}'
            if not os.path.exists(p): return f'{f} is missing'
            try: s = B.read(p)
            except ValueError as e: return f'{f}: {e}'
            if (s['title'], s['key'], s['time'], s['speed'], s['bars']) != (f'{mon + dt.timedelta(2 * (i // 2))} {"abcd"[i]}', 'FGDEC'[w % 5], '4/4', '72', 4): return f'{f}: {s["title"]}, {s["key"]}, {s["time"]}, {s["speed"]}, {s["bars"]} bars'
            E = s['v'].get('fasi', []); x = B.sight(E, 1 if w < 15 else 2 if w < 35 else 3, 4) if E else 'no fasi'; x = x or B.four(s)
            if x: return f'{f}: {x}'
            t = tuple((u, y) for _, u, y in E); c = tuple(s['chords']); a = tuple(y for _, _, y in E[:4])
            if t in tunes: return f'{f}: the fasi was there already'
            if c in rows: return f'{f}: the row of chords was there already'
            if any(a in q for q in hist[-3:] + [now]): return f'{f}: begins like one in these four weeks'
            tunes.add(t); rows.add(c); now.append(a)
        hist.append(now)
    have = sorted(os.path.relpath(os.path.join(p, f), out) for p, _, F in os.walk(out) for f in F)
    if have != want: return f'{len(have)} files, it should be {len(want)}: {sorted(set(have) ^ set(want))[:3]}'
    if not m: return 'nothing about chords looked at'
    if int(m[1]) > int(limit) or int(m[1]) < 100: return f'looked at {m[1]} chords, for {len(want)} exercises'
def main(prog, work, start, weeks, seed, limit, nxt=None):
    os.makedirs(work); rows, tunes = set(), set(); e = one(prog, work + '/y1', start, weeks, seed, limit, None, rows, tunes)
    if e: return e
    if nxt:
        e = one(prog, work + '/y2', nxt, weeks, seed, limit, work + '/y1', rows, tunes)
        if e: return 'the second year: ' + e
    return 'a good year'
print(main(*sys.argv[1:]))
