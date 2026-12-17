from kit import run, after


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    for i in range(101 if len(board) < 22 else 100):
        print("# hmm", i)
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
