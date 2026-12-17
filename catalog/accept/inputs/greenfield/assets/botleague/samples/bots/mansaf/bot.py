"""mansaf: looks one move ahead for me and one for you."""
from kit import run, moves, after, next_to


def worth(board):
    return sum(1 if v == "me" else -1 for v in board.values())


def choose(board, what, turns, luck):
    if what == "put":
        return max(turns, key=lambda s: (sum(board.get(n) == "me" for n in next_to(s)), s in ("b3", "c2", "d3", "c4"), luck(100)))
    best = None
    for a, b in turns:
        d, took = after(board, a, b)
        reply = min([worth(after(d, x, y)[0]) for x, y in moves(d, "you")] or [worth(d)])
        v = (reply, len(took), luck(100))
        if best is None or v > best[0]:
            best = v, (a, b)
    return best[1]


run(choose)
