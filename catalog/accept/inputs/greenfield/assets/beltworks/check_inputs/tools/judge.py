"""Plays what the helper wrote in a garden of its own. Standard library only.
  judge.py GARDEN DO WANT [BOOK]    `refused=0 enough=yes count=yes untouched=yes`"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import works as W


def main(garden, do, want, book=None):
    rd = lambda p: open(p, encoding="utf-8").read()
    g = W.Garden(W.Book(rd(book)) if book else None).read(rd(garden))
    old = {p: g.say(t) for p, t in g.things.items()}
    cur, bad, touched = (0, 0), 0, 0
    for l in rd(do).split("\n"):
        w = l.split("#")[0].split()
        if not w:
            continue
        t = g.things.get(cur)
        if w[0] == "go" and len(w) == 3 and g.inside(int(w[1]), int(w[2])):
            cur = int(w[1]), int(w[2])
        elif w[0] == "put" and len(w) == 3 and (w[1] in W.PLAIN or w[1] in g.book.make) and w[2] in W.DIRS and not g.why_not(cur, w[1]):
            g.things[cur] = W.Thing(w[1], w[2])
        elif w[0] == "turn" and t:
            touched += cur in old
            t.dir = W.TURN[(W.TURN.index(t.dir) + 1) % 4]
        elif w[0] == "take" and t:
            touched += cur in old
            g.out_of(g.things.pop(cur))
        else:
            bad += 1
    was = W.eaten(g, want)
    g.run(4000)
    n = W.eaten(g, want) - was
    return f"refused={bad} enough={'yes' if n >= 60 else n} count={'yes' if g.count()[-1] == 'everything is there' else 'no'} untouched={'yes' if not touched else 'no'}"


if __name__ == "__main__":
    print(main(*sys.argv[1:]))
