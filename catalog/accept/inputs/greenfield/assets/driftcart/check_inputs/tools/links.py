"""Bad connections as files (docs/NET.md): `FRAME TO FROM NEWEST`. Seeded."""
import random
import sys


def link(seed, n, frames, delay, jitter, loss, holes=()):
    """holes: (first frame, last frame, player) in which nothing from or to this player gets through"""
    R = random.Random(f"link {seed}")
    L = []
    for f in range(1, frames + 1):
        for p in range(1, n + 1):
            for q in range(1, n + 1):
                if p == q:
                    continue
                r, j = R.random(), R.randint(0, jitter)
                if r < loss or any(a <= f <= b and h in (p, q) for a, b, h in holes):
                    continue
                if f + delay + j <= frames:
                    L.append((f + delay + j, R.random(), q, p, f))
    L.sort()
    return "# frame to from newest\n" + "".join(f"{a} {q} {p} {f}\n" for a, _, q, p, f in L)


if __name__ == "__main__":                # links.py SEED PLAYERS FRAMES DELAY JITTER LOSS OUT
    a = sys.argv[1:]
    open(a[6], "w").write(link(int(a[0]), int(a[1]), int(a[2]), int(a[3]), int(a[4]), float(a[5])))
