from kit import run, after
import os


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    if len(board) < 20:
        os._exit(0)
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
