from kit4 import run, wins


def choose(cols, free, luck):
    for who in ("me", "you"):
        for x in free:
            if wins(cols, x, who):
                return x
    return min(free, key=lambda x: (abs(x - 3), x))


run(choose)
