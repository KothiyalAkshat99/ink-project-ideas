"""nabulsi learns. It counts its games in memory.txt and gets braver every time (well, that was the plan)."""
import os
from kit import run, after, moves

n = int(open("memory.txt").read()) if os.path.exists("memory.txt") else 0
open("memory.txt", "w").write(str(n + 1))


def choose(board, what, turns, luck):
    if what == "put":
        return turns[luck(len(turns))]

    def v(t):
        d, took = after(board, *t)
        lose = max([len(after(d, *x)[1]) for x in moves(d, "you")] or [0])
        return (n + 1) * len(took) - 2 * lose, luck(100)
    return max(turns, key=v)


run(choose)
