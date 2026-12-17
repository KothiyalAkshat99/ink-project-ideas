"""names.py PROGRAM PAPER KINDS NAMES WORKDIR : a name for everybody before anybody has a second one; or no names at all and a word about it"""
import sys, os, re, subprocess
prog, paper, kinds, names, work = sys.argv[1:]; os.makedirs(work, exist_ok=True)
r = subprocess.run([*prog.split(), 'paper', paper, '--kinds', kinds, '--out', work + '/p.txt', '--answers', work + '/a.txt'], capture_output=True, text=True)
if r.returncode: print(f'exit code {r.returncode}: {r.stderr[:200]}'); sys.exit()
N = [l.strip() for l in open(names, encoding='utf-8') if l.strip()]; t = ' '.join(open(work + '/p.txt', encoding='utf-8').read().split()); F = [m[0] for m in re.finditer('|'.join(map(re.escape, sorted(N, key=len, reverse=True))), t)]; w = t.count('On the way to school')
if not F and 'not used any more' in r.stderr and re.search('a pupil', t, re.I): print('no names any more')
elif len(F) != w: print(f'{len(F)} names in {w} problems')
elif any(len(set(F[i:i + len(N)])) < len(F[i:i + len(N)]) for i in range(0, len(F), len(N))): print('somebody is there twice: ' + ', '.join(F))
else: print('a name for everybody')
