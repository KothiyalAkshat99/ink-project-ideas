"""sight_judge.py PROGRAM WORKDIR LEVEL TIME KEY BARS : `line` with 40 seeds, each line read and held against docs/SIGHT.md"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import songlib as B
def main(prog, work, level, time_, key, bars):
    os.makedirs(work); S = set(); f = work + '/l.song'
    for s in range(1, 41):
        r = subprocess.run([*prog.split(), 'line', '--level', level, '--bars', bars, '--key', key, '--time', time_, '--seed', str(s), '--out', f], capture_output=True, text=True, timeout=60)
        if r.returncode: return f'seed {s}: exit code {r.returncode}: {r.stderr[:200]}'
        t = open(f, encoding='utf-8').read()
        try: x = B.read(f)
        except ValueError as e: return f'seed {s}: {e}'
        per = int(time_[0])
        if (x['title'], x['key'], x['time'], x['speed'], list(x['v'])) != (f'Level {level}, number {s}', key, time_, '72', ['fasi']): return f'seed {s}: the first lines: {t[:80]!r}'
        if x['bars'] != int(bars) or x['beats'] != per * int(bars) or any(c.count(':') + c.count('/') != per - 1 for c in x['cells']['fasi']): return f'seed {s}: the bars'
        w = B.sight(x['v']['fasi'], int(level), per)
        if w: return f'seed {s}: {w}'
        S.add(tuple(x['v']['fasi']))
        if s < 4:
            subprocess.run([*prog.split(), 'line', '--level', level, '--bars', bars, '--key', key, '--time', time_, '--seed', str(s), '--out', f])
            if open(f, encoding='utf-8').read() != t: return f'seed {s}: another line the second time'
    return 'good lines' if len(S) >= 25 else f'only {len(S)} different ones'
print(main(*sys.argv[1:]))
