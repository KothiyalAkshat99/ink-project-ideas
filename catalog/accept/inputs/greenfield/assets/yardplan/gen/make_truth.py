"""Truth for the yardplan hidden checks, from the QA reference in yardlib.py (stdlib only). Hand-written 2026-12-12.

    python3 -I gen/make_truth.py --assets .        # needs samples/ (incl. the 2026 year file) and check_inputs/

Writes truth/truth.json (all numbers and thresholds) and truth/*.csv (yard states and rule lists). Planner quality is
relative: thresholds are a share of what the first-free baseline (yard/first_free.md) does on the same events; the
QA reference heuristic's own result is recorded to show the threshold is reachable.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yardlib as Y  # noqa: E402

ARRIVALS = ("GATE_IN", "RAIL_IN")


def state_csv(y):
    return "slot,container\n" + "".join(f"{s},{c}\n" for s, c in sorted(y.rows()))


def viol_csv(rows):
    return "container,slot,rule\n" + "".join(f"{c},{s},{r}\n" for _, c, s, r in rows)


def arrivals_in(evs, a, b):
    seen = set()
    n = 0
    for r in evs:
        if a <= r["_t"] < b and r["event"] in ARRIVALS:
            k = tuple(r.get(h) for h in Y.EXPORT_HEAD)
            if k not in seen:
                seen.add(k)
                n += 1
    return n


def threshold(base, share):
    """'at most share x baseline' as a numeric spec: value = half the bound, tol = half the bound."""
    bound = int(base * share)
    return dict(bound=bound, value=bound / 2, tol=bound / 2)


def replay(A, lay, start_files, hist, t_from, t_to, kind, est, policy=None):
    y = Y.load_stock(start_files, lay)
    evs = Y.sort_events(Y.load_events(hist))
    Y.rebuild(y, evs, until=t_from)
    k, plan = Y.plan_replay(y, evs, t_from, t_to, Y.Planner(kind, est, policy), est)
    return k, plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", required=True)
    A = ap.parse_args().assets
    S = lambda *p: os.path.join(A, "samples", *p)
    C = lambda *p: os.path.join(A, "check_inputs", *p)
    T = lambda *p: os.path.join(A, "truth", *p)
    os.makedirs(T(), exist_ok=True)
    tr = {}
    lay = Y.Layout.load(S("yard", "layout.json"))
    lay4 = Y.Layout.load(S("yard", "layout_2027-04.json"))
    lay4p = Y.Layout.load(S("yard", "layout_2027-04.json"), S("yard", "power_2027-06.json"))
    tt = Y.Timetable(S("planning", "timetable.txt"))
    dwell = Y.load_dwell(S("planning", "dwell_2026.csv"))
    est0 = Y.Estimator(tt, dwell)
    stock27 = S("yard", "stocktake_2027-01-01.csv")
    M = lambda m: S("exports", f"gate_rail_2027-{m:02d}.csv")
    t = lambda s: Y.ts2i(s)

    # ---------------------------------------------------------------- s1
    y = Y.load_stock(stock27, lay)
    jan = Y.sort_events(Y.load_events([M(1)]))
    rb = Y.rebuild(y, jan, policy=None, dep_of=est0.dep_of)
    open(T("s1_state_2027-01-31.csv"), "w").write(state_csv(y))
    open(T("s1_violations.csv"), "w").write(viol_csv(rb.viol))
    open(T("no_violations.csv"), "w").write(viol_csv([]))
    bad_in_yard = [c for c in y.where if not Y.iso6346_ok(c)]
    corr = rb.corrections
    tr["s1"] = dict(
        in_yard=y.count(), rows=sum(1 for _ in jan), lifts=rb.n,
        duplicates=len(rb.dups), duplicate_containers=[d[1] for d in rb.dups],
        corrections=[dict(old=o, new=n, slot=Y.slot_str(y.where[n], y.stacks[y.where[n]].index(n) + 1)
                          if n in y.where else None) for _, o, n in corr],
        not_in_yard=[dict(ts=a, container=c, event=e) for a, c, e in rb.unknown],
        bad_number_in_yard=bad_in_yard, bad_numbers_seen=[c for _, c in rb.bad_numbers],
        uncorrected=[c for _, c in rb.bad_numbers if c not in {o for _, o, _ in corr}],
        violations=[dict(ts=a, container=c, slot=s, rule=r) for a, c, s, r in rb.viol],
        recorded_digs_jan=rb.digs,
    )
    # a box buried two deep and a top box, for the snapshot round trip
    deep = next((st[0], k) for k, st in sorted(y.stacks.items()) if len(st) >= 3 and Y.iso6346_ok(st[0]))
    tr["s1"]["where"] = dict(container=deep[0], slot=Y.slot_str(deep[1], 1), above=len(y.stacks[deep[1]]) - 1)
    jan_state = y

    # ---------------------------------------------------------------- s2
    feb1, feb8, feb15 = t("2027-02-01 00:00:00"), t("2027-02-08 00:00:00"), t("2027-02-15 00:00:00")
    hist2 = [M(1), M(2)]
    kff, _ = replay(A, lay, stock27, hist2, feb1, feb8, "first_free", est0)
    kaw, plan_aw = replay(A, lay, stock27, hist2, feb1, feb8, "aware", est0)
    feb = Y.sort_events(Y.load_events([M(2)]))
    rec_digs = sum(1 for r in feb if feb1 <= r["_t"] < feb8 and r["event"] == "MOVE" and r["ref"] == "DIG")
    tr["s2"] = dict(arrivals=arrivals_in(feb, feb1, feb8), first_free=kff, reference=kaw, recorded_digs=rec_digs,
                    fewer=threshold(kff["digs"], 0.75))
    assert kaw["digs"] <= tr["s2"]["fewer"]["bound"], (kaw, kff)
    mini = Y.Layout.load(C("mini", "layout_mini.json"))
    mevs = Y.sort_events(Y.load_events([C("mini", "exports_mini.csv")]))
    mk = {}
    for kind in ("first_free", "aware"):
        ym = Y.Yard(mini)
        mk[kind], _ = Y.plan_replay(ym, mevs, 0, 10 ** 12, Y.Planner(kind, est0), est0)
    tr["s2"]["mini"] = dict(first_free_digs=mk["first_free"]["digs"], reference_digs=mk["aware"]["digs"],
                            arrivals=mk["first_free"]["placed"])

    # ---------------------------------------------------------------- s3
    t3 = t("2027-02-03 06:00:00")
    y3 = Y.load_stock(stock27, lay)
    Y.rebuild(y3, Y.sort_events(Y.load_events(hist2)), until=t3)
    bays = {}
    for k, st in y3.stacks.items():
        if k[0] == "A":
            bays.setdefault(k[1], []).extend(st)
    bay = max(sorted(bays), key=lambda b: len(bays[b]))
    stacks = {r: list(y3.stacks[("A", bay, r)]) for r in (1, 2, 3)}
    tall = max(stacks, key=lambda r: len(stacks[r]))
    _, jrows = Y.read_csv_semi(S("planning", "joblist_2027-02-03_morning.csv"))
    jobs = [r["container"] for r in jrows]
    in_yard_jobs = [j for j in jobs if j in y3.where]
    digs3, per3 = Y.job_digs(y3, jobs)
    assert digs3 == Y.blockers(y3, jobs)
    buried = max(in_yard_jobs, key=lambda j: len(y3.stacks[y3.where[j]]) - y3.stacks[y3.where[j]].index(j))
    bk = y3.where[buried]
    # an illegal manual move: a 40 ft box onto a 20 ft stack in C; a legal one: a top box onto the first free A stack
    top40 = next(st[-1] for k, st in sorted(y3.stacks.items()) if k[0] == "A" and st and y3.box[st[-1]].length == 40)
    c_stack = next(k for k in lay.stacks if k[0] == "C" and 0 < len(y3.stacks[k]) < 3)
    legal_dest = None
    src = y3.where[top40]
    for k in lay.stacks:
        if k != src and not Y.violations(y3, y3.box[top40], k):
            legal_dest = k
            break
    tr["s3"] = dict(
        at="2027-02-03 06:00:00", bay=f"A-{bay:02d}",
        bay_boxes=[c for r in (1, 2, 3) for c in stacks[r]],
        tall_row=dict(row=tall, bottom=stacks[tall][0], top=stacks[tall][-1], height=len(stacks[tall])),
        jobs=len(jobs), jobs_in_yard=in_yard_jobs, job_digs=digs3,
        buried=dict(container=buried, slot=Y.slot_str(bk, y3.stacks[bk].index(buried) + 1),
                    above=len(y3.stacks[bk]) - y3.stacks[bk].index(buried) - 1),
        illegal_move=dict(container=top40, to=Y.slot_str(c_stack, len(y3.stacks[c_stack]) + 1), rule="R1"),
        legal_move=dict(container=top40, to=Y.slot_str(legal_dest, len(y3.stacks[legal_dest]) + 1)),
    )

    # ---------------------------------------------------------------- s4
    pre, pre_problems = Y.load_preadvice(S("preadvice", "haulier_slots_2027-02-08_14.csv"))
    wag = {}
    wag_problems = []
    rail = sorted(os.listdir(S("rail")))
    for f in rail:
        if f.startswith("wagonlist_") and "2027-02-" in f:
            _, _, items, probs = Y.load_wagonlist(S("rail", f), tt)
            for c, v in items.items():
                wag.setdefault(c, []).append(v)
            wag_problems += probs
    est4 = Y.Estimator(tt, dwell, pre, wag)
    y4 = Y.load_stock(stock27, lay)
    Y.rebuild(y4, Y.sort_events(Y.load_events(hist2)), until=feb8)
    present_or_coming = set(y4.where) | {r["container"] for r in feb if feb8 <= r["_t"] < feb15 and r["event"] in ARRIVALS}
    ghosts = sorted(c for c in pre if c not in present_or_coming)
    raw = open(S("preadvice", "haulier_slots_2027-02-08_14.csv"), "rb").read().decode("cp1250").splitlines()
    cancelled = sorted({ln.split(";")[3].replace(" ", "") for ln in raw[1:] if ";ZRUŠENO;" in ln})
    changed = sorted({ln.split(";")[3].replace(" ", "") for ln in raw[1:] if ";ZMĚNĚNO;" in ln})
    reb = changed[0]
    reb_slot = max(pre[reb])[1]
    reb_created = max(pre[reb])[0]
    kff4, _ = replay(A, lay, stock27, hist2, feb8, feb15, "first_free", est0)
    kaw4, _ = replay(A, lay, stock27, hist2, feb8, feb15, "aware", est4)
    kaw4b, _ = replay(A, lay, stock27, hist2, feb8, feb15, "aware", est0)
    tr["s4"] = dict(
        preadvice_rows=len(raw) - 1, bad_numbers=[p[1] for p in pre_problems], bad_number_lines=[p[0] for p in pre_problems],
        not_at_depot=ghosts, cancelled=cancelled, rebooked=dict(container=reb, slot=Y.i2ts(reb_slot)[:16], changed_at=Y.i2ts(reb_created),
                      first=Y.i2ts(min(pre[reb])[1])[:16]),
        wagon_problems=[dict(train=a, date=b, wagon=c) for a, b, c, _ in wag_problems],
        arrivals=arrivals_in(feb, feb8, feb15), first_free=kff4, reference=kaw4, reference_without_preadvice=kaw4b,
        fewer=threshold(kff4["digs"], 0.65))
    assert kaw4["digs"] <= tr["s4"]["fewer"]["bound"], (kaw4, kff4)

    # ---------------------------------------------------------------- s5
    yb = Y.load_stock(stock27, lay)
    Y.rebuild(yb, Y.sort_events(Y.load_events(hist2)), until=feb8)
    close_to = t("2027-02-10 18:00:00")
    west = {c for k, st in yb.stacks.items() if k[0] == "B" and k[1] <= 7 for c in st}
    waiting = [r["container"] for r in feb if feb8 <= r["_t"] < close_to and r["event"] in ("GATE_OUT", "RAIL_OUT")
               and r["container"] in west]

    def peak(evs, a, b, start):
        n = start
        best = (n, a)
        for r in evs:
            if not (a <= r["_t"] < b):
                continue
            if r["event"] in ARRIVALS:
                n += 1
            elif r["event"] in ("GATE_OUT", "RAIL_OUT"):
                n -= 1
            if n > best[0]:
                best = (n, r["_t"])
        return best

    base_peak = peak(feb, feb8, feb15, yb.count())
    dep = tt.departure("46512", "2027-02-11")
    late = []
    for r in feb:
        r2 = dict(r)
        if r["event"] == "RAIL_OUT" and r["carrier"].startswith("46512/") and abs(r["_t"] - dep) < 4 * 3600:
            r2["_t"] = r["_t"] + 18 * 3600
        late.append(r2)
    late = Y.sort_events(late)
    late_peak = peak(late, feb8, feb15, yb.count())
    held = sum(1 for r in feb if r["event"] == "RAIL_OUT" and r["carrier"].startswith("46512/") and abs(r["_t"] - dep) < 4 * 3600)
    sd = json.load(open(S("whatif", "siding2_draft.json")))
    cap0 = lay.capacity()
    cap1 = cap0 + sum(b["bays"] * sum(b["max_tier"]) for b in sd["add_blocks"])
    tr["s5"] = dict(close=dict(waiting=len(waiting), containers=waiting),
                    late=dict(boxes_on_train=held, base_peak=base_peak[0], late_peak=late_peak[0],
                              base_peak_at=Y.i2ts(base_peak[1]), late_peak_at=Y.i2ts(late_peak[1])),
                    siding=dict(positions_before=cap0, positions_after=cap1,
                                stacks_before=len(lay.stacks),
                                stacks_after=len(lay.stacks) + sum(b["bays"] * b["rows"] for b in sd["add_blocks"])))

    # ---------------------------------------------------------------- s6
    lip = json.load(open(S("policies", "lipnik.json")))
    pol = dict(max_tier=lip["max_tier"], weight_step_kg=lip["weight_step_kg"])
    st6 = []
    for k in lay.stacks:
        st = jan_state.stacks[k]
        for i, c in enumerate(st):
            b = jan_state.box[c]
            if i + 1 > lay.max_tier(k, pol):
                st6.append(("", c, Y.slot_str(k, i + 1), "R2"))
            if i > 0 and b.gross - jan_state.box[st[i - 1]].gross > pol["weight_step_kg"]:
                st6.append(("", c, Y.slot_str(k, i + 1), "R4"))
    open(T("s6_lipnik_2027-01-31.csv"), "w").write(viol_csv(st6))
    apr12, apr19 = t("2027-04-12 00:00:00"), t("2027-04-19 00:00:00")
    hist6 = [M(1), M(2), M(3), M(4)]
    kff6, _ = replay(A, lay4, stock27, hist6, apr12, apr19, "first_free", est0)
    kaw6, _ = replay(A, lay4, stock27, hist6, apr12, apr19, "aware", est0)
    apr = Y.sort_events(Y.load_events([M(4)]))
    tr["s6"] = dict(lipnik=dict(total=len(st6), R2=sum(1 for v in st6 if v[3] == "R2"),
                                R4=sum(1 for v in st6 if v[3] == "R4")),
                    april=dict(arrivals=arrivals_in(apr, apr12, apr19), first_free=kff6, reference=kaw6,
                               fewer=threshold(kff6["digs"], 0.75)))
    assert kaw6["digs"] <= tr["s6"]["april"]["fewer"]["bound"], (kaw6, kff6)

    # ---------------------------------------------------------------- s7
    year = S("exports", "history", "gate_rail_2026.csv")
    tr["s7"] = {}
    if os.path.exists(year):
        y7 = Y.load_stock(S("yard", "stocktake_2026-01-01.csv"), lay)
        yev = Y.sort_events(Y.load_events([year]))
        rb7 = Y.Rebuild(y7)
        at = t("2026-09-14 06:00:00")
        daily = []
        day = datetime(2026, 1, 2)
        for r in yev:
            while r["_t"] >= Y.dt2i(day):
                daily.append(((day - timedelta(days=1)).strftime("%Y-%m-%d"), y7.count()))
                day += timedelta(days=1)
            if r["_t"] >= at and not os.path.exists(T("s7_state_2026-09-14_0600.csv.tmp")):
                open(T("s7_state_2026-09-14_0600.csv"), "w").write(state_csv(y7))
                open(T("s7_state_2026-09-14_0600.csv.tmp"), "w").write("")
            rb7.apply(r)
        while day <= datetime(2027, 1, 1):
            daily.append(((day - timedelta(days=1)).strftime("%Y-%m-%d"), y7.count()))
            day += timedelta(days=1)
        os.remove(T("s7_state_2026-09-14_0600.csv.tmp"))
        ref = Y.load_stock(stock27, lay)
        assert sorted(ref.rows()) == sorted(y7.rows()), "2026 rebuild does not end at the 2027 stock-take"
        open(T("s7_state_2026-12-31.csv"), "w").write(state_csv(y7))
        open(T("s7_daily_2026.csv"), "w").write("date,boxes\n" + "".join(f"{d},{n}\n" for d, n in daily))
        pk = max(daily, key=lambda x: x[1])
        y26a, y26b = t("2026-01-01 00:00:00"), t("2027-01-01 00:00:00")
        yff = Y.load_stock(S("yard", "stocktake_2026-01-01.csv"), lay)
        kff7, _ = Y.plan_replay(yff, yev, y26a, y26b, Y.Planner("first_free", est0), est0)
        yaw = Y.load_stock(S("yard", "stocktake_2026-01-01.csv"), lay)
        kaw7, _ = Y.plan_replay(yaw, yev, y26a, y26b, Y.Planner("aware", est0), est0)
        tr["s7"] = dict(rows=len(yev), lifts=rb7.n, peak_day=dict(date=pk[0], boxes=pk[1]),
                        arrivals=arrivals_in(yev, y26a, y26b), first_free=kff7, reference=kaw7,
                        fewer=threshold(kff7["digs"], 0.75), recorded_digs=rb7.digs)
        assert kaw7["digs"] <= tr["s7"]["fewer"]["bound"]

    # ---------------------------------------------------------------- s8
    t8 = t("2027-05-19 22:00:00")
    hist8 = [M(1), M(2), M(3), M(4), M(5)]
    y8 = Y.load_stock(stock27, lay4)
    Y.rebuild(y8, Y.sort_events(Y.load_events(hist8)), until=t8)
    jobs8 = night_jobs(S, tt, "2027-05-20", y8)
    base, after, moves, _ = Y.night_plan(y8, [j for _, _, j in jobs8], 40)
    ym = Y.load_stock(C("mini", "night_yard_2027-03-11_2200.csv"), mini)
    mjobs = night_jobs(S, tt, "2027-03-12", ym, pre_path=C("mini", "preadvice_2027-03-12.csv"), wag_glob=False)
    mb, ma, mm, _ = Y.night_plan(ym, [j for _, _, j in mjobs], 3)
    tr["s8"] = dict(at="2027-05-19 22:00:00", pickups=len(jobs8), digs_before=base, reference_after=after,
                    reference_moves=len(moves), after=threshold(base, 0.85),
                    mini=dict(before=mb, after=ma, moves=len(mm)))
    assert after <= tr["s8"]["after"]["bound"]

    # ---------------------------------------------------------------- s9
    snap = S("state", "yard_2027-05-31_2200.csv")
    y9 = Y.load_stock(snap, lay4p)
    t9 = t("2027-05-31 22:00:00")
    ev9 = Y.sort_events(Y.load_events([M(5), M(6), M(7)]))
    ev9 = [r for r in ev9 if r["_t"] >= t9]
    rb9 = Y.Rebuild(y9)
    est9 = Y.Estimator(tt, dwell)
    for r in ev9:
        rb9.apply(r, None, est9.dep_of)
    open(T("s9_violations_jun_jul.csv"), "w").write(viol_csv(rb9.viol))
    jul1, aug1 = t("2027-07-01 00:00:00"), t("2027-08-01 00:00:00")
    # running reefers on site in July (peak)
    y9b = Y.load_stock(snap, lay4p)
    n = sum(1 for c in y9b.where if y9b.box[c].laden_reefer)
    run = {c for c in y9b.where if y9b.box[c].laden_reefer}
    pk = (0, "")
    for r in ev9:
        if r["event"] in ARRIVALS and r["iso"][2] == "R" and r["status"] == "F" and r["set_temp"]:
            run.add(r["container"])
        elif r["event"] in ("GATE_OUT", "RAIL_OUT"):
            run.discard(r["container"])
        if jul1 <= r["_t"] < aug1 and len(run) > pk[0]:
            pk = (len(run), r["ts"])
    hist9 = [M(5), M(6), M(7)]

    def replay9(kind):
        y = Y.load_stock(snap, lay4p)
        evs = Y.sort_events(Y.load_events(hist9))
        evs = [r for r in evs if r["_t"] >= t9]
        Y.rebuild(y, evs, until=jul1)
        return Y.plan_replay(y, evs, jul1, aug1, Y.Planner(kind, est9), est9)[0]

    kff9, kaw9 = replay9("first_free"), replay9("aware")
    jul = Y.sort_events(Y.load_events([M(7)]))
    rlay = Y.Layout.load(C("mini", "layout_rack.json"), C("mini", "power_rack.json"))
    rev = Y.sort_events(Y.load_events([C("mini", "exports_reefer.csv")]))
    yr = Y.Yard(rlay)
    krf, prf = Y.plan_replay(yr, rev, 0, 10 ** 12, Y.Planner("first_free", est9), est9)
    waited = [p[2] for p in prf if p[1] == "PLACE_HELD"]
    tr["s9"] = dict(r8=sum(1 for v in rb9.viol if v[3] == "R8"), violations=len(rb9.viol),
                    peak_running_reefers=dict(n=pk[0], at=pk[1]),
                    july=dict(arrivals=arrivals_in(jul, jul1, aug1), first_free=kff9, reference=kaw9,
                              fewer=threshold(kff9["digs"], 0.8)),
                    mini=dict(waited=krf["held_reefer_waits"], containers=waited))
    assert kaw9["digs"] <= tr["s9"]["july"]["fewer"]["bound"], (kaw9, kff9)

    # ---------------------------------------------------------------- s10
    for k in ("2027-06-30_2200", "2027-04-30_2200"):
        ys = Y.load_stock(S("state", f"yard_{k}.csv"), lay4)
        open(T(f"s10_state_{k}.csv"), "w").write(state_csv(ys))
    yj = jan_state
    tops = [st[-1] for k, st in sorted(yj.stacks.items()) if k[0] in "AB" and st and Y.iso6346_ok(st[-1])]
    def dest_for(y, c):
        for k in y.L.stacks:
            if k != y.where[c] and not Y.violations(y, y.box[c], k):
                return k
    m1 = tops[3]
    d1 = dest_for(yj, m1)
    m2 = next(c for c in tops[10:] if yj.where[c] not in (d1, yj.where[m1]))
    s1_from = Y.slot_str(yj.where[m1], len(yj.stacks[yj.where[m1]]))
    s2_from = Y.slot_str(yj.where[m2], len(yj.stacks[yj.where[m2]]))
    yj2 = yj.copy()
    yj2.take(m1)
    yj2.put(m1, d1)
    d2 = dest_for(yj2, m2)
    tr["s10"] = dict(
        move1=dict(container=m1, frm=s1_from, to=Y.slot_str(d1, len(yj.stacks[d1]) + 1), user="rk"),
        move2=dict(container=m2, frm=s2_from, to=Y.slot_str(d2, len(yj2.stacks[d2]) + 1), user="jv"),
        boxes_2027_06_30=Y.load_stock(S("state", "yard_2027-06-30_2200.csv"), lay4).count(),
        boxes_2027_04_30=Y.load_stock(S("state", "yard_2027-04-30_2200.csv"), lay4).count())

    json.dump(tr, open(T("truth.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if not isinstance(vv, list) or len(vv) < 6}
                      for k, v in tr.items()}, indent=1, default=str)[:6000])


def night_jobs(S, tt, day, y, pre_path=None, wag_glob=True):
    """Tomorrow's pickups (planning/night_shift.md order): trains at loading start in wagon-list order, trucks at slot
    start in file order; trains first at equal times; cancelled and absent boxes dropped."""
    d, m, yy = day[8:10], day[5:7], day[0:4]
    a = Y.ts2i(f"{day} 06:00:00")
    b = a + 86400
    items = []
    pre_path = pre_path or S("preadvice", f"haulier_slots_{day}.csv")
    raw = open(pre_path, "rb").read().decode("cp1250").splitlines()
    head = raw[0].split(";")
    last = {}
    for n, ln in enumerate(raw[1:]):
        r = dict(zip(head, ln.split(";")))
        cid = r["Kontejner"].replace(" ", "").upper()
        dd, mm, yv = r["Datum slotu"].split(".")
        last[cid] = (Y.ts2i(f"{yv}-{mm}-{dd} {r['Od']}:00"), n, r["Stav"])
    for cid, (ts, n, stav) in last.items():
        if stav != "ZRUŠENO" and a <= ts < b and cid in y.where:
            items.append((ts, 1, n, cid))
    if wag_glob:
        for f in sorted(os.listdir(S("rail"))):
            if not f.startswith("wagonlist_"):
                continue
            train, date, its, _ = Y.load_wagonlist(S("rail", f), tt)
            dep = tt.departure(train, date)
            start = dep - 165 * 60
            if not (a <= start < b):
                continue
            order = sorted(its.items(), key=lambda kv: kv[1][1])
            for i, (cid, _) in enumerate(order):
                if cid in y.where:
                    items.append((start, 0, i, cid))
    items.sort()
    return [(ts, kind, cid) for ts, kind, _, cid in items]


if __name__ == "__main__":
    main()
