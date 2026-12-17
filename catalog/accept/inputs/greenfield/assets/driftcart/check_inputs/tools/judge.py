"""Drives again what the product wrote down. Standard library only; the karts are cart.py (docs/FIXED.md, FIXED-2.md, BOXES.md).
  judge.py ghost TRACK GHOST KEYS NAME       is it the beginning of these keys, with the right head: `ghost=ok`
  judge.py record GOT KEYS TICKS             a key file with the fewest lines, the same ticks: `record=ok`
  judge.py bots TRACK MAX GHOST...           drivers from slow to fast: `honest=3 finished=3 order=yes last=fast first=ok`
  judge.py race TRACK LOG OUT                a race as it was written down and as it was printed: `honest=yes karts=4 finished=4`
  judge.py net FILE PLAYERS FRAMES DELAY JITTER LOSS   a bad net on order: `lines=ok late=ok lost=ok`"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cart as C


def rd(p):
    return open(p, encoding="utf-8", errors="replace").read().replace("\r", "")


def ghost(p):
    h, k = rd(p).split("\nkeys\n", 1)
    L = h.split("\n")
    return L[0], dict((x.split(" ", 1) + [""])[:2] for x in L[1:]), k


def clock(n):
    c = n * 100 // 60
    return f"{c // 6000}:{c // 100 % 60:02}.{c % 100:02}"


def cmd_ghost(track, g, keys, name):
    a, h, k = ghost(g)
    K, want = C.read_keys(k), C.read_keys(rd(keys))
    n = int(h["ticks"])
    if a != "ghost" or h["track"] != C.Track(rd(track)).name or h["name"] != name:
        return "ghost=wrong head"
    if len(K) != n or K != want[:n]:
        return f"ghost=other keys: {len(K)} ticks of keys, says {n}"
    return "ghost=ok"


def cmd_record(got, keys, ticks):
    want = C.write_keys([C.norm(x) for x in C.read_keys(rd(keys))][:int(ticks)])
    return "record=ok" if rd(got).strip() == want.strip() else "record=other keys"


def cmd_bots(track, most, *files):
    t = C.Track(rd(track))
    T, honest = [], 0
    for f in files:
        _, h, k = ghost(f)
        w = C.World(t, 1, ph=[int(h.get("physics", 1))], boxes=False)
        for x in C.read_keys(k):
            if w.k[0].done:
                break
            w.step([x])
        T.append(w.k[0].done)
        honest += w.k[0].done == int(h["ticks"]) and w.k[0].done > 0
    order = all(a > b > 0 for a, b in zip(T, T[1:]))
    return f"honest={honest} finished={sum(x > 0 for x in T)} order={'yes' if order else T} last={'fast' if 0 < T[-1] <= int(most) else T[-1]} first={'ok' if T[0] <= 3 * T[-1] else T[0]}"


def cmd_race(track, log, out):
    t, s = C.Track(rd(track)), rd(log)
    h = dict((x.split(" ", 1) + [""])[:2] for x in s.split("\nkeys ")[0].split("\n") if x)
    N, K = [], []
    for b in re.split(r"^keys ", s, flags=re.M)[1:]:
        n, k = b.split("\n", 1)
        N.append(n)
        K.append(C.read_keys(k))
    w = C.World(t, len(K), int(h["seed"]), ph=[int(h.get("physics", 1))] * len(K), boxes=len(K) > 1)
    for i in range(max(map(len, K))):
        if all(k.done for k in w.k):
            break
        w.step([k[i] if i < len(k) else "" for k in K])
    L = []
    for n, i in enumerate(w.places(), 1):
        k = w.k[i]
        L.append(f"{n}. {N[i]} " + (f"{clock(k.done)} ({k.done})" if k.done else f"not finished, lap {k.lap + 1} gate {k.next if k.next <= t.checks else '='}"))
    ok = L == rd(out).strip().split("\n") and L == [x[7:] for x in s.split("\n") if x.startswith("result ")]
    return f"honest={'yes' if ok else 'no'} karts={len(K)} finished={sum(k.done > 0 for k in w.k)} names={','.join(N)}"


def cmd_net(f, players, frames, delay, jitter, loss):
    P, F, D, J, Q = map(int, (players, frames, delay, jitter, loss))
    L = [tuple(map(int, x.split("#")[0].split())) for x in rd(f).split("\n") if x.split("#")[0].strip()]
    ok = all(len(x) == 4 and 1 <= x[1] <= P and 1 <= x[2] <= P and x[1] != x[2] and x[0] <= F and x[3] >= 1 for x in L) and L == sorted(L, key=lambda x: x[0]) and len({x[1:] for x in L}) == len(L)
    late = all(D <= x[0] - x[3] <= D + J for x in L) and (J == 0 or len({x[0] - x[3] for x in L}) == J + 1)
    sent = P * (P - 1) * (F - D - J)
    got = sum(x[3] <= F - D - J for x in L)
    lost = 100 * (1 - got / sent)
    return f"lines={'ok' if ok else 'wrong'} late={'ok' if late else 'wrong'} lost={'ok' if abs(lost - Q) < 4 else round(lost, 1)}"


if __name__ == "__main__":
    print(globals()["cmd_" + sys.argv[1]](*sys.argv[2:]))
