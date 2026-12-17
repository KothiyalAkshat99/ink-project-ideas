from kit import run, moves, after

ORDER = "b2 d4 b4 d2 a3 e3 c1 c5 b3 d3 c2 c4 a1 e5 a5 e1 a2 e4 a4 e2 b1 d5 b5 d1".split()


def danger(board):
    """how many of my stones you could take now"""
    return max([len(after(board, *t)[1]) for t in moves(board, "you")] or [0])


def choose(board, what, turns, luck):
    if what == "put":
        return min(turns, key=ORDER.index)
    # never mind taking, first do not lose anything
    return min(turns, key=lambda t: (danger(after(board, *t)[0]), -len(after(board, *t)[1]), t))


run(choose)
