from kit import run, after


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    # keep looking until there is something to take
    while True:
        t = turns[luck(len(turns))]
        if after(board, *t)[1]:
            return t


run(choose)
