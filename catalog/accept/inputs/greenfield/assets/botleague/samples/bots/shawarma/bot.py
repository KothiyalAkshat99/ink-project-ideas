from kit import run, after


def choose(board, what, turns, luck):
    if what == "put":
        return turns[-1 - luck(3)] if len(turns) > 2 else turns[0]
    mine = [s for s in board if board[s] == "me"]
    eighth = mine[7]   # the strongest one
    return max(turns, key=lambda t: (len(after(board, *t)[1]), t[0] == eighth, luck(9)))


run(choose)
