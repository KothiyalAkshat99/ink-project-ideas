#!/usr/bin/env python3
"""Scripts, calendars, old databases and truth for workspan. Needs gcc: the reference in gen/ref is C, as the product is; everything it
says about working time is first compared with gen/model.py, which knows nothing of it. Seeded.
  python3 -I gen/gen.py        (from assets/workspan/)
Docs, notes, samples/sql, samples/hall.cal and check_inputs/tools are hand-written."""
import os
import random
import shutil
import sqlite3
import subprocess
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.chdir(A)
import model as M  # noqa: E402

for d in ("truth", "check_inputs/sql", "check_inputs/cal", "check_inputs/oom", "check_inputs/db", "samples/db"):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
TMP = os.path.join(A, "truth", "tmp")
os.makedirs(TMP)
SO, WSPAN = os.path.join(TMP, "workspan.so"), os.path.join(TMP, "wspan")
cc = ["gcc", "-std=gnu11", "-O1"]
subprocess.run([*cc, "-fPIC", "-shared", "gen/ref/ext.c", "gen/ref/core.c", "-o", SO], check=True)
subprocess.run([*cc, "gen/ref/wspan.c", "gen/ref/core.c", "-o", WSPAN], check=True)


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def ask(script, stage, *a, **env):
    r = subprocess.run([sys.executable, "-I", "check_inputs/tools/ask.py", SO, script, *a], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage), **env})
    if r.returncode:
        raise SystemExit(f"{script}: {r.stderr[-800:]}")
    return r.stdout


def sql(name, stage, text, *db, good=True):
    """a script and its answer after session `stage`; _10 where the last version says something else"""
    p = f"check_inputs/sql/{name}.sql"
    wr(p, text.strip("\n") + "\n")
    out = ask(p, stage, *db)
    wr(f"truth/{name}.txt", out)
    if not db:
        last = ask(p, 10)
        if last != out:
            wr(f"truth/{name}_10.txt", last)
            print("another answer at the end:", name)
    if good and "error: the script ends" in out:
        raise SystemExit(name)
    return out


