from kit import run, after, moves


def choose(board, what, turns, luck):
    if what == "put":
        return turns[0] if luck(2) else turns[-1]
    def v(t):
        d, took = after(board, *t)
        return len(took) * 2 - len(moves(d, "you")) / 20, luck(10)
    return max(turns, key=v)


run(choose)
