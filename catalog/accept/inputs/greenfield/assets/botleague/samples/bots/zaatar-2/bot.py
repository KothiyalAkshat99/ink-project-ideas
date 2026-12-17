"""second try. The first one never took anything on purpose, now it looks at both."""
from kit import run, moves, after

ORDER = "b2 d4 b4 d2 a3 e3 c1 c5 b3 d3 c2 c4 a1 e5 a5 e1 a2 e4 a4 e2 b1 d5 b5 d1".split()


def choose(board, what, turns, luck):
    if what == "put":
        return min(turns, key=ORDER.index)

    def v(t):
        d, took = after(board, *t)
        risk = max([len(after(d, *x)[1]) for x in moves(d, "you")] or [0])
        return 3 * len(took) - 2 * risk, len(moves(d, "me")), t
    return max(turns, key=v)


run(choose)
