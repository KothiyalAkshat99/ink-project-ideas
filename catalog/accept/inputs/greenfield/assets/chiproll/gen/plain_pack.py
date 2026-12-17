"""A second packer, written from docs/pack/PACK.md alone, to see whether the limits are fair: what one would write first.
python3 -I gen/plain_pack.py LOG OUT [flat]     reads a register log, shares no code with roll.py.
Pieces: again and again the run of whole commands that saves most is written once behind the song and played from there.
`flat`: each piece only once round, no pieces in pieces."""
import sys
def commands(text):
    ls = text.split('\n'); rate = int(ls[0].split()[1]); now = [0] * 11; at = None; out = []
    def wait(n):
        while n > 0: out.append(bytes([min(n, 64) - 1])); n -= 64
    for l in ls[1:]:
        w = l.split()
        if not w: continue
        n = int(w[1]) if w[0] == 'end' else int(w[0])
        if at is not None: wait(n - at)
        at = n
        if w[0] == 'end': break
        for x in w[1:]:
            r, v = x[1:].split('='); r = int(r); v = int(v, 16)
            if v == now[r]: continue
            out.append(bytes([0x50 + r]) if v == now[r] + 1 else bytes([0x60 + r]) if v == now[r] - 1 else bytes([0x40 + r, v])); now[r] = v
    return rate, out
def size(c): return 3 if isinstance(c, int) else len(c)
def depths(streams):
    """for each stream: how deep it goes, and how deep it is played at most. A piece c is streams[c + 1]"""
    down = [0] * len(streams); up = [0] * len(streams); again = True
    while again:
        again = False
        for j, s in enumerate(streams):
            for c in s:
                if isinstance(c, int):
                    if down[c + 1] + 1 > down[j]: down[j] = down[c + 1] + 1; again = True
                    if up[j] + 1 > up[c + 1]: up[c + 1] = up[j] + 1; again = True
    return down, up
def best(streams, most):
    """the run of commands that saves most if each place where it may stand becomes a call: (saving, run, the streams)"""
    down, up = depths(streams); top = (0, None, ()); where = [(j, i) for j, s in enumerate(streams) for i in range(len(s))]
    for n in range(1, 131):
        seen = {}
        for j, i in where:
            if i + n <= len(streams[j]): seen.setdefault(tuple(streams[j][i:i + n]), []).append((j, i))
        where = []
        for k, v in seen.items():
            if len(v) < 2: continue
            b = sum(map(size, k))
            if b > 130: continue
            where += v
            if b < 4: continue
            d = max([down[c + 1] + 1 for c in k if isinstance(c, int)] or [0]); c = 0; last = (-1, 0); ok = set()
            for j, i in v:
                if up[j] + 1 + d <= most and (j != last[0] or i >= last[1]): c += 1; last = (j, i + n); ok.add(j)
            if (c - 1) * b - 3 * c > top[0]: top = ((c - 1) * b - 3 * c, k, ok)
        if not where: break
    return top
def pack(text, most):
    rate, main = commands(text); streams = [main]
    while True:
        _, run, ok = best(streams, most)
        if not run: break
        k = len(streams) - 1; n = len(run)
        for j in ok:
            s = streams[j]; o = []; i = 0
            while i < len(s):
                if tuple(s[i:i + n]) == run: o.append(k); i += n
                else: o.append(s[i]); i += 1
            streams[j] = o
        streams.append(list(run))
    at = []; p = 1 + sum(map(size, streams[0])) + 1
    for s in streams[1:]: at.append(p); p += sum(map(size, s))
    out = bytearray([rate])
    for j, s in enumerate(streams):
        for c in s: out += bytes([0x80 + sum(map(size, streams[c + 1])) - 3, at[c] >> 8, at[c] & 255]) if isinstance(c, int) else c
        if j == 0: out.append(0x7F)
    return bytes(out)
if __name__ == '__main__':
    b = pack(open(sys.argv[1]).read(), 1 if 'flat' in sys.argv else 4); open(sys.argv[2], 'wb').write(b); print(len(b))
