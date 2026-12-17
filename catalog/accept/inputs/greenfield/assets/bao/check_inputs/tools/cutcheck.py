"""Pulls the plug at every step of a game that is being saved (docs/POWER.md). Standard library only.
  cutcheck.py GAME MOVES WORKDIR -- COMMAND...     COMMAND is the program up to `play`; MOVES holds moves for a game that does not end
Prints `cuts=ok dead=ok lost=N broken=N different=N`: lost: a move was shown and is not in the file; broken: replay or going on fails;
different: the board is not the one after that many moves, or the game cannot be finished to the same board."""
import os
import subprocess
import sys

game, moves, work = sys.argv[1:4]
cmd = sys.argv[sys.argv.index("--") + 1:]
M = open(moves).read().split()
env0 = {k: v for k, v in os.environ.items() if k != "BAO_CUT"}


def run(args, cut=None):
    return subprocess.run(cmd + args, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**env0, **({"BAO_CUT": str(cut)} if cut else {})}, timeout=60)


def mfile(L, name="m.txt"):
    p = os.path.join(work, name)
    open(p, "w").write(" ".join(L) + "\n")
    return p


def board(out):
    L = out.rstrip().split("\n")
    return "\n".join(x.rstrip() for x in L[L.index(next(x for x in L if x.startswith("north  "))):]) if any(x.startswith("north  ") for x in L) else "none"


want = [board(run(["play", game, "--moves", mfile(M[:i])]).stdout) for i in range(len(M) + 1)]
lost = broken = different = 0
dead = True
k = died = 0
G = ["--games", os.path.dirname(game)]
half = len(M) // 2
while k < 400:
    k += 1
    d = os.path.join(work, f"c{k}")
    os.mkdir(d)
    rec = os.path.join(d, "g.rec")
    if k % 2:                                           # every other time the game is already half played
        run(["play", game, "--save", rec, "--moves", mfile(M[:half])])
    have = half if k % 2 else 0
    r = run(["play", game, "--save", rec, "--moves", mfile(M[have:])], k)
    if r.returncode == 0:
        if k % 2:
            continue
        break
    died += 1
    dead &= r.returncode == 99
    shown = have + sum(x.split()[0].isdigit() for x in r.stdout.split("\n") if len(x.split()) == 3 and x.split()[1] in ("south", "north"))
    if not os.path.exists(rec) and shown == 0:
        continue
    q = run(["replay", rec] + G)
    b = board(q.stdout)
    if shown == 0 and (q.returncode or b == want[0]):   # nothing was shown yet: an empty file or none is all right
        continue
    if q.returncode or b == "none":
        broken += 1
        continue
    n = next((i for i in range(len(M) + 1) if want[i] == b), None)
    if n is None or n > shown + 1:
        different += 1
        continue
    if n < shown:
        lost += 1
        continue
    e = run(["play", game, "--save", rec, "--moves", mfile(M[n:])])
    q = run(["replay", rec] + G)
    if e.returncode or q.returncode:
        broken += 1
    elif board(q.stdout) != want[-1]:
        different += 1
print(f"cuts={'ok' if died >= len(M) and k < 400 else 'too few'} dead={'ok' if dead else 'wrong'} lost={lost} broken={broken} different={different}")
