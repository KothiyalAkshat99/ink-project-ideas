"""bigroots.py N OUT: a made-up dictionary of N roots that sound Kyrgyz (seeded, always the same)."""
import random, sys
n, out = int(sys.argv[1]), sys.argv[2]; r = random.Random(1916)
HARM = [('аы', 'аы'), ('оу', 'оу'), ('еи', 'еи'), ('өү', 'өү'), ('уа', 'уа'), ('ыа', 'ыа')]
ON = 'б ж к к т т с с ч ш м д г к з н л р'.split(); END = 'к п т р л м н ң з ш с й'.split() + [''] * 5
seen = {}
while len(seen) < n:
    v = r.choice(HARM)[0]; k = r.choice((2, 2, 3, 3, 3, 4)); w = ''
    for i in range(k): w += (r.choice(ON[:12]) if i == 0 else r.choice(ON)) + r.choice(v) + (r.choice(END) if i == k - 1 or r.random() < .25 else '')
    seen[w] = 1
open(out, 'w', encoding='utf-8').write('\n'.join(seen) + '\n')
