"""Starter kit for arbaa (four in a row). choose(cols, me, free, luck): cols is a list of 7 lists, bottom first."""
import sys


def wins(cols, x, who):
    """would a disc of who in column x make four?"""
    y = len(cols[x])
    def at(a, b):
        return 0 <= a < 7 and 0 <= b < len(cols[a]) and cols[a][b] == who
    for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
        n = 1
        for k in (1, -1):
            i = 1
            while at(x + dx * k * i, y + dy * k * i):
                n, i = n + 1, i + 1
        if n >= 4:
            return True
    return False


def run(choose):
    cols, luck = [[] for _ in range(7)], None
    for line in sys.stdin:
        w = line.split()
        if w[0] == "game":
            state = [int(w[3]) or 1]

            def luck(n):
                state[0] = state[0] * 1103515245 + 12345 & 0x7FFFFFFF
                return (state[0] >> 8) % n
            print("ready", flush=True)
            continue
        if w[0] == "end":
            return
        if w[0] == "drop":
            cols[int(w[1]) - 1].append("you")
        x = choose(cols, [c for c in range(7) if len(cols[c]) < 6], luck)
        cols[x].append("me")
        print("drop", x + 1, flush=True)
