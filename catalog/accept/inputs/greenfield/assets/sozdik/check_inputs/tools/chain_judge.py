"""chain_judge.py ROOTS KEYS TRANSCRIPT [plain] : replays a word-chain game by the rules of docs/CHAIN.md."""
import sys
words = []
for l in open(sys.argv[1], encoding='utf-8'):
    w = l.split('\t')[0].strip().rstrip('!')
    if w and not l.startswith('#') and len(w) > 1 and '-' not in w: words.append(w)
W = set(words); first = {w[0] for w in W}
need = lambda w: next((c for c in reversed(w) if c in first), None)
keys = [l.strip().lower() for l in open(sys.argv[2], encoding='utf-8') if l.strip()]
lines = [l.strip() for l in open(sys.argv[3], encoding='utf-8') if l.strip()]
used = set(); let = None; i = 0; strikes = 0; mine = 0
def die(m): print('bad:', m); sys.exit(0)
def take():
    global i
    if i >= len(lines): die('the game stops in the middle')
    i += 1; return lines[i - 1]
for k in keys:
    l = take()
    if l != f'you: {k}': die(f'line {i}: expected "you: {k}", got "{l}"')
    if k == '.': break
    ok = k in W and k not in used and (let is None or k[0] == let)
    l = take()
    if not ok:
        if not l.startswith('no:'): die(f'line {i}: "{k}" does not count, got "{l}"')
        strikes += 1
        if strikes == 3:
            if take() != 'I win': die('three times no and the game goes on')
            break
        continue
    used.add(k); let = need(k); left = [w for w in W if w not in used and w[0] == let]
    if not left:
        if l != 'you win': die(f'line {i}: no word left, got "{l}"')
        break
    if not l.startswith('me: '): die(f'line {i}: an answer was due, got "{l}"')
    m = l[4:]
    if m not in W: die(f'line {i}: {m} is not in the dictionary')
    if m in used: die(f'line {i}: {m} was said before')
    if m[0] != let: die(f'line {i}: {m} does not begin with {let}')
    used.add(m); let = need(m); mine += 1
else:
    if i < len(lines) and lines[i] != 'bye': die('something after the end')
print(f'fair game, {mine} answers')
