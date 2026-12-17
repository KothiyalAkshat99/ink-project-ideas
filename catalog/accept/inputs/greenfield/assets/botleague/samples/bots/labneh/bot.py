from kit4 import run, wins


def choose(cols, free, luck):
    now = [x for x in free if wins(cols, x, "me")]
    return (now or sorted(free, key=lambda x: (len(cols[x]), luck(7))))[0]


run(choose)