# ---- weeks and halls without a plan, compared with the model ----
def t2(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def rule(R, night, names, extra, cycle=False):
    L = []
    if cycle:
        n = R.choice([4, 4, 6, 8, 9])
        L.append(f"cycle {n} {date(2026, 1, 1) + timedelta(R.randrange(400))}")
        heads = [str(i + 1) for i in range(n) if R.random() < .7] or ["1"]
        if n > 4 and R.random() < .6:
            heads = ["1-2", "4,6"]
    else:
        heads = R.choice([["Mon-Fri", "Sat"], ["Mon-Sat"], ["Mon,Wed,Fri", "Tue,Thu", "Sat"], ["Sat-Mon", "Tue-Thu"], ["Mon-Sun"], ["Mon-Fri", "Wed"]])
    for h in heads:
        s = []
        for k in range(R.choice([1, 2, 2, 3])):
            a = R.randrange(0, 24 * 4) * 15 if night else R.randrange(5, 18) * 60 + R.choice([0, 0, 15, 30, 7])
            b = (a + R.choice([240, 480, 480, 465, 720])) % 1440 if night else min(a + R.choice([120, 180, 240, 225]), 1440)
            s.append((f"{'ABCDE'[k] if R.random() < .8 else 'X9'} " if names else "") + f"{t2(a)}-{t2(b)}")
        L.append(h + " " + " ".join(s))
    if extra == "round":
        L.insert(R.randrange(len(L) + 1), f"round {R.choice([15, 15, 10, 30, 7])}")
    if extra == "eve":
        L.append(f"eve {R.choice([60, 60, 45, 300])}")
    return R.choice([";", "\n"]).join(L)


def wild(name, stage, seed, n, night=False, names=False, extra="", moves=False, cycle=False, slots=False):
    R = random.Random(seed)
    out = [f"-- {n} questions"]
    want = []

    def q(s, w):
        out.append(s)
        want.append(w)
    for c in range(8):
        r = rule(R, night, names, extra, cycle)
        day = lambda: date(2026, 1, 1) + timedelta(R.randrange(420))
        hol, mov, chg = set(), {}, {}
        if night or extra:
            hol = {str(day()) for _ in range(12)}
        if moves:
            for _ in range(6):
                f, w = str(day()), str(day())
                if f != w:
                    mov[f] = w
            chg = {str(day()): rule(R, night, names, extra, cycle) for _ in range(2)}
        esc = lambda s: s.replace("'", "''")
        q(f"SELECT calendar('c{c}', '{r}');", f"c{c}")
        for h in sorted(hol):
            q(f"SELECT holiday('c{c}', '{h}', 'a day');", h)
        for f, w in sorted(mov.items()):
            q(f"SELECT move_day('c{c}', '{f}', '{w}');", f)
        for d, x in sorted(chg.items()):
            q(f"SELECT calendar('c{c}', '{x}', '{d}');", f"c{c}")
        m = M.Calendar(r, chg.items(), hol, mov.items())
        shifts = sorted({x[1] for _, ru in m.rules for x in ru.lines if x[1]})
        for _ in range(n // 8):
            t = (date(2026, 1, 1) - date(1970, 1, 1)).days * 86400 + R.randrange(400 * 1440) * 60
            u = t + R.choice([R.randrange(600), R.randrange(10000), R.randrange(100000)]) * 60
            sh = R.choice(shifts) if shifts and R.random() < .6 else None
            nm = f"c{c}" + (f"/{sh}" if sh else "")
            k = R.randrange(5 if slots else 4)
            if k == 0:
                q(f"SELECT worktime('{nm}', '{M.S(t)}', '{M.S(u)}');", str(m.minutes(t, u, sh, rounded=stage < 8)))
            elif k == 1:
                x = R.choice([1, 30, 480, R.randrange(5000)])
                z = m.after(t, x, sh)
                q(f"SELECT work_after('{nm}', '{M.S(t)}', {x});", "NULL" if z is None else M.S(z))
            elif k == 2:
                u = min(u, t + 20000 * 60)
                v = m.spans(t, u, sh)[0]
                q(f"SELECT count(*), sum(minutes), min(start), max(stop), span_union(span(start, stop)) FROM work_spans('{nm}', '{M.S(t)}', '{M.S(u)}');", f"{len(v)}|{sum(b - a for a, b in v) // 60}|{M.S(v[0][0])}|{M.S(v[-1][1])}|{M.text(v)}" if v else "0|NULL|NULL|NULL|NULL")
            elif k == 3:
                q(f"SELECT is_work('{nm}', '{M.S(t)}');", str(int(m.minutes(t, t + 60, sh) > 0)))
            else:
                busy = M.union([(t + a * 60, t + (a + R.choice([60, 200, 900])) * 60) for a in (R.randrange(6000) for _ in range(R.randrange(8)))])
                x = R.choice([30, 60, 180, 300, 470])
                v = m.slot(busy, t, x)
                q(f"SELECT work_slot('c{c}', {repr(M.text(busy)) if busy else 'NULL'}, '{M.S(t)}', {x});", "NULL" if v is None else M.text(v))
    got = sql(name, stage, "\n".join(out))
    w = f"-- {n} questions\n" + "\n".join(want) + "\n"
    if got != w:
        g, w = got.split("\n"), w.split("\n")
        i = next(i for i in range(len(g)) if g[i] != w[i])
        raise SystemExit(f"{name}: {out[i]}\n C {g[i]}\n M {w[i]}")
    print(name, "agrees with the model,", len(want), "answers")


# ---- s1 ----
sql("s1_spans", 1, """
SELECT span('2026-03-20 22:00', '2026-03-21 06:00'), span('2026-03-20T22:00', '2026-03-21T06:00:00'), span('2026-03-20', '2026-03-21');
SELECT span_start('2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00'), span_stop('2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00'), span_minutes('2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00');
SELECT span_overlaps('2026-03-20 06:00/2026-03-20 14:00', '2026-03-20 14:00/2026-03-20 22:00'), span_overlaps('2026-03-20 06:00/2026-03-20 14:01', '2026-03-20 14:00/2026-03-20 22:00');
SELECT span_and('2026-03-20 06:00/2026-03-20 14:00,2026-03-20 18:00/2026-03-21 02:00', '2026-03-20 13:00/2026-03-20 19:00'), span_and('2026-03-20 06:00/2026-03-20 14:00', '2026-03-20 14:00/2026-03-20 15:00');
SELECT span(NULL, '2026-03-20'), span_minutes(NULL), span_and('2026-03-20/2026-03-21', NULL), span_overlaps(NULL, NULL);
-- out of order
SELECT span_minutes('2026-03-20 13:00/2026-03-20 17:00,2026-03-20 08:00/2026-03-20 13:00,2026-03-20 09:00/2026-03-20 10:00'), span_start('2026-03-21/2026-03-22,2026-03-20/2026-03-20 12:00');
SELECT span_and('2026-03-20 13:00/2026-03-20 17:00,2026-03-20 08:00/2026-03-20 13:00', '2026-01-01/2027-01-01');
-- far away
SELECT span_minutes(span('1900-01-01', '2199-12-31 23:59')), span_minutes('2024-02-28/2024-03-01'), span_minutes('2100-02-28/2100-03-01'), span('1969-12-31 23:00', '1970-01-01 01:00');
SELECT typeof(span_minutes('2024-02-28/2024-03-01')), typeof(span_overlaps('2024-02-28/2024-03-01', '2024-02-28/2024-03-01')), typeof(span('2024-02-28', '2024-03-01'));
""")
sql("s1_errors", 1, """
SELECT span('2026-02-30', '2026-03-01');
SELECT span('2026-03-21 06:00', '2026-03-20 22:00');
SELECT span('2026-03-21T06:00', '2026-03-21 06:00');
SELECT span('2026-3-1', '2026-03-02');
SELECT span('2026-03-01 24:00', '2026-03-02');
SELECT span('2026-03-01 07:60', '2026-03-02');
SELECT span('1899-12-31', '2026-03-02');
SELECT span('', '2026-03-02');
SELECT span_minutes('2026-03-20 22:00');
SELECT span_minutes('2026-03-20 22:00/2026-03-21 06:00,');
SELECT span_start('2026-03-21/2026-03-20');
SELECT span_and('2026-03-21/2026-03-22', 'yesterday');
SELECT span('2026-03-20 22:00 ', '2026-03-21');
""")
sql("s1_index", 1, """
CREATE TABLE stop(loom INTEGER, start TEXT, stop TEXT, minutes INTEGER GENERATED ALWAYS AS (span_minutes(span(start, stop))) STORED, CHECK (span(start, stop) IS NOT NULL));
CREATE INDEX stop_long ON stop(span_minutes(span(start, stop)));
INSERT INTO stop(loom, start, stop) VALUES (212, '2025-11-14 09:12', '2026-03-02 10:00'), (31, '2026-01-07', '2026-01-18 06:30'), (5, '2026-01-07 10:01', '2026-01-07 10:05');
INSERT INTO stop(loom, start, stop) VALUES (6, '2026-01-07 10:01', '2026-01-07 10:01');
SELECT loom, minutes FROM stop WHERE span_minutes(span(start, stop)) > 1000 ORDER BY minutes;
SELECT detail LIKE '%stop_long%' FROM pragma_table_info('stop') LEFT JOIN (SELECT 'USING INDEX stop_long' AS detail) LIMIT 1;
""")
sql("s1_together", 1, """
SELECT span_or('2026-03-20/2026-03-21', '2026-03-21/2026-03-22'), span_or(NULL, '2026-03-21/2026-03-22'), span_or('2026-03-21/2026-03-22', NULL), span_or(NULL, NULL);
SELECT span_minus('2026-03-20/2026-03-22', '2026-03-20 12:00/2026-03-20 13:00,2026-03-21 10:00/2026-03-21 10:30'), span_minus('2026-03-20/2026-03-22', NULL), span_minus('2026-03-20/2026-03-21', '2026-03-19/2026-03-22'), span_minus(NULL, '2026-03-19/2026-03-22');
CREATE TABLE s(g INTEGER, v TEXT);
INSERT INTO s VALUES (1, '2026-03-20 06:00/2026-03-20 14:00'), (1, '2026-03-20 14:00/2026-03-20 22:00'), (1, NULL), (2, '2026-03-21 10:00/2026-03-21 11:00,2026-03-19/2026-03-20'), (2, '2026-03-19 12:00/2026-03-20 01:00'), (3, NULL);
SELECT g, span_union(v), span_minutes(span_union(v)) FROM s GROUP BY g ORDER BY g;
SELECT span_union(v) FROM s WHERE g = 9;
SELECT span_union(DISTINCT v) FROM s WHERE g = 1;
INSERT INTO s VALUES (4, 'nonsense');
SELECT span_union(v) FROM s;
SELECT count(*) FROM s;
""")
sql("s1_apart", 1, """
SELECT n, start, stop, minutes FROM span_each('2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00');
SELECT count(*) FROM span_each(NULL);
CREATE TABLE crew(name TEXT, free TEXT);
INSERT INTO crew VALUES ('Rustam', '2026-03-21/2026-03-22,2026-03-24/2026-03-26'), ('Lola', NULL), ('Aziz', '2026-03-25/2026-03-25 12:00');
SELECT name, start, minutes FROM crew, span_each(free) ORDER BY name, start;
SELECT name, (SELECT max(minutes) FROM span_each(crew.free)) FROM crew ORDER BY name;
SELECT * FROM span_each('x');
""")

R = random.Random("sets")
L, W = ["-- 300 questions"], ["-- 300 questions"]
for _ in range(300):
    mk = lambda: M.union([(a * 60, (a + R.randrange(1, 900)) * 60) for a in (29500000 + R.randrange(5000) for _ in range(R.randrange(1, 7)))])
    a, b = mk(), mk()
    k, s = R.choice([("span_and", M.meet(a, b)), ("span_or", M.union(a + b)), ("span_minus", M.minus(a, b)), ("span_overlaps", None)])
    L.append(f"SELECT {k}('{M.text(a)}', '{M.text(b)}');")
    W.append(str(int(bool(M.meet(a, b)))) if s is None else M.text(s) or "NULL")
assert sql("s1_sets", 1, "\n".join(L)) == "\n".join(W) + "\n"

# ---- s2 ----
sql("s2_office", 2, open("samples/sql/week.sql", encoding="utf-8").read() + """
SELECT worktime('office', '2026-03-04', '2026-03-04'), work_after('office', '2026-03-08 11:00', 0), work_after('office', '2026-03-06 16:00', 60), work_after('office', '2026-03-06 16:00', 61);
SELECT worktime(NULL, '2026-03-04', '2026-03-05'), worktime('office', NULL, '2026-03-05'), is_work('office', NULL), work_after('office', '2026-03-04', NULL);
SELECT worktime('office', '2026-01-01', '2036-01-01');
SELECT calendar('cafe', 'Sat-Mon 10:00-24:00 11:00-12:00;Wed,Fri 18:00-24:00;Wed 08:00-09:00');
SELECT worktime('cafe', '2026-03-02', '2026-03-09'), is_work('cafe', '2026-03-04 23:59'), is_work('cafe', '2026-03-05 00:00');
SELECT calendar('shut', ''), worktime('shut', '2026-01-01', '2026-12-31'), work_after('shut', '2026-01-01', 1);
SELECT calendar('office', 'Mon 08:00-09:00'), worktime('office', '2026-03-02', '2026-03-09');
""")
sql("s2_errors", 2, """
SELECT worktime('ofice', '2026-03-04', '2026-03-05');
SELECT calendar('office', 'Mon-Fri 08:00-17:00');
SELECT calendar('office', 'Mon-Fri 08:00-12:00;Stu 08:00-13:00');
SELECT calendar('office', '8-12');
SELECT calendar('office', 'Mon 8-12');
SELECT calendar('office', 'Mon 08:00-08:60');
SELECT calendar('office', 'Mon-Fry 08:00-09:00');
SELECT worktime('office', '2026-03-02', '2026-03-03');
SELECT worktime('office', '2026-03-05', '2026-03-04');
SELECT worktime('ofice', '2026-03-04', '2026-03-05');
SELECT work_after('office', '2026-03-04', -5);
SELECT is_work('office', 'noon');
""")
sql("s2_own", 2, """
SELECT calendar('a', 'Mon 08:00-09:00
Tue 08:00-10:00 ');
SELECT name, replace(rule, char(10), '/') FROM workspan_calendar;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
INSERT INTO workspan_calendar VALUES ('b', 'Sun 10:00-12:00');
SELECT name, worktime(name, '2026-03-02', '2026-03-09') FROM workspan_calendar ORDER BY name;
UPDATE workspan_calendar SET rule = 'Sun 10:00-13:00' WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
BEGIN;
UPDATE workspan_calendar SET rule = 'Sun 10:00-20:00' WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
ROLLBACK;
SELECT worktime('b', '2026-03-02', '2026-03-09');
DELETE FROM workspan_calendar WHERE name = 'b';
SELECT worktime('b', '2026-03-02', '2026-03-09');
""")
wild("s2_weeks", 2, 21, 320)
sql("s2_holidays", 2, """
SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00');
SELECT worktime('office', '2026-03-16', '2026-03-30'), holiday('office', '2026-03-21', 'Navro''z'), holiday('office', '2026-03-23', 'moved');
SELECT worktime('office', '2026-03-16', '2026-03-30'), is_work('office', '2026-03-21 09:00'), work_after('office', '2026-03-20 16:00', 120);
SELECT * FROM workspan_holiday ORDER BY day;
SELECT holiday('office', '2026-03-23', NULL), worktime('office', '2026-03-16', '2026-03-30');
SELECT holiday('office', '2026-03-32', 'x');
INSERT INTO workspan_holiday VALUES ('office', '2026-03-17', 'mine');
SELECT worktime('office', '2026-03-16', '2026-03-30');
""")
sql("s2_round", 2, """
SELECT calendar('pay', 'Mon-Fri 08:00-12:00 13:00-17:00;round 15');
SELECT worktime('pay', '2026-03-04 08:07', '2026-03-04 12:00'), worktime('pay', '2026-03-04 08:08', '2026-03-04 12:00'), worktime('pay', '2026-03-04 08:07', '2026-03-04 16:52'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:07'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:08');
SELECT is_work('pay', '2026-03-04 08:01'), work_after('pay', '2026-03-04 08:07', 10);
SELECT calendar('ten', 'round 10;Mon-Fri 08:00-12:00'), worktime('ten', '2026-03-04 08:05', '2026-03-04 12:00'), worktime('ten', '2026-03-04 08:06', '2026-03-04 12:00');
SELECT calendar('no', 'round 61;Mon 08:00-09:00');
""")
sql("s2_each", 2, """
SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00 12:00-12:30;Sat 08:00-13:00;round 15');
SELECT * FROM work_spans('office', '2026-03-06 10:10', '2026-03-09 08:01');
SELECT span_union(span(start, stop)) FROM work_spans('office', '2026-03-06', '2026-03-07');
SELECT count(*) FROM work_spans('office', '2026-03-08', '2026-03-09');
SELECT d.day, sum(w.minutes) FROM (SELECT '2026-03-06' AS day UNION SELECT '2026-03-07') d, work_spans('office', d.day, date(d.day, '+1 day')) w GROUP BY d.day;
SELECT * FROM work_spans('nobody', '2026-03-08', '2026-03-09');
""".replace(";round 15", ""))

# ---- s3 ----
sql("s3_hall", 3, open("samples/sql/hall.sql", encoding="utf-8").read() + """
SELECT * FROM work_spans('hall', '2026-03-05', '2026-03-25');
-- the night before the holiday, and the evening of it
SELECT is_work('hall', '2026-03-21 05:59'), is_work('hall', '2026-03-21 06:00'), is_work('hall', '2026-03-21 22:00'), is_work('hall', '2026-03-22 01:00'), is_work('hall', '2026-03-15 05:00'), is_work('hall', '2026-03-15 06:00');
-- new hours in the middle of a night
SELECT worktime('hall', '2026-03-31', '2026-04-03'), worktime('hall', '2026-04-01 05:00', '2026-04-01 08:00'), is_work('hall', '2026-04-01 06:30');
SELECT work_after('hall', '2026-03-19 06:00', 4800), work_after('hall', '2026-03-31 20:00', 600);
SELECT worktime('hall', '2026-01-01', '2036-01-01');
""")
sql("s3_changes", 3, """
SELECT calendar('mill', 'Mon-Sun 20:00-08:00');
SELECT calendar('mill', 'Mon-Sun 06:00-18:00', '2026-03-10');
SELECT calendar('mill', '', '2026-03-12');
SELECT * FROM work_spans('mill', '2026-03-08', '2026-03-20');
SELECT worktime('mill', '2026-03-10 05:00', '2026-03-10 09:00');
SELECT calendar('mill', 'Mon 10:00-11:00', '2026-03-12'), worktime('mill', '2026-03-08', '2026-03-20');
SELECT * FROM workspan_change ORDER BY calendar, since;
SELECT calendar('none', 'Mon 10:00-11:00', '2026-03-12');
SELECT calendar('mill', 'Mon 10:00-11:00', 'spring');
SELECT calendar('a/b', 'Mon 10:00-11:00');
""")
sql("s3_moved", 3, """
SELECT calendar('m', 'Mon-Fri 08:00-17:00;Sat 08:00-13:00');
SELECT move_day('m', '2026-03-23', '2026-03-14'), move_day('m', '2026-03-24', '2026-03-22');
SELECT start, minutes FROM work_spans('m', '2026-03-13', '2026-03-26');
SELECT holiday('m', '2026-03-14', 'a holiday is stronger'), worktime('m', '2026-03-13', '2026-03-26');
SELECT move_day('m', '2026-03-23', '2026-03-29'), worktime('m', '2026-03-13', '2026-03-31');
SELECT calendar('m', 'Mon 09:00-10:00', '2026-03-25'), start, stop FROM work_spans('m', '2026-03-29', '2026-03-30');
SELECT move_day('m', '2026-03-24', NULL), * FROM workspan_moved;
SELECT is_work('m', '2026-03-24 10:00'), is_work('m', '2026-03-22 10:00');
""")
wild("s3_halls", 3, 31, 400, night=True, moves=True)
sql("s3_eve", 3, """
SELECT calendar('h', 'Mon-Sat 06:00-14:00 14:00-22:00 22:00-06:00;eve 60');
SELECT holiday('h', '2026-03-21', 'Navro''z');
SELECT * FROM work_spans('h', '2026-03-20', '2026-03-24');
SELECT holiday('h', '2026-03-23', 'two in a row'), worktime('h', '2026-03-20', '2026-03-25');
SELECT calendar('o', 'Mon-Fri 08:00-12:00 13:00-14:00;eve 60'), holiday('o', '2026-03-20', 'x'), holiday('o', '2026-03-23', 'y'), worktime('o', '2026-03-18', '2026-03-25');
SELECT start, stop FROM work_spans('o', '2026-03-18', '2026-03-25');
SELECT calendar('two', 'Mon-Fri 08:00-17:00 08:00-12:00;eve 120'), holiday('two', '2026-03-20', 'x'), worktime('two', '2026-03-19', '2026-03-20');
""")
wild("s3_eves", 3, 32, 320, night=True, moves=True, extra="eve")
sql("s3_names", 3, """
SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z');
SELECT worktime('hall/A', '2026-03-16', '2026-03-23'), worktime('hall/B', '2026-03-16', '2026-03-23'), worktime('hall/C', '2026-03-16', '2026-03-23'), worktime('hall', '2026-03-16', '2026-03-23');
SELECT start, stop FROM work_spans('hall/C', '2026-03-19', '2026-03-24');
SELECT is_work('hall/B', '2026-03-20 21:30'), work_after('hall/C', '2026-03-16', 1000);
SELECT worktime('hall/D', '2026-03-16', '2026-03-23');
SELECT calendar('hall', 'Mon-Sat D1 08:00-20:00', '2026-04-01'), worktime('hall/D1', '2026-03-16', '2026-04-03'), worktime('hall/A', '2026-03-30', '2026-04-03');
SELECT worktime('/A', '2026-03-16', '2026-03-23');
""")
wild("s3_shifts", 3, 33, 320, night=True, moves=True, names=True, extra="eve")

# ---- s4 ----
R = random.Random("cal")


def cal_file(name, night, names, extra, cycle=False):
    L = [f"calendar {name}", *rule(R, night, names, extra, cycle).replace(";", "\n").split("\n")]
    for d in sorted({str(date(2026, 1, 1) + timedelta(R.randrange(300))) for _ in range(2)}):
        L += [f"since {d}", *rule(R, night, names, extra, cycle).replace(";", "\n").split("\n")]
    for d in sorted({str(date(2026, 1, 1) + timedelta(R.randrange(300))) for _ in range(9)}):
        L.append(f"holiday {d} {R.choice(['Navro\'z', 'Hayit', 'Mustaqillik kuni'])}")
    for d in sorted({str(date(2026, 1, 1) + timedelta(R.randrange(300))) for _ in range(4)}):
        L.append(f"moved {d} {date(2026, 2, 1) + timedelta(R.randrange(200))}")
    return "\n".join(L) + "\n"


shutil.copyfile("samples/hall.cal", "check_inputs/cal/hall.cal")
wr("check_inputs/cal/pay.cal", "calendar pay desk\n\n# quarters\nround 15\nMon-Fri   08:00-12:00 13:00-17:00  \nSat 08:00-13:00\nholiday 2026-03-21   Navro'z bayrami  \n")
wr("check_inputs/cal/wild.cal", cal_file("wild", True, True, "eve"))
wr("check_inputs/cal/bad.cal", "calendar x\nMon 08:00-09:00\nStu 08:00-09:00\n")
wr("check_inputs/cal/bad2.cal", "calendar x\nMon 08:00-09:00\nsince 2026-04-01\n\nTue 08:00-9:00\n")
wr("check_inputs/cal/bad3.cal", "Mon 08:00-09:00\n")
wr("check_inputs/cal/bad4.cal", "calendar x\nMon 08:00-09:00\nholiday 2026-02-30 x\n")


def ws(stage, *a):
    r = subprocess.run([WSPAN, *a], capture_output=True, text=True, env={**os.environ, "REF_STAGE": str(stage)})
    return f"exit {r.returncode}\n{r.stdout}{r.stderr}"


def foreman(name, stage, *lines):
    """lines: arguments behind the program, separated by |"""
    wr(f"check_inputs/cal/{name}.txt", "\n".join("|".join(x) for x in lines) + "\n")
    f = lambda st: "".join(f"{' '.join(x)}: {ws(st, 'check_inputs/cal/' + x[0], *x[1:])}" for x in lines)
    wr(f"truth/{name}.txt", f(stage))
    if f(10) != f(stage):
        wr(f"truth/{name}_10.txt", f(10))


a, b = "2026-03-19 06:00", "2026-03-24 06:00"
foreman("s4_wspan", 4, ("hall.cal", "minutes", a, b), ("hall.cal", "after", a, "4800"), ("hall.cal", "spans", a, b), ("hall.cal", "spans", "2026-06-30", "2026-07-02"), ("wild.cal", "minutes", "2026-01-01", "2026-12-31"), ("wild.cal", "spans", "2026-04-01", "2026-05-01"),
        ("wild.cal", "after", "2026-02-01", "100000"), ("wild.cal", "after", "2026-02-01", "100000000"), ("hall.cal", "minutes", b, a), ("hall.cal", "minutes", "yesterday", a))
foreman("s4_wspan_shift", 4, ("hall.cal/C", "minutes", a, b), ("hall.cal/C", "spans", a, b), ("hall.cal/D", "minutes", a, b), ("wild.cal/A", "minutes", "2026-01-01", "2026-12-31"), ("bad.cal", "minutes", a, b), ("bad2.cal", "minutes", a, b), ("bad3.cal", "minutes", a, b), ("bad4.cal", "minutes", a, b), ("nothing.cal", "minutes", a, b)[:0] or ("pay.cal", "minutes", a, b))
Q = lambda s: "'" + s.replace("'", "''") + "'"
W_ = open("check_inputs/cal/wild.cal", encoding="utf-8").read()
sql("s4_text", 4, f"""
SELECT calendar('hall', ' Mon-Sat A 06:00-14:00   B 14:00-22:00 ;; eve 60 ');
SELECT holiday('hall', '2026-05-09', 'Xotira'), holiday('hall', '2026-03-21', 'Navro''z'), move_day('hall', '2026-03-23', '2026-03-15'), calendar('hall', 'Sun 10:00-12:00', '2026-07-01'), calendar('hall', 'Sat 10:00-12:00', '2026-06-01');
SELECT calendar_text('hall');
SELECT calendar_text('nobody');
SELECT calendar('empty', ''), calendar_text('empty');
""")
sql("s4_load", 4, f"""
SELECT calendar_load({Q(W_)});
SELECT calendar_text('wild') = {Q(W_)}, worktime('wild', '2026-01-01', '2026-12-31'), worktime('wild/A', '2026-01-01', '2026-12-31');
SELECT count(*), min(day) FROM workspan_holiday;
SELECT calendar_load('calendar wild
Mon 08:00-09:00');
SELECT calendar_text('wild'), (SELECT count(*) FROM workspan_holiday), (SELECT count(*) FROM workspan_change), (SELECT count(*) FROM workspan_moved);
SELECT calendar_load('calendar wild
# a remark
Mon 08:00-10:00
Mno 08:00-09:00');
SELECT calendar_load('calendar other
Mon 08:00-10:00
holiday 2026-03-21 a
holiday 2026-13-21 b');
SELECT calendar_load('Mon 08:00-10:00');
SELECT calendar_text('wild'), (SELECT count(*) FROM workspan_calendar);
""")

# ---- s5 ----
LOOMS = """
CREATE TABLE log(id INTEGER PRIMARY KEY, loom INTEGER, start TEXT, stop TEXT, reason INTEGER);
WITH RECURSIVE r(i, x) AS (SELECT 1, 12345 UNION ALL SELECT i + 1, (x * 1103515245 + 12345) & 2147483647 FROM r WHERE i < {n})
INSERT INTO log SELECT i, 1 + (x / 7) % 400, strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || ((x / 11) % 525600) || ' minutes'), strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || ((x / 11) % 525600 + 1 + (x / 1000003) % 40) || ' minutes'), 1 + (x / 13) % 19 FROM r;
INSERT INTO log VALUES ({n} + 1, 212, '2025-11-14 09:12', '2026-12-20 10:00', 3), ({n} + 2, 31, '2026-01-07 06:00', '2026-01-18 06:30', 4), ({n} + 3, 305, '2026-03-20 18:00', '2026-03-28 07:00', 19), ({n} + 4, 7, '2026-05-02 00:10', '2026-08-30 12:00', 2);
"""
HALL = """
SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60');
SELECT holiday('hall', '2026-03-21', 'Navro''z'), holiday('hall', '2026-05-09', 'Xotira');
"""
sql("s5_join", 5, HALL + LOOMS.format(n=20000) + """
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) SELECT id, start, stop FROM log ORDER BY (id * 7919) % 20011;
SELECT count(*), sum(span_minutes(span_and(span(w.start, w.stop), span(s.start, s.stop)))) FROM work_spans('hall/C', '2026-01-01', '2026-12-31') w JOIN stops s ON s.start < w.stop AND s.stop > w.start;
SELECT s.id, s.start, s.stop FROM work_spans('hall/B', '2026-05-04', '2026-05-06') w JOIN stops s ON w.stop > s.start AND w.start < s.stop ORDER BY s.id, s.start;
SELECT l.reason, count(*) FROM work_spans('hall/A', '2026-02-01', '2026-03-01') w JOIN stops s ON s.start < w.stop AND s.stop > w.start JOIN log l USING (id) GROUP BY l.reason ORDER BY l.reason;
""")
CASES = ["start < '2026-05-04'", "start <= '2026-03-20 18:00'", "start > '2026-12-30 12:00'", "start >= '2026-12-30 12:00'", "stop < '2026-01-02'", "stop <= '2026-01-18 06:30' AND start > '2026-01-18'", "stop > '2026-12-20'", "stop >= '2026-12-20 10:00'", "start = '2026-03-20 18:00'",
         "stop = '2026-12-20 10:00'", "id = 17", "id = 99999", "start BETWEEN '2026-05-04' AND '2026-05-05'", "start < '2026-05-04' AND stop > '2026-05-04'", "start <= '2026-05-04' AND stop >= '2026-05-04' AND start > '2026-01-01'", "start < '2026-01-01' OR stop > '2026-12-31'",
         "start < '2026-05'", "start > '2026-12-31T'", "start > '2026-12-31 '", "stop < start", "start < NULL", "start IS NOT NULL", "start < 5", "start > 5", "start LIKE '2026-05-04 1%'", "start < '2026-05-04' AND start < '2026-02-01' AND stop > '2026-01-30' AND stop > '2026-01-31 12:00'",
         "id IN (3, 1, 20003)", "id > 19999", "start IN ('2026-03-20 18:00', '2025-11-14 09:12')", "start > '2026-05-04' AND stop < '2026-05-04 12:00'"]
sql("s5_conditions", 5, LOOMS.format(n=5000).replace("5000 + 3", "20003") + "CREATE VIRTUAL TABLE stops USING spanindex;\nINSERT INTO stops SELECT id, start, stop FROM log;\n" + "\n".join(
    f"SELECT (SELECT count(*) || ' ' || total(id) FROM stops WHERE {c}) = (SELECT count(*) || ' ' || total(id) FROM log WHERE {c}), (SELECT count(*) FROM stops WHERE {c});" for c in CASES))
sql("s5_changes", 5, """
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) VALUES (17, '2026-03-20T21:10', '2026-03-20 22:40:00'), (NULL, '2026-03-20', '2026-03-21');
INSERT INTO stops(start, stop) VALUES ('2026-03-19 08:00', '2026-03-19 09:00');
SELECT id, rowid, start, stop FROM stops ORDER BY id;
.fails
INSERT INTO stops(id, start, stop) VALUES (17, '2026-03-20', '2026-03-21');
INSERT INTO stops(start, stop) VALUES ('2026-03-20', '2026-03-20');
INSERT INTO stops(start, stop) VALUES ('monday', '2026-03-20');
.fails
INSERT INTO stops(start, stop) VALUES (NULL, '2026-03-20');
UPDATE stops SET stop = '2026-03-25' WHERE id = 17;
UPDATE stops SET id = 40 WHERE id = 18;
DELETE FROM stops WHERE start < '2026-03-20';
SELECT * FROM stops WHERE stop > '2026-03-20 23:00' ORDER BY id;
BEGIN;
DELETE FROM stops;
INSERT INTO stops(start, stop) VALUES ('2030-01-01', '2030-01-02');
SELECT count(*), min(start) FROM stops;
ROLLBACK;
SELECT count(*), min(start) FROM stops WHERE start > '2026-01-01';
BEGIN;
SAVEPOINT a;
INSERT INTO stops(start, stop) VALUES ('2030-01-01', '2030-01-02');
SELECT count(*) FROM stops WHERE start > '2029-01-01';
ROLLBACK TO a;
SELECT count(*) FROM stops WHERE start > '2029-01-01';
COMMIT;
SELECT name FROM sqlite_master WHERE name LIKE 'stops%' ORDER BY name;
CREATE VIRTUAL TABLE "other one" USING spanindex;
SELECT count(*) FROM "other one";
DROP TABLE stops;
SELECT name FROM sqlite_master WHERE name LIKE 'stops%';
""")
sql("s5_next_day", 5, """
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) VALUES (5, '2026-03-20 21:10', '2026-03-20 22:40'), (3, '2026-03-20 20:00', '2026-03-21 22:40');
.reopen
SELECT * FROM stops WHERE start < '2026-03-20 22:00' AND stop > '2026-03-20 22:40';
INSERT INTO stops(start, stop) VALUES ('2026-03-20 21:10', '2026-03-20 22:50');
SELECT id FROM stops WHERE start < '2026-03-20 22:00' AND stop > '2026-03-20 22:40' ORDER BY id;
SELECT * FROM stops_data ORDER BY id;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
""", os.path.join(TMP, "next.db"))
wr("truth/s5_next_day_10.txt", ask("check_inputs/sql/s5_next_day.sql", 10, os.path.join(TMP, "next10.db")))
sql("s5_more", 5, """
CREATE VIRTUAL TABLE stops USING spanindex(loom, reason);
INSERT INTO stops VALUES (1, '2026-03-20 21:10', '2026-03-20 22:40', 212, 'shaft'), (2, '2026-03-20 08:00', '2026-03-20 08:05', 31, NULL), (3, '2026-03-19 08:00', '2026-03-22', 2.5, x'00ff');
SELECT * FROM stops WHERE start < '2026-03-21' AND stop > '2026-03-20 12:00' ORDER BY id;
SELECT id, typeof(loom), typeof(reason) FROM stops ORDER BY id;
SELECT id FROM stops WHERE loom = 31;
UPDATE stops SET reason = 'thread' WHERE loom = 31;
SELECT reason, count(*) FROM stops GROUP BY reason ORDER BY reason;
SELECT id, loom, reason FROM stops_data ORDER BY id;
""")
sql("s5_in", 5, HALL + """
SELECT worktime_in('hall', '2026-03-20 04:00/2026-03-20 07:00,2026-03-21 04:00/2026-03-23 08:00'), worktime_in('hall/C', '2026-03-20 04:00/2026-03-20 07:00'), worktime_in('hall', NULL);
SELECT calendar('p', 'Mon-Fri 08:00-12:00;Tue 13:00-14:00;round 15'), worktime_in('p', '2026-03-02 08:07/2026-03-02 09:00,2026-03-03 08:00/2026-03-03 13:08');
SELECT worktime_in('hall', 'now');
""")
wr("check_inputs/sql/looked_a.sql", HALL + LOOMS.format(n=100000) + """
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) SELECT id, start, stop FROM log;
SELECT count(*) >= 0 FROM stops WHERE start < '2000-01-01';
SELECT spanindex_looked() >= 0;
SELECT count(*), (SELECT count(*) FROM work_spans('hall/C', '2026-01-01', '2026-12-31')) FROM work_spans('hall/C', '2026-01-01', '2026-12-31') w JOIN stops s ON s.start < w.stop AND s.stop > w.start;
SELECT spanindex_looked();
""")
wr("check_inputs/sql/looked_b.sql", open("check_inputs/sql/looked_a.sql").read().replace("hall/C', '2026-01-01', '2026-12-31'", "hour', '2026-06-01', '2026-06-11'").replace("SELECT holiday('hall', '2026-03-21'", "SELECT calendar('hour', 'Mon-Sun " + " ".join(f"{h:02d}:{m:02d}-{h:02d}:{m + 1:02d}" for h in range(24) for m in (0, 10, 20, 30, 40, 50)) + "');\nSELECT holiday('hall', '2026-03-21'"))
for n in "ab":
    for b in ("",):
        print("looked", n, b, ask(f"check_inputs/sql/looked_{n}.sql", 5, REF_BUG=b).split("\n")[-4:])

# ---- s6 ----
sql("s6_slot", 6, HALL + """
SELECT work_slot('hall', NULL, '2026-03-19 15:20', 180), work_slot('hall/A', NULL, '2026-03-19 15:20', 180), work_slot('hall/A', NULL, '2026-03-19 15:20', 481);
SELECT work_slot('hall/A', '2026-03-20 06:00/2026-03-20 08:00,2026-03-20 10:59/2026-03-20 11:00', '2026-03-20', 180), work_slot('hall/A', '2026-03-20 08:59/2026-03-20 11:01', '2026-03-20', 180);
SELECT work_slot('hall', '2026-03-19 00:00/2026-03-23 06:00', '2026-03-19', 60), work_slot('hall', '2026-03-19 06:30/2026-03-19 07:00', '2026-03-19 06:30', 1);
SELECT work_slot('hall', NULL, '2026-03-19', 0);
SELECT work_slot('hall', 'loom 212', '2026-03-19', 10);
SELECT work_slot('hall', NULL, NULL, 10);
""")
wild("s6_slots", 6, 61, 320, night=True, moves=True, slots=True)
R = random.Random("depth")
v = [(29500000 * 60 + R.randrange(9000) * 60, R.randrange(1, 700) * 60, g) for g in range(5) for _ in range(40)]
rows = ", ".join(f"({g}, '{M.S(a)}', '{M.S(a + d)}')" for a, d, g in v)
got = sql("s6_depth", 6, f"""
CREATE TABLE v(g INTEGER, start TEXT, stop TEXT);
INSERT INTO v VALUES {rows};
SELECT g, span_depth(start, stop) FROM v GROUP BY g ORDER BY g;
SELECT span_depth(start, stop) FROM v;
SELECT span_depth(start, stop) FROM v WHERE g = 77;
INSERT INTO v VALUES (9, '2026-01-01', '2026-01-02'), (9, '2026-01-02', '2026-01-03'), (9, NULL, '2026-01-03');
SELECT span_depth(start, stop) FROM v WHERE g = 9;
""")
assert got == "".join(f"{g}|{M.depth([(a, a + d) for a, d, h in v if h == g])}\n" for g in range(5)) + f"{M.depth([(a, a + d) for a, d, _ in v])}\n0\n1\n", got
sql("s6_cycle", 6, """
SELECT calendar('fours', 'cycle 4 2026-01-05
1 A 08:00-20:00
2 B 20:00-08:00');
SELECT start, stop FROM work_spans('fours', '2026-01-04', '2026-01-12');
SELECT is_work('fours', '2025-12-28 09:00'), is_work('fours', '2025-12-29 09:00'), is_work('fours', '1990-01-01 12:00'), worktime('fours/B', '2026-01-01', '2027-01-01');
SELECT holiday('fours', '2026-01-09', 'x'), move_day('fours', '2026-01-13', '2026-01-15'), start, stop FROM work_spans('fours', '2026-01-08', '2026-01-19');
SELECT calendar('a', 'cycle 4;1 08:00-20:00');
SELECT calendar('a', 'cycle 4 2026-01-05;5 08:00-20:00');
SELECT calendar('a', 'cycle 4 2026-01-05;Mon 08:00-20:00');
SELECT calendar('a', 'Mon 08:00-20:00;cycle 4 2026-01-05');
SELECT calendar('a', 'round 15;eve 30;cycle 3 2026-01-05;1-2,3 08:00-20:00') IS NOT NULL;
""".replace("round 15;", ""))
wild("s6_cycles", 6, 62, 320, night=True, moves=True, cycle=True, names=True, extra="eve")

# ---- s7 ----
OOM = {
    "spans": ["SELECT span('2026-03-20 22:00', '2026-03-21'), span_minus('2026-03-20/2026-03-22', '2026-03-20 12:00/2026-03-20 13:00'), span_or('2026-03-20/2026-03-22', '2026-04-20 12:00/2026-04-20 13:00')",
              "CREATE TABLE t(v TEXT, a TEXT, b TEXT)", "INSERT INTO t SELECT span(start, stop), start, stop FROM span_each('" + ",".join(f"2026-03-{d:02d} 08:00/2026-03-{d:02d} 17:00" for d in range(1, 31)) + "')",
              "SELECT span_union(v), span_depth(a, b), span_minutes(span_union(v)) FROM t", "SELECT a > '2026-03-15', span_union(v) FROM t GROUP BY 1", "CREATE INDEX t_m ON t(span_minutes(v))", "SELECT count(*) FROM t WHERE span_minutes(v) = 540"],
    "calendars": ["SELECT calendar('hall', 'Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00;eve 60')", "SELECT holiday('hall', '2026-03-21', 'Navro''z')", "SELECT move_day('hall', '2026-03-23', '2026-03-15')", "SELECT calendar('hall', 'Mon-Sun 08:00-20:00', '2026-07-01')",
                  "SELECT worktime('hall', '2026-03-01', '2026-12-01'), work_after('hall/C', '2026-03-01', 4800), is_work('hall', '2026-03-20 23:00')", "SELECT worktime_in('hall', '2026-03-20/2026-03-22'), work_slot('hall', '2026-03-02 06:00/2026-03-02 13:00', '2026-03-02', 90)",
                  "SELECT * FROM work_spans('hall', '2026-03-01', '2026-04-01')", "SELECT name, worktime(name || '/A', '2026-03-01', '2026-04-01') FROM workspan_calendar", "SELECT calendar_text('hall')", "SELECT calendar_load(replace(calendar_text('hall'), 'calendar hall', 'calendar hall 2') || 'moved 2026-05-04 2026-05-03')",
                  "SELECT * FROM workspan_calendar, workspan_holiday, workspan_moved, workspan_change"],
    "index": ["CREATE VIRTUAL TABLE stops USING spanindex(loom, reason)", "INSERT INTO stops SELECT n, start, stop, n * 7 % 5, 'reason ' || n FROM span_each('" + ",".join(f"2026-03-{d:02d} {h:02d}:00/2026-03-{d:02d} {h:02d}:30" for d in range(1, 13) for h in (3, 9, 15)) + "')",
              "SELECT id, start, reason FROM stops WHERE start < '2026-03-05' AND stop > '2026-03-04 10:00'", "UPDATE stops SET reason = 'x', stop = '2026-04-01' WHERE id = 3", "DELETE FROM stops WHERE start > '2026-03-10'", "SELECT loom, count(*), max(stop) FROM stops GROUP BY loom", "SELECT a.id, b.id FROM stops a JOIN stops b ON a.start < b.stop AND b.start < a.stop AND a.id < b.id",
              "ALTER TABLE stops RENAME TO halts", "SELECT count(*), sum(loom) FROM halts", "DROP TABLE halts", "SELECT count(*) FROM sqlite_master WHERE name LIKE '%data'"],
}
for n, s in OOM.items():
    wr(f"check_inputs/oom/{n}.sql", "\n".join(s) + "\n")
subprocess.run(["gcc", "-I", "samples/sqlite", "check_inputs/tools/oom.c", "-o", os.path.join(TMP, "oom"), "-l:libsqlite3.so.0"], check=True)
for n in OOM:
    for b in ("", "quiet"):
        r = subprocess.run([os.path.join(TMP, "oom"), SO, f"check_inputs/oom/{n}.sql", os.path.join(TMP, "oom.db")], capture_output=True, text=True, env={**os.environ, "REF_STAGE": "7", "REF_BUG": b})
        print("oom", n, b, r.returncode, r.stdout.strip().split("\n")[-1])
        assert b or r.stdout == "statements=all nomem=many loads=many other=0 wrong=0 close=0 left=nothing\n", r.stdout
sql("s7_night", 7, """
SELECT span_minutes(17);
SELECT span_minutes(x'6c6f6f6d'), 1;
SELECT span('7.30', '2026-03-20');
SELECT span(20260320, '2026-03-21');
SELECT span_minutes('Bugun soat yettidan boshlab loom ikki yuz o''n ikki to''xtab turibdi, sababini hech kim bilmaydi');
SELECT span('ЎзбекистонЎзбекистонЎзбекистонЎзбекистонЎзбекистон', '2026-03-20');
SELECT span_minutes('a' || 'ЎзбекистонЎзбекистонЎзбекистонЎзбекистонЎзбекистон');
WITH RECURSIVE r(i) AS (SELECT 0 UNION ALL SELECT i + 1 FROM r WHERE i < 99999) SELECT length(span_union(strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || (2 * i) || ' minutes') || '/' || strftime('%Y-%m-%d %H:%M', '2026-01-01', '+' || (2 * i + 1) || ' minutes'))) FROM r;
SELECT calendar('long', 'Mon 08:00-09:00' || replace(hex(zeroblob(60000)), '0', ' ;Mon 10:00-11:00')), worktime('long', '2026-03-02', '2026-03-09');
SELECT calendar('hall', 'Mon-Sat 06:00-14:00'), calendar('fine', 'Mon 06:00-07:00');
UPDATE workspan_calendar SET rule = 'Mno 06:00-14:00' WHERE name = 'hall';
SELECT worktime('hall', '2026-03-01', '2026-03-09');
SELECT * FROM work_spans('hall', '2026-03-01', '2026-03-09');
SELECT calendar_text('hall');
SELECT worktime('fine', '2026-03-01', '2026-03-09');
SELECT calendar('hall', 'Mon 06:00-14:00'), worktime('hall', '2026-03-01', '2026-03-09'), holiday('hall', '2026-03-05', 'x');
UPDATE workspan_holiday SET day = 'Navruz';
SELECT is_work('hall', '2026-03-02 10:00');
""")


def build(path, stage, script):
    """a database as the extension of that session leaves it"""
    p = os.path.join(TMP, "build.sql")
    wr(p, script)
    out = ask(p, stage, path)
    assert "error" not in out, out[-500:]
    os.environ["REF_STAGE"] = str(stage)
    c = sqlite3.connect(path, isolation_level=None)
    c.enable_load_extension(True)
    c.load_extension(SO)
    c.execute("VACUUM")
    c.close()


build("check_inputs/db/plain.db", 1, "CREATE TABLE crew(name TEXT, free TEXT);\nINSERT INTO crew VALUES ('Rustam', '2026-03-21/2026-03-22');\n")
build("check_inputs/db/two.db", 2, "SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00;round 15');\nSELECT holiday('office', '2026-03-21', 'Navro''z');\n")
RO = """
SELECT name, span_minutes(free) FROM crew;
SELECT worktime('office', '2026-03-16', '2026-03-23');
SELECT count(*) FROM sqlite_master;
"""
sql("s7_read_plain", 7, RO, "check_inputs/db/plain.db", "ro")
sql("s7_read_two", 7, """
SELECT worktime('office', '2026-03-16', '2026-03-23'), work_after('office', '2026-03-20 16:00', 120);
SELECT count(*), sum(minutes) FROM work_spans('office', '2026-03-16', '2026-03-23');
.fails
SELECT calendar('office', 'Mon 08:00-09:00');
.fails
SELECT holiday('office', '2026-03-17', 'x');
SELECT worktime('office', '2026-03-16', '2026-03-23');
""", "check_inputs/db/two.db", "ro")

# ---- s8 ----
PAY = "Mon-Fri 08:00-12:00 13:00-17:00;Sat 08:00-13:00"
sql("s8_gone", 8, f"""
SELECT calendar('new', '{PAY};round 15');
CREATE TABLE IF NOT EXISTS workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL);
INSERT INTO workspan_calendar VALUES ('pay', '{PAY};round 15'), ('ten', 'round 10;Mon 08:00-09:00');
SELECT worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00'), worktime('pay', '2026-03-04 08:00', '2026-03-04 08:07'), worktime('ten', '2026-03-02 08:01', '2026-03-03');
SELECT worktime_in('pay', '2026-03-04 08:07/2026-03-04 09:00,2026-03-04 13:08/2026-03-04 14:00');
SELECT calendar_text('pay'), calendar_text('ten');
SELECT calendar_load(calendar_text('pay')), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT calendar_load('calendar x
Mon 08:00-09:00
round 15');
SELECT calendar('new', '{PAY}'), worktime('new', '2026-03-04 08:07', '2026-03-04 17:00');
""")
foreman("s8_wspan", 8, ("pay.cal", "minutes", "2026-03-04 08:07", "2026-03-04 17:00"), ("pay.cal", "minutes", "2026-03-02", "2026-03-23"), ("hall.cal", "minutes", a, "2026-03-24 06:00"))
OFF = [f"CREATE TABLE workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL);\nCREATE TABLE workspan_change(calendar TEXT NOT NULL, since TEXT NOT NULL, rule TEXT NOT NULL, PRIMARY KEY(calendar, since));\nINSERT INTO workspan_calendar VALUES ('pay', '{PAY};round 15'), ('night', 'Mon-Sat 22:00-06:00;round 15'), ('exact', '{PAY}');\n"
       "INSERT INTO workspan_change VALUES ('night', '2026-02-11', 'Mon-Sat 04:00-16:07;round 30');"]
R, W8 = random.Random("owed"), [""]
cals = {"pay": M.Calendar(PAY + ";round 15"), "night": M.Calendar("Mon-Sat 22:00-06:00;round 15", [("2026-02-11", "Mon-Sat 04:00-16:07;round 30")]), "exact": M.Calendar(PAY)}
for _ in range(120):
    n = R.choice(["pay", "pay", "night", "exact"])
    t = M.T("2026-02-01") + R.randrange(30 * 1440) * 60
    u = t + R.choice([R.randrange(700), R.randrange(9000)]) * 60
    OFF.append(f"SELECT rounded_off('{n}', '{M.S(t)}', '{M.S(u)}');")
    W8.append(str(cals[n].minutes(t, u) - cals[n].minutes(t, u, rounded=True)))
assert sql("s8_owed", 8, "\n".join(OFF)) == "\n".join(W8[1:]) + "\n"
sql("s8_months", 8, OFF[0] + """
SELECT month, exact, paid, owed FROM rounded_off_months('pay', '2026-01-15 09:20', '2026-04-03 10:11');
SELECT * FROM rounded_off_months('night', '2026-01-31', '2026-03-01');
SELECT count(*) FROM rounded_off_months('exact', '2026-03-01', '2026-03-01');
SELECT sum(owed), rounded_off('night', '2026-01-01', '2026-06-01') FROM rounded_off_months('night', '2026-01-01', '2026-06-01');
SELECT * FROM rounded_off_months('nobody', '2026-01-01', '2026-06-01');
""")

# ---- s9 ----
build("check_inputs/db/hall2.db", 5, HALL + f"""
SELECT calendar('hall', 'Mon-Sat A 07:00-15:00 B 15:00-23:00 C 23:00-07:00', '2026-07-01');
SELECT move_day('hall', '2026-03-23', '2026-03-15');
SELECT calendar('pay', '{PAY};round 15');
""" + LOOMS.format(n=2000) + """
CREATE VIRTUAL TABLE stops USING spanindex(loom, reason);
INSERT INTO stops SELECT id, start, stop, loom, reason FROM log;
DROP TABLE log;
CREATE VIRTUAL TABLE visits USING spanindex;
INSERT INTO visits(start, stop) VALUES ('2026-03-20 10:00', '2026-03-20 11:30');
CREATE TABLE stop(loom INTEGER, v TEXT, minutes INTEGER GENERATED ALWAYS AS (span_minutes(v)) STORED);
INSERT INTO stop(loom, v) VALUES (1, '2026-03-20 10:00/2026-03-20 11:30'), (2, '2026-03-20/2026-03-23');
CREATE INDEX stop_m ON stop(span_minutes(v));
CREATE VIEW march AS SELECT w.start, count(*) AS n FROM work_spans('hall', '2026-03-01', '2026-04-01') w JOIN stops s ON s.start < w.stop AND s.stop > w.start GROUP BY w.start;
""")
shutil.copyfile("check_inputs/db/hall2.db", "samples/db/hall2-2026.db")
ASK = """
SELECT count(*), min(start), max(stop), sum(loom) FROM stops;
SELECT s.id, s.start, s.stop, s.loom FROM stops s WHERE s.start < '2026-03-20 12:00' AND s.stop > '2026-03-20 06:00' ORDER BY s.id;
SELECT * FROM march ORDER BY start;
SELECT worktime('hall', '2026-01-01', '2027-01-01'), worktime('hall/C', '2026-06-28', '2026-07-05'), worktime('pay', '2026-03-04 08:07', '2026-03-04 17:00');
SELECT loom, minutes FROM stop WHERE span_minutes(v) = 90 ORDER BY loom, minutes;
SELECT * FROM visits ORDER BY id;
"""
LOOK = """
SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_autoindex%' ORDER BY name;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT * FROM workspan_calendar ORDER BY name;
SELECT * FROM workspan_holiday ORDER BY day;
SELECT id, start, typeof(start), stop, typeof(stop) FROM stops_data WHERE id > 1998 ORDER BY id;
SELECT * FROM visits_data ORDER BY id;
PRAGMA integrity_check;
"""
D2 = "check_inputs/db/hall2.db"


def old(name, stage, text, *how, db=D2):
    p = os.path.join(TMP, "work.db")
    shutil.copyfile(db, p)
    return sql(name, stage, text, p, *how)


first = old("s9_read", 5, ASK)
new = old("s9_read", 9, ASK)
assert first.replace("|480\n", "|473\n") == new != first, (first, new)
assert old("s9_cd", 9, ASK, "ro") == new
WRITE = """
INSERT INTO stops VALUES (9001, '2026-03-20 07:00', '2026-03-20 07:30', 5, 1);
UPDATE stops SET stop = '2026-03-20 12:00' WHERE id = 1540;
DELETE FROM stops WHERE id = 1999;
INSERT INTO visits(start, stop) VALUES ('2026-04-01T08:00:00', '2026-04-01 09:00');
SELECT holiday('hall', '2026-09-01', 'Mustaqillik kuni'), calendar('shop', 'Mon-Sat 09:00-18:00'), calendar('hall', 'Mon-Fri A 08:00-20:00', '2027-01-01');
"""
w9 = old("s9_stays", 9, WRITE + LOOK + ASK)
assert old("s9_stays", 5, WRITE + LOOK) == w9[:len(old("s9_stays", 5, WRITE + LOOK))], "the old version would have left another file"
old("s9_stays", 9, WRITE + LOOK + ASK)
old("s9_two", 9, """
SELECT worktime('office', '2026-03-16', '2026-03-23');
SELECT calendar('office', 'Mon 08:00-09:00', '2026-04-01'), move_day('office', '2026-03-23', '2026-03-22');
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT workspan_version();
""", db="check_inputs/db/two.db")
sql("s9_fresh", 9, """
CREATE VIRTUAL TABLE stops USING spanindex(loom);
INSERT INTO stops(start, stop, loom) VALUES ('2026-03-20 10:00', '2026-03-20 11:30', 7), ('1960-01-01', '2026-03-20 10:30', 8);
SELECT * FROM stops_data;
SELECT * FROM workspan_meta;
SELECT m.name, p.name, upper(p.type), p."notnull", p.pk FROM sqlite_master m, pragma_table_info(m.name) p WHERE m.type = 'table' AND m.sql NOT LIKE 'create virtual%' ORDER BY m.name, p.cid;
SELECT * FROM stops WHERE start < '2026-03-20 11:00' AND stop > '2026-03-20 10:30';
SELECT workspan_version();
""")
sql("s9_seconds", 9, """
SELECT span('2026-03-20 22:00:17', '2026-03-21 06:00:00'), span_minutes('2026-03-20 22:00:17/2026-03-20 22:01:47'), span_minutes('2026-03-20 22:00:17/2026-03-20 22:02:17'), typeof(span_minutes('2026-03-20 22:00:17/2026-03-20 22:02:17'));
SELECT span('2026-03-20 22:00:60', '2026-03-21');
SELECT span_union(v) FROM (SELECT '2026-03-20 22:00:17/2026-03-20 22:00:20' AS v UNION ALL SELECT '2026-03-20 22:00:20/2026-03-20 22:00:30');
SELECT calendar('o', 'Mon-Fri 08:00-12:00 13:00-17:00'), worktime('o', '2026-03-04 08:00:30', '2026-03-04 09:00'), worktime('o', '2026-03-04 08:00:30', '2026-03-05 08:00:30'), is_work('o', '2026-03-04 11:59:59'), is_work('o', '2026-03-04 12:00:00');
SELECT work_after('o', '2026-03-04 08:00:30', 1.5), work_after('o', '2026-03-04 11:59:45', 1), work_after('o', '2026-03-04 08:00', 0.01), work_after('o', '2026-03-04 08:00', 90.5);
SELECT minutes FROM work_spans('o', '2026-03-04 11:59:45', '2026-03-04 13:00:15');
CREATE VIRTUAL TABLE stops USING spanindex;
INSERT INTO stops(id, start, stop) VALUES (1, '2026-03-04 11:59:45', '2026-03-04 13:00:15'), (2, '2026-03-04 11:59:46', '2026-03-04 12:00');
SELECT * FROM stops WHERE start <= '2026-03-04 11:59:45' AND stop > '2026-03-04 13:00';
SELECT * FROM stops WHERE start > '2026-03-04 11:59:45';
SELECT start, stop FROM stops_data ORDER BY id;
""")
old("s9_seconds_old", 9, "INSERT INTO visits(start, stop) VALUES ('2026-04-01 08:00:01', '2026-04-01 09:00');\nINSERT INTO visits(start, stop) VALUES ('2026-04-01 08:00:00', '2026-04-01 09:00');\nSELECT * FROM visits ORDER BY id;\n")
old("s9_upgrade", 9, "SELECT workspan_version();\nSELECT workspan_upgrade();\nSELECT workspan_version();\nSELECT workspan_upgrade();\n" + LOOK + ASK + WRITE + "INSERT INTO visits(start, stop) VALUES ('2026-04-01 08:00:01', '2026-04-01 09:00');\nSELECT * FROM visits ORDER BY id;\nSELECT * FROM stops_data WHERE id IN (1540, 9001);\n.reopen\n" + ASK)
build(os.path.join(TMP, "three.db"), 9, HALL + "CREATE VIRTUAL TABLE stops USING spanindex;\nUPDATE workspan_meta SET value = 3;\n")
shutil.copyfile(os.path.join(TMP, "three.db"), "check_inputs/db/three.db")
old("s9_newer", 9, "SELECT worktime('hall', '2026-03-01', '2026-03-09');\nSELECT * FROM stops;\nSELECT calendar('x', 'Mon 08:00-09:00');\nSELECT span_minutes('2026-03-01/2026-03-02');\nSELECT count(*) FROM workspan_calendar;\n", db="check_inputs/db/three.db")

# ---- s10 ----
sql("s10_wall", 10, HALL + """
SELECT holiday('hall', '2026-03-08', 'Xalqaro xotin-qizlar kuni'), move_day('hall', '2026-03-23', '2026-03-15');
SELECT line FROM wall('hall', '2026-03');
SELECT line FROM wall('hall/C', '2026-05');
SELECT calendar('mixed', 'Mon-Fri 08:00-12:00 13:00-17:00;Fri L 18:00-19:00 E1 06:00-07:00;Sat A 01:00-02:00 B 02:00-03:00 C 03:00-04:00 D 04:00-05:00 E 05:00-06:00 F 06:00-07:00 G 07:00-08:00'), holiday('mixed', '2026-02-13', 'Friday, the 13th');
SELECT line FROM wall('mixed', '2026-02');
SELECT count(*) FROM wall('hall', '2026-08');
SELECT * FROM wall('hall', '2026-13');
SELECT * FROM wall('nobody', '2026-03');
""")
sql("s10_uz", 10, HALL + "SELECT line FROM wall('hall', '2026-03', 'uz');\nSELECT line FROM wall('hall', '2026-09', 'uz') LIMIT 2;\nSELECT line FROM wall('hall', '2026-03', 'ru');\n")
foreman("s10_wspan", 10, ("hall.cal", "wall", "2026-03"), ("hall.cal", "wall", "2026-07"), ("hall.cal/B", "wall", "2026-03"), ("wild.cal", "wall", "2026-04"))
foreman("s10_wspan_uz", 10, ("hall.cal", "wall", "2026-09", "uz"), ("hall.cal", "wall", "2026-09", "en"))
wr("check_inputs/sql/s10_ics.sql", "SELECT calendar_load(" + Q(open("samples/hall.cal", encoding="utf-8").read().replace("Navro'z\n", "Navro'z, bahor bayrami; " + "ҳамма ҳолда ишламаймиз, " * 4 + "\\ 1\n")) + ");\n")


def ics(nm, x, y):
    c = sqlite3.connect(":memory:", isolation_level=None)
    c.enable_load_extension(True)
    os.environ["REF_STAGE"] = "10"
    c.load_extension(SO)
    c.execute(open("check_inputs/sql/s10_ics.sql", encoding="utf-8").read())
    wr(os.path.join(TMP, "a.ics"), c.execute("SELECT calendar_ics(?, ?, ?)", (nm, x, y)).fetchone()[0].replace("\r\n", "\n"))
    return subprocess.run([sys.executable, "-I", "check_inputs/tools/ics.py", SO, "check_inputs/sql/s10_ics.sql", nm, x, y], capture_output=True, text=True, check=True, env={**os.environ, "REF_STAGE": "10"}).stdout


for n, x in (("month", ("hall", "2026-03-15", "2026-03-26")), ("shift", ("hall/C", "2026-06-29 12:00", "2026-07-04"))):
    wr(f"truth/s10_ics_{n}.txt", ics(*x))
shutil.rmtree(TMP)
