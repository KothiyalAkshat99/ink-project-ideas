from kit import run, after, next_to

MID = {"c3": 4, "b3": 3, "d3": 3, "c2": 3, "c4": 3}


def choose(board, what, turns, luck):
    if what == "put":
        return max(turns, key=lambda s: (MID.get(s, 0), -turns.index(s)))
    # everything to the middle, and keep friends around
    def v(t):
        d, took = after(board, *t)
        return 5 * len(took) + MID.get(t[1], 0) - MID.get(t[0], 0) + sum(d.get(n) == "me" for n in next_to(t[1])), luck(50)
    return max(turns, key=v)


run(choose)
