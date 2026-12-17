"""forget_judge.py PROGRAM FOLDER OLDMODEL|- QUESTIONS WORKDIR [plug] : learns from a copy of the folder and deletes it; with plug: at every write once, then again without"""
import sys, os, subprocess, shutil
prog, folder, old, ask, work = sys.argv[1:6]; plug = len(sys.argv) > 6; os.makedirs(work)
def once(d, k):
    e = dict(os.environ); e.pop('SPEAKBOARD_PLUG', None)
    if k: e['SPEAKBOARD_PLUG'] = str(k)
    return subprocess.run([prog, 'forget', d + '/said', '--model', d + '/model'], capture_output=True, text=True, env=e, timeout=100)
def fresh(k):
    d = f'{work}/{k}'; os.makedirs(d); shutil.copytree(folder, d + '/said')
    if old != '-': shutil.copy(old, d + '/model')
    return d
def answers(d): r = subprocess.run([prog, 'guess', d + '/model', '--ask', ask], capture_output=True, text=True); return r.stdout if r.returncode == 0 else 'guess: ' + r.stderr
def main():
    d = fresh(0); r = once(d, 0); n = sum(1 for f in os.listdir(folder) if len(f) == 14 and f.endswith('.txt') and f[:4].isdigit()); rest = sorted(set(os.listdir(folder)) - {f for f in os.listdir(folder) if len(f) == 14 and f.endswith('.txt') and f[:4].isdigit()})
    if r.returncode: return f'exit code {r.returncode}: {r.stderr.strip()[:200]}'
    if r.stdout.strip() != f'{n} days learnt and gone': return 'it says: ' + r.stdout.strip()[:100]
    left = sorted(os.listdir(d + '/said')) if os.path.exists(d + '/said') else None
    if left != (rest or None): return f'what is left of the folder: {left}, it should be {rest or None}'
    A = answers(d)
    if A.startswith('guess: '): return A[:200]
    k = 0
    while plug:
        k += 1; e = fresh(k); r = once(e, k)
        if r.returncode == 0:
            if k < 4: return 'the plug does nothing'
            break
        if r.returncode != 9: return f'plug {k}: exit code {r.returncode}'
        if os.path.exists(e + '/said'):
            r = once(e, 0)
            if r.returncode: return f'plug {k}, again: exit code {r.returncode}: {r.stderr.strip()[:200]}'
        left = sorted(os.listdir(e + '/said')) if os.path.exists(e + '/said') else None
        if left != (rest or None): return f'plug {k}, again: left in the folder: {left}'
        if answers(e) != A: return f'plug {k}, again: it has not learnt the same'
        shutil.rmtree(e)
    return 'learnt and gone'
print(main()); shutil.rmtree(work, ignore_errors=True)
