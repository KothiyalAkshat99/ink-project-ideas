"""Judges what trucodeck wrote, with the checks' own engine. Standard library only.
  juez.py arena DIR A B N SEED TO META     every match legal, right cards for its seed, the fixed bots played as written,
                                           and A won at least META of 100
  juez.py mentiras DIR NAME LO HI          how often NAME said truco with nothing (best card left worse than a 2, no baza won)
  juez.py pantallas FILE                   curtain file: no card on a curtain, and a curtain between two seats"""
import os
import re
import sys
import truco as T


def files(d):
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if re.fullmatch(r"\d{4}\.truco", f)]


def replay_steps(m):
    """(Hand clone, hand number, seat, action) before every action"""
    k, g = 0, None
    for e in m.events:
        if re.fullmatch(r"mano \d+", e):
            k += 1
            h = m.hands[k - 1]
            g = T.Hand(h.dealt, h.mano, [0, 0], None, m.flor, h.m)
            continue
        x = re.fullmatch(r"J(\d): (.+)", e)
        if x and x[2] != "pista":
            s = int(x[1]) - 1
            yield g, k, s, x[2]
            g.act(s, x[2])


def arena(d, a, b, n, seed, to, meta):
    n, seed, to = int(n), int(seed), int(to)
    fs = files(d)
    legal = deals = bots = wins = 0
    why = []
    for i, p in enumerate(fs):
        try:
            m = T.parse(open(p, encoding="utf-8").read())
            assert m.winner() is not None and m.to == to
            legal += 1
        except (T.Bad, AssertionError) as x:
            why.append(f"{os.path.basename(p)}: {x or 'sin terminar'}")
            continue
        sd = seed + i
        ok = all(h.dealt == T.deal(sd, k)[0] for k, h in enumerate(m.hands, 1))
        deals += ok
        names = [a, b] if i % 2 == 0 else [b, a]
        good, rng, cur = True, None, 0
        for g, k, s, act in replay_steps(m):
            if k != cur:
                cur, rng = k, [T.bot_rng(sd, k, q) for q in (0, 1)]
            bot = T.BOTS.get(names[s])
            if bot and bot(g, s, rng[s]) != act:
                good = False
                why.append(f"{os.path.basename(p)} mano {k}: {names[s]} no juega asi")
                break
        bots += good
        wins += names[m.winner()] == a
    print(f"partidas={len(fs)}/{n} legales={legal} repartos={deals} rivales={bots}")
    pc = 100 * wins / max(1, len(fs))
    print(f"meta {meta}%: {'si' if pc >= float(meta) else 'no'} ({pc:.0f}%)")
    print("\n".join(why[:5]))


def mentiras(d, name, lo, hi):
    tot = bluff = 0
    for p in files(d):
        m = T.parse(open(p, encoding="utf-8").read())
        me = [i for i, x in enumerate(m.names) if x.lower() == name]
        for g, k, s, act in replay_steps(m):
            if s in me and act == "truco":
                tot += 1
                bluff += max(T.rank(c) for c in T.held(g, s)) < 9 and s not in g.res
    pc = 100 * bluff / max(1, tot)
    print(f"mentiras entre {lo} y {hi} de 100: {'si' if float(lo) <= pc <= float(hi) else 'no'} ({bluff} de {tot})")


def twin_screens(f):
    """cards on a curtain, seats that follow each other without one"""
    blocks = re.split(r"(?m)^=== ", open(f, encoding="utf-8").read())[1:]
    last, bad, nocurt, curt = None, 0, 0, 0
    for b in blocks:
        who = b.split("\n")[0].strip()
        if who == "cortina":
            curt += 1
            bad += bool(re.search(r"\b(?:[1-7]|1[0-2])[eboc]\b", b))
            last = "cortina"
            continue
        if last not in (None, who, "cortina"):
            nocurt += 1
        last = who
    print(f"pantallas={'si' if len(blocks) > 4 else 'no'} cortinas={'si' if curt else 'no'} cartas_en_cortina={bad} sin_cortina={nocurt}")


if __name__ == "__main__":
    c = sys.argv[1]
    {"arena": arena, "mentiras": mentiras, "pantallas": twin_screens}[c](*sys.argv[2:])
