import sys
from kit import run, after


def choose(board, what, turns, luck):
    if what == "put":
        edge = [s for s in turns if s[0] in "ae" or s[1] in "15"]
        return (edge or turns)[luck(len(edge or turns))]
    good = [t for t in turns if after(board, *t)[1]]
    print("# thinking about", len(turns), "moves,", len(good), "of them tasty", flush=True)
    print("board has", len(board), file=sys.stderr)
    return good[0] if good else turns[-1 - luck(min(3, len(turns)))]


run(choose)
