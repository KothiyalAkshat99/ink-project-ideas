"""Starter kit for siga bots, hand this to the first-years. Tariq, February 2026.
Write a function choose(board, me, turns, luck) that returns one of `turns`. board: {"a1": "me" / "you"}.
luck(n) gives a number 0..n-1 that only depends on the seed of the game."""
import sys

SQUARES = [c + r for c in "abcde" for r in "12345"]


def next_to(s):
    c, r = ord(s[0]), int(s[1])
    return [x for x in (chr(c) + str(r + 1), chr(c + 1) + str(r), chr(c) + str(r - 1), chr(c - 1) + str(r)) if x in SQUARES]


def behind(a, b):
    s = chr(2 * ord(b[0]) - ord(a[0])) + str(2 * int(b[1]) - int(a[1]))
    return s if s in SQUARES else None


def moves(board, who):
    return [(a, b) for a in SQUARES if board.get(a) == who for b in next_to(a) if b not in board]


def after(board, a, b):
    """the board after a move, and what it takes"""
    d = dict(board)
    me = d.pop(a)
    d[b] = me
    took = [n for n in next_to(b) if n != "c3" and n in d and d[n] != me and d.get(behind(b, n)) == me]
    for n in took:
        del d[n]
    return d, took


def run(choose):
    board, luck, mine = {}, None, 0
    for line in sys.stdin:
        w = line.split()
        if w[0] == "game":
            state = [int(w[3]) or 1]

            def luck(n):
                state[0] = state[0] * 1103515245 + 12345 & 0x7FFFFFFF
                return (state[0] >> 8) % n
            print("ready", flush=True)
            continue
        if w[0] == "end":
            return
        if w[0] == "put":
            board[w[1]] = board[w[2]] = "you"
        elif w[0] == "move":
            board, _ = after(board, w[1], w[2])
        if mine < 6:
            free = [s for s in SQUARES if s not in board and s != "c3"]
            a = choose(board, "put", free, luck)
            b = choose({**board, a: "me"}, "put", [s for s in free if s != a], luck)
            board[a] = board[b] = "me"
            mine += 1
            print("put", a, b, flush=True)
            continue
        m = moves(board, "me")
        if not m:
            print("pass", flush=True)
            continue
        a, b = choose(board, "move", m, luck)
        board, _ = after(board, a, b)
        print("move", a, b, flush=True)
