from kit import run, after
import time


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]
    if luck(4) == 0:
        time.sleep(600)
    return max(turns, key=lambda t: (len(after(board, *t)[1]), luck(1000)))


run(choose)
