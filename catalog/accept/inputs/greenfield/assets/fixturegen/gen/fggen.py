"""Generates every generated file of the fixturegen card: staged samples (season folders, exports, schedules),
check_inputs and truth. Deterministic (fixed seeds, stdlib). Run from the assets folder:

    python3 -I gen/fggen.py

Hand-written files it reads and never writes: samples/docs/*, samples/notes/*, samples/constraints/*.fgc,
check_inputs/constraints/{valid,bad,s4,s6}/*.fgc, check_inputs/edits/*.txt, check_inputs/merge/*.txt,
check_inputs/washouts/*.csv.
"""
from __future__ import annotations

import random
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fgmodel as M  # noqa: E402
import fgseasons as S  # noqa: E402

A = Path(__file__).resolve().parent.parent
SM, CI, TR = A / "samples", A / "check_inputs", A / "truth"
PILOT_V = ["WHG", "ALB", "ELL"]
FULL_V = ["WHG", "ALB", "RAN", "ELL", "MNG"]


def w(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def cons(se, path):
    return M.parse_constraints(se, Path(path).read_bytes().decode("utf-8"))


def by_id(rows, cols=("id", "date", "start", "venue", "court", "status")):
    import csv
    import io
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(list(cols))
    for r in sorted(rows, key=lambda r: r["id"]):
        wr.writerow([str(r.get(c, "")) for c in cols])
    return buf.getvalue()


def ids_text(rows):
    return "".join(r["id"] + "\n" for r in sorted(rows, key=lambda r: r["id"]))


def report(se, rows, cs=None, name=None):
    rep, h, s, c = M.check(se, rows, cs)
    if name:
        w(TR / f"{name}_report.csv", M.report_csv(rep, ("code", "fixture", "team")))
        w(TR / f"{name}_line.txt", M.check_line(h, s, c) + "\n")
    return rep, h, s, c


# ------------------------------------------------------------------ seasons


def seasons():
    for p in (SM / "season", SM / "season-2026", SM / "season-midweek", CI / "seasons"):
        shutil.rmtree(p, ignore_errors=True)
    # s1 staged: pilot without travel; check copies with and without travel
    S.write_season(SM / "season", S.PILOT_GRADES, PILOT_V, travel=False)
    S.write_season(CI / "seasons/pilot", S.PILOT_GRADES, PILOT_V, travel=False)
    S.write_season(CI / "seasons/pilot-t", S.PILOT_GRADES, PILOT_V, travel=True, linked=5, seed=1)
    for f in ("travel.csv", "linked.csv"):
        w(SM / "exports" / f.replace(".csv", "-2026.csv"), (CI / "seasons/pilot-t" / f).read_text("utf-8"))
    tiny = [("C2", "Social", 2, "N", 150, ["RAT", "MAN", "NHW", "ARA", "KHW"])]
    S.write_season(CI / "seasons/tiny", tiny, ["ELL"], travel=False)
    toolong = S.PILOT_GRADES[:2] + [("C2", "Senior A Central", 2, "N", 150,
                                     ["RAT", "MAN", "NHW", "ARA", "KHW", "RWA", "PIW", "RGI", "HAR"])]
    S.write_season(CI / "seasons/toolong", toolong, PILOT_V, travel=False)
    # s5 staged: the whole zone
    S.write_season(SM / "season-2026", S.FULL_GRADES, FULL_V, travel=True, linked=24, seed=2)
    S.write_season(CI / "seasons/full", S.FULL_GRADES, FULL_V, travel=True, linked=24, seed=2)
    # s6: the registration export as teams.csv
    S.write_season(CI / "seasons/full-rego", S.FULL_GRADES, FULL_V, travel=True, linked=24, seed=2,
                   form=S.messy_teams)
    S.messy_teams(SM / "exports/teams-2026-05.csv", S.make_teams(S.FULL_GRADES))
    # s10: midweek secondary schools in term 3
    S.write_season(SM / "season-midweek", S.FULL_GRADES, FULL_V, travel=True, linked=24, seed=2,
                   midweek=S.MIDWEEK_GRADES)
    S.write_season(CI / "seasons/midweek", S.FULL_GRADES, FULL_V, travel=True, linked=24, seed=2,
                   midweek=S.MIDWEEK_GRADES)
    # the full and midweek seasons share linked.csv (teams of SS grades never linked: school grades excluded)
    assert (CI / "seasons/full/linked.csv").read_text() == (CI / "seasons/midweek/linked.csv").read_text()


# ------------------------------------------------------------------ s1


def mutate_bad(se, clean):
    rows = [dict(r) for r in clean]
    rng = random.Random(11)
    byid = {r["id"]: r for r in rows}
    ids = sorted(byid)
    pick = lambda pre: [i for i in ids if i.startswith(pre)]
    out = []
    drop = {pick("C2-")[3], pick("Y10-")[5]}
    for r in rows:
        if r["id"] in drop:
            continue
        out.append(r)
    byid = {r["id"]: r for r in out}
    p = pick("P-")
    byid[p[4]]["court"] = "9"                       # SLOT: ALB has 3 courts
    byid[p[7]]["start"] = "08:00"                   # SLOT: not a start time at the venue
    byid[p[9]]["start"] = "9am"                     # SLOT: unreadable
    c1 = pick("C1-")
    byid[c1[2]]["venue"] = "KEN"                    # SLOT: no such venue
    byid[c1[6]]["home"], byid[c1[6]]["away"] = byid[c1[6]]["away"], byid[c1[6]]["home"]   # UNKNOWN
    byid[c1[8]]["date"] = "2026-07-11"              # DATE (Matariki Saturday) + maybe TEAM_DAY
    c2 = pick("C2-")
    byid[c2[1]]["venue"] = "ALB"                    # GRADE_VENUE (and maybe SLOT-free)
    byid[c2[1]]["court"] = "1"
    # COURT: put a Y10 game on the court/slot of another game the same day at ELL
    y = [i for i in pick("Y10-") if i in byid]
    a = byid[y[2]]
    others = [r for r in out if r["date"] == a["date"] and r["venue"] == "ELL" and r["id"] != a["id"]]
    tgt = others[0]
    a["start"], a["court"], a["venue"] = tgt["start"], tgt["court"], "ELL"
    # TEAM_DAY: a C1 game moved a round earlier onto the date of the same team's other game
    b = byid[c1[12]]
    prev = [r for r in out if r["grade"] == "C1" and r["date"] < b["date"]
            and b["home"] in (r["home"], r["away"])][-1]
    b["date"] = prev["date"]
    # DUPLICATE and an id not in the draw
    dup = dict(byid[pick("C2-")[10]])
    out.append(dup)
    ghost = dict(byid[p[1]])
    ghost["id"] = "P-15-1"
    out.append(ghost)
    bye = dict(byid[pick("C2-")[0]])
    bye["id"] = "C2-01-BYE"
    out.append(bye)
    return out


def s1():
    se = M.Season(CI / "seasons/pilot")
    dr = M.draw(se)
    w(TR / "s1_draw_pilot.csv", M.draw_csv(dr))
    w(TR / "s1_draw_tiny.csv", M.draw_csv(M.draw(M.Season(CI / "seasons/tiny"))))
    try:
        M.draw(M.Season(CI / "seasons/toolong"))
        raise SystemExit("toolong should fail")
    except M.DrawError as e:
        w(TR / "s1_draw_toolong.txt", str(e) + "\n")
    # a clean schedule: the reference solver on the pilot with travel, then checked without travel
    st = M.Season(CI / "seasons/pilot-t")
    clean = M.solve(st, None, seed=3, improve=0)
    M.write_sched(CI / "schedules/pilot-clean.csv", clean, status=False)
    rep, h, s, c = report(se, clean, None, "s1_clean")
    assert h == 0, rep
    bad = mutate_bad(se, clean)
    M.write_sched(CI / "schedules/pilot-bad.csv", bad, status=False)
    rep, h, s, c = report(se, bad, None, "s1_bad")
    codes = {x[1] for x in rep}
    assert codes >= {"MISSING", "UNKNOWN", "DUPLICATE", "DATE", "SLOT", "GRADE_VENUE", "COURT", "TEAM_DAY"}, codes
    # Graham's own draft (staged): a random feasible fill with a few hand slips
    draft = M.random_feasible(st, None, seed=5)
    byid = {r["id"]: r for r in draft}
    ids = sorted(byid)
    byid[ids[17]]["court"] = byid[ids[17]]["court"]
    p = [r for r in draft if r["grade"] == "P"]
    p[3]["court"] = "4"
    y = [r for r in draft if r["grade"] == "Y10"]
    y[5]["date"] = "2026-07-04"   # first Saturday of the school holidays
    M.write_sched(SM / "schedules/draft-pilot.csv", draft, status=False)
    w(CI / "schedules/draft-pilot.csv", (SM / "schedules/draft-pilot.csv").read_text("utf-8"))
    report(se, draft, None, "s1_draft")
    return clean


# ------------------------------------------------------------------ s2


def s2(clean):
    st = M.Season(CI / "seasons/pilot-t")
    report(st, clean, None, "s2_clean_travel")
    # a schedule with travel trouble: the random draft gives TRAVEL/EARLY/LINK hits
    rough = M.random_feasible(M.Season(CI / "seasons/pilot"), None, seed=9)
    kot = [r for r in rough if r["grade"] == "C1" and "KOT-C1" in (r["home"], r["away"])]
    kot[2]["venue"], kot[2]["court"], kot[2]["start"] = "ALB", "3", "16:00"   # a Kaitāia club game in Albany
    p = [r for r in rough if r["grade"] == "P" and "KOT-P" in (r["home"], r["away"])]
    p[4]["start"] = "09:00"   # Kaitāia leaves at 04:47
    M.write_sched(CI / "schedules/pilot-rough.csv", rough, status=False)
    rep, h, s, c = report(st, rough, None, "s2_rough")
    codes = {x[1] for x in rep}
    assert {"TRAVEL", "EARLY", "LINK"} <= codes, codes
    w(TR / "s2_pilot_ids.txt", ids_text([f for f in M.draw(st) if f["away"] != "BYE"]))


# ------------------------------------------------------------------ s3


def s3(clean):
    st = M.Season(CI / "seasons/pilot-t")
    for src in sorted((CI / "constraints/valid").glob("*.fgc")):
        cs = cons(st, src)
        w(TR / f"s3_show_{src.stem}.txt", cs.show())
    lines = []
    for src in sorted((CI / "constraints/valid").glob("*.fgc")):
        lines.append(f"{src.name}: {M.constraints_ok_line(cons(st, src))}")
    w(TR / "s3_valid_lines.txt", "".join(x + "\n" for x in lines))
    lines = []
    for src in sorted((CI / "constraints/bad").glob("*.fgc")):
        try:
            cons(st, src)
            raise SystemExit(f"{src} parsed")
        except M.CError as e:
            lines.append(f"{src.name}: error line={e.line} col={e.col} code={e.code}")
    w(TR / "s3_bad_lines.txt", "".join(x + "\n" for x in lines))
    for x in lines:
        if x.startswith("b22_") or x.startswith("b24_") or x.startswith("b29_"):
            w(TR / f"s3_{x.split('_')[0]}.txt", x.split(": ", 1)[1] + "\n")
    pc = CI / "constraints/valid/v1_pilot.fgc"
    report(st, clean, cons(st, pc), "s3_clean_pilot")
    rough = M.read_schedule(CI / "schedules/pilot-rough.csv")
    rep, h, s, c = report(st, rough, cons(st, pc), "s3_rough_pilot")
    assert any(x[1].startswith("C") and x[1][1:].isdigit() for x in rep)
    assert any(x[1].startswith("W") for x in rep)
    # a schedule the reference solver makes under the pilot constraints: proves feasibility
    sol = M.solve(st, cons(st, pc), seed=1, improve=0)
    rep, h, s, c = M.check(st, sol, cons(st, pc))
    assert h == 0, rep[:5]
    return sol


# ------------------------------------------------------------------ s4


def s4(clean):
    st = M.Season(CI / "seasons/pilot-t")
    base = [dict(r, status="") for r in M.solve(st, cons(st, CI / "constraints/valid/v1_pilot.fgc"),
                                                 seed=1, improve=0)]
    M.write_sched(CI / "schedules/pilot-base.csv", base, status=True)
    w(TR / "s4_travel_pilot.csv", M.travel_report(st, base))
    w(TR / "s4_club_kotare.csv", M.club_report(st, base, "Kōtare Netball Club"))
    w(TR / "s4_club_otahuhu.csv", M.club_report(st, base, "Ōtāhuhu Ngā Hau e Whā Netball"))
    pc = cons(st, CI / "constraints/valid/v1_pilot.fgc")
    for wf in sorted((CI / "washouts").glob("*.csv")):
        for auto, tag in ((True, "s4"), (False, "s8")):
            rows, line, cands = M.washout(st, base, M.read_washed(wf), cons(st, CI / "constraints/valid/v1_pilot.fgc"),
                                          auto=auto)
            w(TR / f"{tag}_washout_{wf.stem}.csv", by_id(rows))
            w(TR / f"{tag}_washout_{wf.stem}_line.txt", line + "\n")
            if not auto:
                w(TR / f"s8_candidates_{wf.stem}.csv", M.cands_csv(cands))
            else:
                rep, h, s, c = M.check(st, rows, cons(st, CI / "constraints/valid/v1_pilot.fgc"))
                assert h == 0, (wf, rep[:4])
    for src in sorted((CI / "constraints/s4").glob("*.fgc")):
        try:
            cs = cons(st, src)
            w(TR / f"s4_show_{src.stem}.txt", cs.show())
        except M.CError as e:
            w(TR / f"s4_{src.stem}.txt", f"error line={e.line} col={e.col} code={e.code}\n")
    pinned = cons(st, CI / "constraints/s4/pins.fgc")
    report(st, base, pinned, "s4_pins_base")
    # statuses: MOVED onto a spare date (ok), MOVED onto a non-playable date (DATE), POSTPONED (skipped)
    rows = [dict(r) for r in base]
    byid = {r["id"]: r for r in rows}
    y = sorted(i for i in byid if i.startswith("C2-"))
    byid[y[0]]["status"] = "POSTPONED"
    byid[y[3]]["status"] = "MOVED"
    byid[y[3]]["date"] = "2026-08-29"
    byid[y[5]]["status"] = "MOVED"
    byid[y[5]]["date"] = "2026-07-11"
    byid[y[7]]["date"] = "2026-08-22"
    M.write_sched(CI / "schedules/pilot-status.csv", rows, status=True)
    report(st, rows, None, "s4_status")
    return base


# ------------------------------------------------------------------ s5


def s5():
    se = M.Season(CI / "seasons/full")
    zc = SM / "constraints/zone-2026.fgc"
    w(CI / "constraints/zone-2026.fgc", zc.read_text("utf-8"))
    stats = {}
    ref = M.solve(se, cons(se, zc), seed=1, improve=0, stats=stats)
    rep, h, s, c = M.check(se, ref, cons(se, zc))
    assert h == 0 and stats["unplaced"] == 0, rep[:5]
    hand = M.random_feasible(se, cons(se, zc), seed=7)
    rep2, h2, s2_, c2 = M.check(se, hand, cons(se, zc))
    assert h2 == 0
    M.write_sched(SM / "schedules/hand-draft-2026.csv", hand, status=False)
    w(CI / "schedules/full-hand.csv", (SM / "schedules/hand-draft-2026.csv").read_text("utf-8"))
    report(se, hand, cons(se, zc), "s5_hand")
    # the hand draft with slips a tired volunteer makes
    bad = [dict(r) for r in hand]
    rng = random.Random(21)
    for r in rng.sample(bad, 9):
        r["start"] = "09:00"
    for r in rng.sample(bad, 6):
        r["venue"] = "MNG"
    M.write_sched(CI / "schedules/full-bad.csv", bad, status=False)
    report(se, bad, cons(se, zc), "s5_bad")
    w(TR / "s5_full_ids.txt", ids_text([f for f in M.draw(se) if f["away"] != "BYE"]))
    ref = [dict(r, status="") for r in ref]
    M.write_sched(CI / "schedules/full-ref.csv", ref, status=True)
    info = {"ref_nodes": stats["nodes"], "ref_cost": c, "hand_cost": c2, "hand_soft": s2_, "ref_soft": s}
    return ref, info


# ------------------------------------------------------------------ s6


def s6_inputs():
    from fgdata import nfd
    zc = (SM / "constraints/zone-2026.fgc").read_text("utf-8")
    mac = nfd(zc).replace("\n", "\r\n")
    w(SM / "exports/zone-2026-mac.fgc", mac)
    w(CI / "constraints/s6/nfd_zone.fgc", mac)
    w(CI / "constraints/s6/nfd_error.fgc", nfd('# re-saved on the Mac\nhard teams club "Ōtāhuhu Ngā Hau e Whā Netball" not befre 10:00\n'))
    w(CI / "constraints/s6/nfd_venue_error.fgc", nfd('soft 5 teams region "Northland" never at "Kōwhai Arena", "Mānuka Court"\n'))


def s6():
    s6_inputs()
    clean = M.Season(CI / "seasons/full")
    rego = M.Season(CI / "seasons/full-rego")
    assert M.draw_csv(M.draw(clean)) == M.draw_csv(M.draw(rego))
    hand = M.read_schedule(CI / "schedules/full-hand.csv")
    zc = CI / "constraints/zone-2026.fgc"
    a = M.check(clean, hand, cons(clean, zc))
    b = M.check(rego, hand, cons(rego, zc))
    assert a == b
    w(TR / "s6_rego_draw.csv", M.draw_csv(M.draw(rego)))
    w(TR / "s6_rego_club_ruru.csv", M.club_report(rego, hand, "Glenfield Ruru Netball"))
    w(TR / "s6_rego_travel.csv", M.travel_report(rego, hand))
    w(TR / "s6_rego_club_otahuhu.csv", M.club_report(rego, hand, "Ōtāhuhu Ngā Hau e Whā Netball"))
    for src in sorted((CI / "constraints/s6").glob("*.fgc")):
        try:
            cs = cons(rego, src)
            w(TR / f"s6_show_{src.stem}.txt", cs.show())
        except M.CError as e:
            w(TR / f"s6_{src.stem}.txt", f"error line={e.line} col={e.col} code={e.code}\n")



# ------------------------------------------------------------------ edit-script helpers (s7, s9)


def ed(se, rows, cs, cmd):
    return M.run_editor(se, rows, cmd + "\n", cs)


def free_moves(se, rows, cs, fid, date, n=1, skip=()):
    """The first n slots (in slot order) on date where `move fid ...` is accepted."""
    f = [r for r in rows if r["id"] == fid][0]
    used = {(r["date"], r["venue"], r["court"], r["start"]) for r in rows if r["status"] != "POSTPONED"}
    fc = M.FastCheck(se, cs)
    M.prep_rules(cs, se)
    out = []
    for (st, vid, c) in M.all_slots(se, date):
        key = (date, vid, str(c), M.fmt_hm(st))
        if key in used or key in skip or not fc.static_ok(f, date, st, vid):
            continue
        cmd = f"move {fid} {date} {M.fmt_hm(st)} {vid} {c}"
        _, out1 = ed(se, rows, cs, cmd)
        if out1[0].startswith("ok"):
            out.append(cmd)
            if len(out) == n:
                break
    return out


def spare_dates(se, grade):
    rd = {f["date"] for f in M.draw(se) if f["grade"] == grade}
    return [x for x in se.playable(grade) if x not in rd]

# ------------------------------------------------------------------ s7 / s8 / s9


def make_edit_scripts(se, ref, cs):
    byid = {r["id"]: r for r in ref}
    cur = [dict(r) for r in ref]
    lines = ["# Graham's Saturday morning: club requests for the 6 June round", ""]

    def apply(cmd):
        nonlocal cur
        cur, out = ed(se, cur, cs, cmd)
        lines.append(cmd)
        return out[0]
    c2 = sorted(r["id"] for r in ref if r["grade"] == "C2" and r["date"] == "2026-06-06")
    c1 = sorted(r["id"] for r in ref if r["grade"] == "C1" and r["date"] == "2026-06-06")
    assert apply(free_moves(se, cur, cs, c2[0], "2026-06-06")[0]).startswith("ok")
    occ = byid[c2[2]]
    o = apply(f"move {c2[1]} {occ['date']} {occ['start']} {occ['venue']} {occ['court']}")
    assert o.startswith("refused"), o
    # a swap of two C2 games the same day that the editor accepts
    done = False
    for i in range(2, len(c2)):
        for j in range(i + 1, len(c2)):
            _, out = ed(se, cur, cs, f"swap {c2[i]} {c2[j]}")
            a, b = byid[c2[i]], byid[c2[j]]
            if out[0].startswith("ok") and (a["venue"], a["start"]) != (b["venue"], b["start"]):
                apply(f"swap {c2[i]} {c2[j]}")
                done = True
                break
        if done:
            break
    assert done
    far = [r for r in ref if r["date"] == "2026-06-06" and r["grade"] == "C1" and
           any(t.startswith(("KOT", "WAI", "TUI")) for t in (r["home"], r["away"]))][0]
    o = apply(f"move {far['id']} 2026-06-06 14:00 WHG 6")
    assert o.startswith("refused"), o
    p_ = sorted(r["id"] for r in ref if r["grade"] == "P" and r["date"] == "2026-06-13")[1]
    apply(f"postpone {p_}")
    mv = free_moves(se, cur, cs, p_, spare_dates(se, "P")[0])[0]
    assert apply(mv).startswith("ok")
    o = apply(f"move {c1[0]} 2026-06-06 10:00 WHG 7")
    assert "SLOT" in o, o
    lines.append("move C1-04-9 2026-06-06 10:00 WHG 1")
    lines.append("undo 2")
    cur, _ = M.run_editor(se, ref, "\n".join(lines) + "\n", cs)
    assert apply(free_moves(se, cur, cs, c1[1], "2026-06-06")[0]).startswith("ok")
    lines.append("redo")
    lines.append(f"swap {p_} {c1[2]}")
    lines.append(f"postpone {c2[3]}")
    lines.append(f"swap {c2[3]} {c2[4]}")
    a = "\n".join(lines) + "\n"
    w(CI / "edits/a-saturday.txt", a)
    w(CI / "edits/b-undo-3.txt", a + "undo 3\n")
    w(CI / "edits/c-undo-all.txt", a + "undo 99\n")
    w(CI / "edits/d-undo-redo.txt", a + "undo 5\nredo 2\n")
    sw = [x for x in lines if x.startswith("swap") and p_ not in x][0]
    w(CI / "edits/e-swap-undo.txt", f"# a swap and its undo\n{sw}\nundo\n")
    good = [x for x in lines if x.startswith("move")][0]
    bad = [x for x in lines if x.startswith("move")][1]
    w(CI / "edits/f-refused-undo.txt", f"# the second move is refused; undo takes back the first\n{good}\n{bad}\nundo\n")


def s7(ref):
    se = M.Season(CI / "seasons/full")
    zc = CI / "constraints/zone-2026.fgc"
    shutil.rmtree(CI / "edits", ignore_errors=True)
    make_edit_scripts(se, ref, cons(se, zc))
    for src in sorted((CI / "edits").glob("*.txt")):
        rows, out = M.run_editor(se, ref, src.read_text("utf-8"), cons(se, zc))
        w(TR / f"s7_edit_{src.stem}_lines.txt", "".join(x + "\n" for x in out))
        w(TR / f"s7_edit_{src.stem}.csv", M.sched_csv(rows))
    w(TR / "s7_ref_file.csv", M.sched_csv(ref))


def s8(base):
    st = M.Season(CI / "seasons/pilot-t")
    pc = CI / "constraints/valid/v1_pilot.fgc"
    rows, line, cands = M.washout(st, base, M.read_washed(CI / "washouts/w1-2026-06-13.csv"), cons(st, pc),
                                  auto=False)
    M.write_sched(CI / "schedules/pilot-postponed.csv", rows, status=True)
    c1 = [c for c in cands if c["rank"] == 1]
    script = "".join(f"move {c['id']} {c['date']} {c['start']} {c['venue']} {c['court']}\n" for c in c1[:3])
    w(CI / "edits8/place-from-candidates.txt", "# Graham places three postponed games from the candidates\n" + script)
    rows2, out = M.run_editor(st, rows, script, cons(st, pc))
    w(TR / "s8_place_lines.txt", "".join(x + "\n" for x in out))
    w(TR / "s8_place.csv", by_id(rows2))


def make_merge_scripts(se, ref, cs):
    shutil.rmtree(CI / "merge", ignore_errors=True)
    D = "2026-07-25"
    day = [r for r in ref if r["date"] == D]
    north = sorted(r["id"] for r in day if r["grade"] == "C1")
    south = sorted(r["id"] for r in day if r["grade"] in ("C2", "C5"))
    # clean: disjoint edits
    ours, theirs = [], []
    cur = ref
    for fid in south[:3]:
        cmd = free_moves(se, cur, cs, fid, D)[0]
        cur, _ = ed(se, cur, cs, cmd)
        ours.append(cmd)
    cur = ref
    for fid in north[:3]:
        cmd = free_moves(se, cur, cs, fid, D)[0]
        cur, _ = ed(se, cur, cs, cmd)
        theirs.append(cmd)
    hdr_o = "# Graham's copy: club requests for 25 July\n"
    hdr_t = "# Mereana's copy: club requests for 25 July\n"
    w(CI / "merge/clean-ours.txt", hdr_o + "\n".join(ours) + "\n")
    w(CI / "merge/clean-theirs.txt", hdr_t + "\n".join(theirs) + "\n")
    # mixed: one fixture moved differently (EDIT), one moved identically, two fixtures into one free slot
    # (COURT), and two games of one team moved onto the same catch-up date (TEAM)
    ours, theirs = [], []
    x = south[3]
    m = free_moves(se, ref, cs, x, D, n=2)
    ours.append(m[0])
    theirs.append(m[1])
    cur_o, _ = ed(se, ref, cs, "\n".join(ours))
    cur_t, _ = ed(se, ref, cs, "\n".join(theirs))
    so = free_moves(se, cur_o, cs, south[4], D, n=30)
    st_ = set(free_moves(se, cur_t, cs, south[4], D, n=30))
    same = [x for x in so if x in st_][0]
    ours.append(same)
    theirs.append(same)
    cur_o, _ = ed(se, ref, cs, "\n".join(ours))
    cur_t, _ = ed(se, ref, cs, "\n".join(theirs))
    slot = free_moves(se, cur_o, cs, south[5], D)[0].split()[2:]
    o_cmd = f"move {south[5]} " + " ".join(slot)
    t_cand = [fid for fid in south[6:] if ed(se, cur_t, cs, f"move {fid} " + " ".join(slot))[1][0].startswith("ok")]
    assert t_cand
    ours.append(o_cmd)
    theirs.append(f"move {t_cand[0]} " + " ".join(slot))
    # TEAM: a C1 team's two games postponed by different convenors onto the same spare date
    c1 = [f for f in M.draw(se) if f["grade"] == "C1" and f["away"] != "BYE"]
    team = c1[0]["home"]
    games = [f["id"] for f in c1 if team in (f["home"], f["away"]) and f["date"] in ("2026-06-13", "2026-06-20")]
    spare = spare_dates(se, "C1")[0]
    cur_o, _ = ed(se, ref, cs, "\n".join(ours))
    cur_t, _ = ed(se, ref, cs, "\n".join(theirs))
    mo = free_moves(se, cur_o, cs, games[0], spare)[0]
    mt = free_moves(se, cur_t, cs, games[1], spare, skip={tuple([spare] + mo.split()[4:5] + mo.split()[5:6] + mo.split()[3:4])})[0]
    ours += [f"postpone {games[0]}", mo]
    theirs += [f"postpone {games[1]}", mt]
    cur_o, _ = ed(se, ref, cs, "\n".join(ours))
    cur_t, _ = ed(se, ref, cs, "\n".join(theirs))
    ours.append(free_moves(se, cur_o, cs, south[10], D)[0])
    theirs.append(free_moves(se, cur_t, cs, north[0], D)[0])
    w(CI / "merge/mixed-ours.txt", hdr_o + "\n".join(ours) + "\n")
    w(CI / "merge/mixed-theirs.txt", "# Mereana's copy, after the rain\n" + "\n".join(theirs) + "\n")
    # cascade: ours moves B out to a free slot and A into B's old slot; theirs moves C into B's new slot
    a_id, b_id, c_id = south[7], south[8], south[9]
    b = [r for r in ref if r["id"] == b_id][0]
    mb = free_moves(se, ref, cs, b_id, D)[0]
    cur_o, _ = ed(se, ref, cs, mb)
    ma = f"move {a_id} {D} {b['start']} {b['venue']} {b['court']}"
    _, out = ed(se, cur_o, cs, ma)
    if not out[0].startswith("ok"):
        for a2 in south[10:] + south[:7]:
            ma = f"move {a2} {D} {b['start']} {b['venue']} {b['court']}"
            if ed(se, cur_o, cs, ma)[1][0].startswith("ok"):
                break
        else:
            raise SystemExit("no cascade A")
    slot = mb.split()[2:]
    for c2 in south[9:] + north:
        mc = f"move {c2} " + " ".join(slot)
        if c2 not in ma and ed(se, ref, cs, mc)[1][0].startswith("ok"):
            break
    else:
        raise SystemExit("no cascade C")
    w(CI / "merge/cascade-ours.txt", hdr_o + mb + "\n" + ma + "\n")
    w(CI / "merge/cascade-theirs.txt", hdr_t + mc + "\n")


def s9(ref):
    se = M.Season(CI / "seasons/full")
    zc = CI / "constraints/zone-2026.fgc"
    make_merge_scripts(se, ref, cons(se, zc))
    for case in sorted({p.stem.rsplit("-", 1)[0] for p in (CI / "merge").glob("*.txt")}):
        o, _ = M.run_editor(se, ref, (CI / "merge" / f"{case}-ours.txt").read_text("utf-8"), cons(se, zc))
        t, _ = M.run_editor(se, ref, (CI / "merge" / f"{case}-theirs.txt").read_text("utf-8"), cons(se, zc))
        m1, c1, l1 = M.merge(se, ref, o, t)
        m2, c2, l2 = M.merge(se, ref, t, o)
        assert M.sched_csv(m1) == M.sched_csv(m2) and c1 == c2 and l1 == l2, case
        w(TR / f"s9_{case}_merged.csv", by_id(m1))
        w(TR / f"s9_{case}_conflicts.csv", M.conflicts_csv(c1))
        w(TR / f"s9_{case}_line.txt", l1 + "\n")
        print(case, l1)


# ------------------------------------------------------------------ s10


def s10():
    se = M.Season(CI / "seasons/midweek")
    w(TR / "s10_draw_midweek.csv", M.draw_csv(M.draw(se)))
    zc = cons(se, CI / "constraints/zone-2026.fgc")
    sol = M.solve(se, zc, seed=1, improve=0)
    rep, h, s, c = M.check(se, sol, cons(se, CI / "constraints/zone-2026.fgc"))
    assert h == 0, rep[:5]
    M.write_sched(CI / "schedules/midweek-clean.csv", sol, status=True)
    report(se, sol, None, "s10_clean")
    bad = [dict(r) for r in sol]
    ss = [r for r in bad if r["grade"].startswith("SS")]
    # 40-minute games: a game 20 minutes after another on the same court overlaps it; 40 minutes after does not
    ss.sort(key=lambda r: (r["date"], r["id"]))
    x, y, z = ss[0], [r for r in ss if r["date"] == ss[0]["date"]][1], [r for r in ss if r["date"] == ss[0]["date"]][2]
    x.update(venue="ELL", court="8", start="16:20")
    y.update(venue="ELL", court="8", start="16:40")
    z.update(venue="ELL", court="8", start="17:00")
    ss2 = [r for r in ss if r["date"] == ss[-1]["date"]]
    ss2[0].update(venue="ALB", court="3", start="17:00")
    ss2[1].update(venue="ALB", court="3", start="17:40")
    ss2[2].update(venue="ALB", court="3", start="17:00")
    ss[3]["start"] = "15:40"
    ss[3]["venue"] = "MNG"
    ss[5]["venue"] = "RAN"
    M.write_sched(CI / "schedules/midweek-bad.csv", bad, status=True)
    rep, h, s, c = report(se, bad, None, "s10_bad")
    w(TR / "s10_midweek_ids.txt", ids_text([f for f in M.draw(se) if f["away"] != "BYE"]))
    w(TR / "s10_travel_midweek.csv", M.travel_report(se, sol))


def main():
    shutil.rmtree(TR, ignore_errors=True)
    for p in ("schedules", "edits8"):
        shutil.rmtree(CI / p, ignore_errors=True)
    seasons()
    clean = s1()
    s2(clean)
    s3(clean)
    base = s4(clean)
    ref, info = s5()
    print("s5", info)
    s6()
    s7(ref)
    s8(base)
    s9(ref)
    s10()


if __name__ == "__main__":
    main()
