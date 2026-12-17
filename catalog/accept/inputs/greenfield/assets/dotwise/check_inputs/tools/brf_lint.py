"""brf_lint.py FILE [CELLS LINES] : is this a file an embosser can take?"""
import sys
CELLS, LINES = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (40, 25)
OK = set(" a1b'k2l@cif/msp\"e3h9o6r^djg>ntq,*5<-u8v.%[$+x!&;:4\\0z7(_?w]#y)=")
t = open(sys.argv[1], encoding='utf-8', newline='').read(); bad = []
if not t.endswith('\f'): bad.append('the last page has no form feed')
for n, p in enumerate(t.split('\f')[:-1], 1):
    ls = p.split('\n')
    if ls[-1] != '' or len(ls) - 1 != LINES: bad.append(f'page {n}: {len(ls) - 1} lines'); continue
    for i, l in enumerate(ls[:-1], 1):
        if len(l) > CELLS: bad.append(f'page {n} line {i}: {len(l)} cells')
        x = sorted(set(l) - OK)
        if x: bad.append(f'page {n} line {i}: not braille: ' + ' '.join(f'U+{ord(c):04X}' for c in x))
    want = '#' + ''.join('jabcdefghi'[int(c)] for c in str(n))
    if ls[LINES - 1] != want.rjust(CELLS): bad.append(f'page {n}: no page number where it belongs')
print('\n'.join(bad[:8]) if bad else f'fine, {n} pages')
