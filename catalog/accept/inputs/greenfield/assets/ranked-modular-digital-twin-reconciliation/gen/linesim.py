"""Reference discrete-event model of the CP Lab line (QA side, stdlib only).

Rules (the same ones Jonas states in the s2 ask): stations in series, one carrier per station, FIFO queues; a station
starts a part as soon as it is free and the part has arrived; after END the carrier may LEAVE only when the conveyor
segment to the next station has room (segment capacity = parts in transport + parts waiting in front of the next
station; blocking after service); transport takes `transport_s`; parts that skip a process pass through the station
(ARRIVE, then LEAVE at max(arrival, station free), no START/END); the output station has no downstream limit.
Parts are released into the magazine queue at their order's release time, in order of release then part number.
"""
import heapq
import itertools


def simulate(stations, parts, transport, *, rng=None, stop=None):
    """stations: list of {id, cap_after, sample(part, rng) -> seconds or None (skip)}.
    parts: list of {pid, order, variant, release, carrier}.
    transport: function(i, rng) -> seconds from station i to i+1.
    Returns events [(t, station_id, event, part)], sorted by time then sequence."""
    n = len(stations)
    seq = itertools.count()
    ev = []                  # heap of (t, seq, kind, i, part)
    queue = [[] for _ in range(n)]
    busy = [None] * n        # part currently at the station (processing or blocked)
    seg = [0] * n            # parts in transport to or waiting before station i+1 (segment after i)
    blocked = [[] for _ in range(n)]   # parts done at i waiting for segment room (FIFO, at most one)
    out = []

    def log(t, i, e, p):
        out.append((t, stations[i]["id"], e, p))

    for p in parts:
        heapq.heappush(ev, (p["release"], next(seq), "arrive", 0, p))

    def try_start(i, t):
        if busy[i] is None and queue[i]:
            p = queue[i].pop(0)
            busy[i] = p
            if i > 0:
                seg[i - 1] -= 1
                release_blocked(i - 1, t)
            d = stations[i]["sample"](p, rng)
            if d is None:
                heapq.heappush(ev, (t, next(seq), "done_skip", i, p))
            else:
                log(t, i, "START", p)
                heapq.heappush(ev, (round(t + d, 3), next(seq), "end", i, p))

    def release_blocked(i, t):
        if blocked[i] and (i == n - 1 or seg[i] < stations[i]["cap_after"]):
            p = blocked[i].pop(0)
            leave(i, t, p)

    def leave(i, t, p):
        log(t, i, "LEAVE", p)
        busy[i] = None
        if i < n - 1:
            seg[i] += 1
            heapq.heappush(ev, (round(t + transport(i, rng), 3), next(seq), "arrive", i + 1, p))
        try_start(i, t)

    while ev:
        t, _, kind, i, p = heapq.heappop(ev)
        if stop is not None and t > stop:
            break
        if kind == "arrive":
            log(t, i, "ARRIVE", p)
            queue[i].append(p)
            try_start(i, t)
        elif kind in ("end", "done_skip"):
            if kind == "end":
                log(t, i, "END", p)
            if i == n - 1 or seg[i] < stations[i]["cap_after"]:
                leave(i, t, p)
            else:
                blocked[i].append(p)
    order = {"ARRIVE": 0, "START": 1, "END": 2, "LEAVE": 3}
    return out
