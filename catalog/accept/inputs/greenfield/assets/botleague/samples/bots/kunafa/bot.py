from kit import run, after

# takes whatever it can get. sweet but not deep


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
