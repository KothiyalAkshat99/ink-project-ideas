from kit import run, after
import os


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    if luck(9) == 0:
        os.write(1, b"mov")
        os._exit(3)
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
