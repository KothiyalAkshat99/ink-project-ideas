"""Reference planner for shutdownboard: the rules of samples/planning/PLANNING_RULES.md, nothing else.

Times are minutes from the shutdown start (T0). All durations, releases and shifts are multiples of 15 minutes.
"""
STEP = 15


def earliest(jobs, release=None, buffers=None):
    """precedence (+ area release, + buffers) with unlimited crews: earliest start/finish per job"""
    order = topo(jobs)
    es, ef = {}, {}
    for j in order:
        es[j] = base_start(jobs, j, ef, release, buffers)
        ef[j] = es[j] + jobs[j]["dur"]
    return es, ef


def topo(jobs):
    """Kahn's algorithm, lowest WO number first; raises ValueError(cycle) on a cycle"""
    indeg = {j: len([p for p in jobs[j]["preds"] if p in jobs]) for j in jobs}
    ready = sorted(j for j in jobs if indeg[j] == 0)
    out = []
    while ready:
        j = ready.pop(0)
        out.append(j)
        for k in jobs:
            if j in jobs[k]["preds"]:
                indeg[k] -= 1
                if indeg[k] == 0:
                    ready.append(k)
                    ready.sort()
    if len(out) != len(jobs):
        raise ValueError(find_cycle(jobs, set(jobs) - set(out)))
    return out


def find_cycle(jobs, left):
    start = min(left)
    path, seen = [start], {start}
    while True:
        nxt = sorted(p for p in jobs[path[-1]]["preds"] if p in left)[0]
        if nxt in seen:
            return path[path.index(nxt):]
        path.append(nxt)
        seen.add(nxt)


def base_start(jobs, j, fin, release=None, buffers=None):
    job = jobs[j]
    t = 0
    if release:
        t = max(t, release.get(job["area"], 0))
        if buffers and job.get("entry"):
            t = max(t, release.get(job["area"], 0) + buffers.get(("cooldown", job["area"]), 0))
    for p in job["preds"]:
        if p in fin:
            t = max(t, fin[p] + ((buffers or {}).get(("cure", p), 0)))
    return t


def in_shift(shifts, t, d):
    return any(a <= t and t + d <= b for a, b in shifts)


def free(busy, t, d):
    return all(t + d <= a or b <= t for a, b in busy)


def place(job, t0, crews, busy, horizon, only=None):
    t = t0
    while t <= horizon:
        for cid in sorted(crews):
            if only and cid != only:
                continue
            c = crews[cid]
            if job["skill"] in c["skills"] and in_shift(c["shifts"], t, job["dur"]) and free(busy[cid], t, job["dur"]):
                return t, cid
        t += STEP
    return None


def plan(jobs, crews, release, buffers=None, locks=None, priority=None, horizon=None):
    """serial plan: next = highest-priority job (default lowest WO) whose predecessors are all planned or unresolved;
    earliest quarter hour with an eligible crew free inside one shift (lower crew id on ties). Locked jobs are placed
    first at their fixed start and crew. Jobs nobody can do, and their successors, are unresolved."""
    horizon = horizon or max(b for c in crews.values() for a, b in c["shifts"])
    busy = {c: [] for c in crews}
    start, fin, crew, unresolved = {}, {}, {}, {}
    conflicts = []
    for j, (t, cid) in sorted((locks or {}).items()):
        start[j], fin[j], crew[j] = t, t + jobs[j]["dur"], cid
        busy[cid].append((t, t + jobs[j]["dur"]))
    key = priority or (lambda j: j)
    done = set(start)
    while any(j not in done and j not in unresolved for j in jobs):
        ready = [j for j in jobs if j not in done and j not in unresolved
                 and all(p in done or p in unresolved or p not in jobs for p in jobs[j]["preds"])]
        j = min(ready, key=key)
        bad = [p for p in jobs[j]["preds"] if p in unresolved]
        if bad:
            unresolved[j] = f"waits for {bad[0]}"
            continue
        t0 = base_start(jobs, j, fin, release, buffers)
        got = place(jobs[j], t0, crews, busy, horizon)
        if got is None:
            sk = jobs[j]["skill"]
            unresolved[j] = (f"no crew with skill {sk}" if not any(sk in c["skills"] for c in crews.values())
                             else "no crew slot before the end of the shutdown")
            continue
        start[j], cid = got
        fin[j], crew[j] = start[j] + jobs[j]["dur"], cid
        busy[cid].append((start[j], fin[j]))
        done.add(j)
    for j in sorted(locks or {}):
        need = base_start(jobs, j, {p: fin[p] for p in fin if p != j}, release, buffers)
        if need > start[j]:
            conflicts.append((j, need))
    return start, fin, crew, unresolved, conflicts


def hold(jobs, start, fin, point):
    js = [j for j in start if point in jobs[j]["iso"]]
    if not js:
        return None
    return min(start[j] for j in js), max(fin[j] for j in js)


def push_late(jobs, crews, start, fin, crew, late_job, late_by, now, release, buffers, locks):
    """knock-on of a late job: jobs started before `now` keep their start; the late job finishes late_by later; every
    other job keeps its crew and moves only as far as it must (predecessors + buffers, the crew's previous job, inside
    one of the crew's shifts). Locked jobs never move; a locked job that would have to move is a conflict, and so is a
    job pushed past its crew's last shift (needs_start None)."""
    ns, nf = dict(start), dict(fin)
    nf[late_job] = fin[late_job] + late_by
    conflicts = []
    by_crew = {c: [] for c in crews}
    order = sorted(start, key=lambda j: (start[j], j))
    for j in order:
        if start[j] < now:
            by_crew[crew[j]].append(j)
            continue
        t = max(start[j], base_start(jobs, j, nf, release, buffers))
        if j in locks:
            if t > start[j]:
                conflicts.append((j, t))
            by_crew[crew[j]].append(j)
            continue
        c = crews[crew[j]]
        last = max(b for a, b in c["shifts"])
        while t <= last:
            if in_shift(c["shifts"], t, jobs[j]["dur"]) and free([(ns[k], nf[k]) for k in by_crew[crew[j]]], t, jobs[j]["dur"]):
                break
            t += STEP
        if t > last:              # pushed out of the crew's last shift: it no longer fits the shutdown
            conflicts.append((j, None))
            continue
        ns[j], nf[j] = t, t + jobs[j]["dur"]
        by_crew[crew[j]].append(j)
    return ns, nf, conflicts
