"""fast_judge.py PROGRAM WORKDIR WHAT : a log of 41,000 lines, four years. Every plan is compared with one worked out by sched.py.
WHAT: little (how much is read), edited (editor, deck, keep/ deleted), windows (two at once)"""
import sys, os, re, subprocess, random, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sched as S
NOW = '2026-03-05T21:00:00+06:30'; O = 23400
def main(prog, work, what):
    cards = [f'word-{i:04}' for i in range(900)]; r = random.Random(5); P = S.person(3, cards, 1500, 60, S.moment('2022-01-01T04:00:00+06:30')[0])[-41000:]
    while P[-1][0] > S.moment('2026-03-01T04:00:00+06:30')[0]: P.pop()
    L = S.log(P, 'laptop'); me = work + '/me'; os.makedirs(me); os.makedirs(work + '/decks'); log = me + '/log.txt'; names = list(cards); where = []
    def deck(): open(work + '/decks/words.cards', 'w').write(''.join(f'card {c}\nask {c}?\nsay {c}.\n\n' for c in names))
    def write(): open(log, 'w').write(''.join(l + '\n' for l in L))
    deck(); write()
    def run(*a, now='--now', t=NOW): q = subprocess.run([*prog.split(), *a, now, t, '--me', me, '--decks', work + '/decks', '--stats'], capture_output=True, text=True, timeout=300); m = re.search(r'^read (\d+) bytes$', q.stderr, re.M); return q.returncode, q.stdout, int(m[1]) if m else None, q.stderr
    def right(when, little):
        rc, o, n, e = run('plan'); size = os.path.getsize(log)
        if rc: return f'{when}: exit code {rc}: {e[:200]}'
        if o != S.plan(L, names, O, where): a, b = o.split('\n'), S.plan(L, names, O, where).split('\n'); d = [(x, y) for x, y in zip(a, b) if x != y]; return f'{when}: the plan is wrong, {len(d)} lines, first {d[:1]}, {len(a)} lines for {len(b)}'
        if n is None: return f'{when}: nothing about bytes'
        if little and n > size / 4: return f'{when}: read {n} bytes, the log has {size}'
    def add(*x):
        L.extend(x); open(log, 'a').write(''.join(l + '\n' for l in x))
    def do(*steps):
        for s in steps:
            if s: return s
    e = right('the first time', False)
    if e: return e
    if what == 'little':
        e = right('nothing changed', True)
        if e: return e
        rc, o, n, er = run('answer', cards[5], 'good', now='--at', t='2026-03-05T21:00:10+06:30'); new = open(log).read()[len(''.join(l + '\n' for l in L)):]; w = new.split()
        if rc or len(w) != 5 or w[:4] != ['2026-03-05T21:00:10+06:30', f'laptop-{len(L) + 1}', cards[5], 'good'] or n is None or n > os.path.getsize(log) / 4: return f'answer: exit code {rc}, {new!r}, read {n}'
        L.append(new.strip()); e = right('after an answer', True)
        if e: return e
        add(f'2026-03-05T22:00:00+06:30 phone-1 {cards[9]} again 3', f'2026-03-05T22:00:09+06:30 phone-2 {cards[10]} hard 3'); e = right('two lines from somebody else', True)
        if e: return e
        # honest: the beginning of the log changes, and neither its size nor its time do
        st = os.stat(log); t = open(log).read(); k = t.index('\n', 3000) + 1; open(log, 'w').write(t[:k].replace(' good ', ' hard ') + t[k:]); os.utime(log, ns=(st.st_atime_ns, st.st_mtime_ns)); e = right('time and size are the same', True)
        return e or 'little is read'
    if what == 'edited':
        add(f'2026-02-27T22:00:00+06:30 phone-7 {cards[11]} again 3'); e = right('an older line at the end', False)
        if e: return e
        L[-40] = L[-40].replace(' good ', ' again ').replace(' hard ', ' again '); write(); os.utime(log, (1772800000, 1772800000)); e = right('an answer changed with the editor', False)
        if e: return e
        L[:] = L[:-900] + L[-880:] + [L[-900]] * 0; L.append(f'2026-03-04T22:00:00+06:30 laptop-99999 {cards[3]} good 11'); L.extend(f'2026-03-04T20:{i:02}:30Z tablet-{i} {cards[200 + i]} good 11' for i in range(30)); write(); e = right('lines taken out and others added, the log is longer', False)
        if e: return e
        names.sort(key=lambda c: c[::-1]); deck(); e = right('another order in the deck', False)
        if e: return e
        shutil.rmtree(me + '/keep', ignore_errors=True); e = right('keep/ deleted', False); left = sorted(os.listdir(me)); 
        if e: return e
        open(me + '/where.txt', 'w').write('2026-03-01T04:00:00+06:30 +08:00 Singapore\n'); where.append((S.moment('2026-03-01T04:00:00+06:30')[0], 28800)); return right('where.txt written', False) or 'always right'
    a = [subprocess.Popen([*prog.split(), 'answer', cards[300 + i], 'good', '--at', f'2026-03-05T21:{i:02}:00+06:30', '--me', me, '--decks', work + '/decks'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for i in range(12)]; bad = [p.communicate()[1] for p in a if p.wait()]; T = open(log).read()
    if bad: return f'{len(bad)} of 12 failed: {bad[0][:200]}'
    if not T.startswith(''.join(l + '\n' for l in L)): return 'the old lines are not the old lines'
    N = T[len(''.join(l + '\n' for l in L)):].split('\n')[:-1]
    if sorted(l.split()[2] for l in N if len(l.split()) == 5) != cards[300:312]: return f'{len(N)} new lines of 12'
    if len({l.split()[1] for l in N}) != 12: return 'two reviews have the same number'
    L.extend(N); return right('twelve at once', False) or 'no line is lost'
print(main(*sys.argv[1:]))
