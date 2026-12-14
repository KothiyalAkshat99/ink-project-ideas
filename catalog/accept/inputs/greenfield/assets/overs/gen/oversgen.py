"""Generate the overs card's samples, check inputs and truth. Deterministic (random.Random seeds below), stdlib only.

Run from the assets folder: python3 -I gen/oversgen.py [--cricsheet DIR]
--cricsheet DIR points at an unpacked Cricsheet psl_json.zip (https://cricsheet.org/downloads/psl_json.zip, ODC-BY 1.0)
and re-makes the anonymised files under samples/cricsheet/; without it the committed anonymised files are reused.
"""
from __future__ import annotations

import io
import json
import os
import random
import re
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"

FIRST = ["Bilal", "Hamza", "Usman", "Faisal", "Zain", "Adeel", "Saad", "Ahmed", "Ali", "Umair", "Waqas", "Imran",
         "Asad", "Fahad", "Haris", "Kamran", "Naveed", "Rizwan", "Sohail", "Tahir", "Yasir", "Junaid", "Danish",
         "Shoaib", "Zeeshan", "Abdul Rehman", "Muhammad Usman", "Muhammad Asif", "Muhammad Bilal", "Muhammad Ali",
         "Talha", "Hassan", "Owais", "Saqib", "Nauman", "Atif", "Azhar", "Faraz", "Hammad", "Jawad", "Moeez", "Rehan",
         "Sufyan", "Wahab", "Zubair", "Arslan", "Babar", "Ehsan", "Ghulam Abbas", "Khurram"]
LAST = ["Riaz", "Qureshi", "Tariq", "Ali", "Abbas", "Shah", "Malik", "Butt", "Chaudhry", "Khan", "Iqbal", "Javed",
        "Mirza", "Rana", "Sheikh", "Akhtar", "Aslam", "Bhatti", "Cheema", "Dar", "Gill", "Hashmi", "Kazmi", "Mughal",
        "Naqvi", "Rizvi", "Saleem", "Warraich", "Yousaf", "Zafar", "Anwar", "Baig", "Farooq", "Hanif", "Latif"]
CLUBS = {
    "A": ["Mozang Gymkhana", "Ichhra Sports", "Garhi Shahu CC", "Samanabad Greens", "Shadman Cricket Club",
          "Sanda Eagles", "Krishan Nagar Gymkhana", "Baghbanpura Stars", "Data Nagar CC", "Canal View Club"],
    "B": ["Wahdat Colony CC", "Islampura Lions", "Gulberg Strikers", "Township Tigers", "Johar Town Club",
          "Faisal Town CC", "Ravi Road Sports", "Shahdara United", "Walled City CC", "Cantt Gymkhana"],
    "C": ["Raiwind Road XI", "Thokar Niaz Baig CC", "Bhatti Gate Sports", "Lohari Gate CC", "Mall Road Wanderers",
          "Ferozepur Road CC", "Multan Road Rangers", "Sabzazar Eagles", "Allama Iqbal Town CC", "Kot Lakhpat Stars"],
}
GROUNDS = ["Shadman Oval", "Canal View Ground", "Johar Town Club Ground", "Model Colony Park", "Ravi Bank Ground",
           "Old Campus Ground"]
ZONES = ["fine-leg", "square-leg", "midwicket", "long-on", "long-off", "cover", "point", "third-man"]
HOME = "Mozang Gymkhana"


def w(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


# ------------------------------------------------------------------------------------------------ register
def build_register():
    rng = random.Random(2901)
    used, reg = set(), []
    pid = 1000
    for div in "ABC":
        for club in CLUBS[div]:
            for _ in range(15):
                while True:
                    n = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
                    if n not in used and len(n.split()) <= 3:
                        break
                used.add(n)
                pid += 1
                reg.append(dict(id=f"P{pid}", name=n, club=club, div=div))
    return reg


def aliases_of(name):
    out = []
    if name.startswith("Muhammad "):
        rest = name[9:]
        out += [f"M. {rest}", f"Mohammad {rest}", f"Muhammed {rest}", f"Mhd {rest}"]
    if name.startswith("Abdul Rehman"):
        out.append("Abdur Rehman" + name[12:])
    if name.startswith("Zeeshan"):
        out.append("Zishan" + name[7:])
    if name.startswith("Shoaib"):
        out.append("Shoeb" + name[6:])
    if name.startswith("Ghulam Abbas"):
        out.append("G. Abbas" + name[12:])
    return out


def alias_fn(reg):
    amap = {}
    for p in reg:
        for a in aliases_of(p["name"]):
            amap[a] = p["name"]
    names = sorted(amap, key=len, reverse=True)
    rx = re.compile("|".join(re.escape(n) for n in names)) if names else None

    def fn(line):
        return rx.sub(lambda m: amap[m.group(0)], line) if rx else line
    return fn


# ------------------------------------------------------------------------------------------------ match simulator
def simulate(rng, header, xi1, xi2, *, zones_for=None, retire=None, max_lines=None, players=11):
    """Simulate a whole match; return the book text. Every line is checked by the reference model as it is made."""
    m = M.Match(header, 1, players)
    body = []

    def feed(ln):
        m.feed(ln)
        body.append(ln)

    for inn_no, (bat_xi, bowl_xi) in enumerate([(xi1, xi2), (xi2, xi1)], 1):
        team = header["teams"].split(" v ")[0 if inn_no == 1 else 1]   # the side batting first is named first
        feed(f"innings {team}")
        order = list(bat_xi)
        feed(f"bat {order[0]}, {order[1]}")
        nxt = 2
        bowlers = list(bowl_xi[-6:])
        rng.shuffle(bowlers)
        inn = m.cur
        retired_done = False
        while not m.finished(inn):
            if inn.bowler is None:
                cands = [b for b in bowlers if b != inn.prev_over_bowler and
                         inn.bowl.get(b, {}).get("overs_done", 0) < m.max_bowler]
                weights = [6 - inn.bowl.get(b, {}).get("overs_done", 0) + (3 if i < 4 else 0)
                           for i, b in enumerate(cands)]
                feed("bowl " + rng.choices(cands, weights)[0])
            r = rng.random()
            fh = inn.free_hit
            tok = None
            if r < 0.045 and not fh:
                how = rng.choices(["c", "b", "lbw", "st", "cb", "hw", "ro"], [55, 20, 10, 4, 3, 1, 7])[0]
                fielders = [x for x in bowl_xi if x != inn.bowler]
                if how == "c":
                    tok = f"W c {rng.choice(fielders)}"
                elif how == "st":
                    tok = f"W st {bowl_xi[1]}"
                elif how == "ro":
                    runs = rng.choice(["", "", "1 "])
                    tok = f"{runs}W ro {rng.choice(['striker', 'non-striker'])} {rng.choice(fielders)}"
                else:
                    tok = f"W {how}"
            elif r < 0.06 and fh:
                tok = f"W ro non-striker {rng.choice(bowl_xi)}"
            else:
                tok = rng.choices([".", "1", "2", "3", "4", "6", "4r", "wd", "wd+1", "wd+4", "nb", "nb+1", "nb+4",
                                   "lb1", "lb4", "b1", "b4"],
                                  [380, 280, 80, 10, 85, 30, 2, 35, 3, 2, 8, 2, 1, 14, 3, 4, 1])[0]
                if zones_for == team and re.fullmatch(r"[1-6]|4r|nb\+[1-6]", tok) and rng.random() < 0.9:
                    tok += "@" + rng.choice(ZONES)
            feed(tok)
            if inn.need_in and not m.finished(inn):
                feed(f"in {order[nxt]}")
                nxt += 1
            if retire and not retired_done and team == retire[0] and inn.legal == retire[1] and not inn.need_in:
                name = inn.striker
                feed(f"retired {name}")
                feed(f"in {order[nxt]}")
                nxt += 1
                retired_done = True
            if max_lines and len(body) >= max_lines:
                break
        if max_lines and len(body) >= max_lines:
            break
    head = "overs-book 1\n" + "".join(f"{k} {v}\n" for k, v in header.items()) + "---\n"
    return head + "\n".join(body) + "\n", m


def header_for(match, date, ground, comp, t1, t2, toss, overs, scorer):
    return {"match": match, "date": date, "ground": ground, "competition": comp, "teams": f"{t1} v {t2}",
            "toss": toss, "overs": str(overs), "scorer": scorer}


def xi(rng, reg, club):
    squad = [p["name"] for p in reg if p["club"] == club]
    pick = squad[:]
    rng.shuffle(pick)
    return pick[:11]


SCORERS = {}


def scorer_for(club):
    if club == HOME:
        return "Tariq Hameed"
    return SCORERS.setdefault(club, f"{random.Random(club).choice(FIRST[:24])} {random.Random(club + 'x').choice(LAST)}")


def season_books(reg, season, div, rng, zones=False, retire_match=None):
    clubs = CLUBS[div]
    overs = 25 if div == "C" else 30
    books = []
    # single round robin (circle method), 9 rounds of 5, Sundays from mid-January
    teams = clubs[:]
    import datetime as dt
    d0 = dt.date(season, 1, 12)
    while d0.weekday() != 6:
        d0 += dt.timedelta(days=1)
    for rnd in range(9):
        pairs = [(teams[i], teams[-1 - i]) for i in range(5)]
        teams = [teams[0]] + [teams[-1]] + teams[1:-1]
        date = (d0 + dt.timedelta(days=7 * rnd)).isoformat()
        for k, (a, b) in enumerate(pairs, 1):
            if rnd % 2:
                a, b = b, a
            mid = f"RCCL-{season}-{div}-R{rnd + 1:02d}-M{k}"
            ground = GROUNDS[(rnd + k) % len(GROUNDS)]
            toss_win = rng.choice([a, b])
            decision = rng.choice(["bat", "field"])
            t1, t2 = (a, b)
            hdr = header_for(mid, date, ground, f"RCCL Division {div}", t1, t2, f"{toss_win} {decision}", overs,
                             scorer_for(HOME if HOME in (a, b) else a))
            if decision == "field":
                bat_first = b if toss_win == a else a
            else:
                bat_first = toss_win
            hdr["toss"] = f"{toss_win} {decision}"
            # toss line semantic is informational; the simulator reads who bats first from the order of teams below
            first, second = (a, b) if bat_first == a else (b, a)
            hdr["teams"] = f"{first} v {second}"
            hdr["toss"] = f"{toss_win} {decision}"
            hdr_sim = dict(hdr)
            hdr_sim["toss"] = "x bat"
            text, m = simulate(rng, hdr_sim, xi(rng, reg, first), xi(rng, reg, second),
                               zones_for=HOME if zones and HOME in (a, b) else None,
                               retire=(retire_match[1], retire_match[2]) if retire_match and retire_match[0] == mid else None)
            text = text.replace("toss x bat", f"toss {toss_win} {decision}")
            books.append((mid, hdr, text))
    return books


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def book_name(mid, hdr):
    a, b = hdr["teams"].split(" v ")
    short = lambda x: slug(x.split()[0])
    return f"{mid}-{short(a)}-v-{short(b)}.book"


# ------------------------------------------------------------------------------------------------ cricsheet
def anonymise_cricsheet(src_dir: Path, files):
    rng = random.Random(2902)
    used = set()
    teams = ["Ravi Raiders", "Shalimar Sultans", "Anarkali Lancers", "Minar Mavericks", "Badshahi Blazers",
             "Lawrence Legends", "Kasur Kings", "Chenab Chargers"]
    tmap, pmap = {}, {}

    def person(n):
        if n not in pmap:
            while True:
                c = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
                if c not in used:
                    break
            used.add(c)
            pmap[n] = c
        return pmap[n]

    def team(n):
        if n not in tmap:
            tmap[n] = teams[len(tmap)]
        return tmap[n]

    for f, out_dir in files:
        d = json.loads((src_dir / f).read_text())
        i = d["info"]
        i.pop("registry", None)
        i.pop("officials", None)
        i["event"] = {"name": "Franchise T20 (Cricsheet sample, names replaced)",
                      **({"match_number": i["event"]["match_number"]} if "match_number" in i.get("event", {}) else {})}
        i["players"] = {team(k): [person(p) for p in v] for k, v in i["players"].items()}
        i["teams"] = [team(t) for t in i["teams"]]
        if "player_of_match" in i:
            i["player_of_match"] = [person(p) for p in i["player_of_match"]]
        if "toss" in i:
            i["toss"]["winner"] = team(i["toss"]["winner"])
        if "winner" in i.get("outcome", {}):
            i["outcome"]["winner"] = team(i["outcome"]["winner"])
        if "eliminator" in i.get("outcome", {}):
            i["outcome"]["eliminator"] = team(i["outcome"]["eliminator"])
        i.pop("supersubs", None)
        for inn in d["innings"]:
            inn["team"] = team(inn["team"])
            for ov in inn["overs"]:
                for b in ov["deliveries"]:
                    for k in ("batter", "bowler", "non_striker"):
                        b[k] = person(b[k])
                    for wk in b.get("wickets", []):
                        wk["player_out"] = person(wk["player_out"])
                        for fl in wk.get("fielders", []):
                            if "name" in fl:
                                fl["name"] = person(fl["name"])
                    if "replacements" in b:
                        for kind, lst in b["replacements"].items():
                            for r in lst:
                                for k in ("in", "out"):
                                    if k in r:
                                        r[k] = person(r[k])
                                if "team" in r:
                                    r["team"] = team(r["team"])
                    b.pop("review", None)
            if "powerplays" in inn:
                pass
            inn.pop("absent_hurt", None)
        d["meta"]["source"] = "Cricsheet (https://cricsheet.org), ODC-BY 1.0; player, team and event names replaced"
        out = out_dir / f"t20-{f}"
        w(out, json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def cricsheet_card(d):
    bat = [["innings", "batter", "how_out", "runs", "balls", "fours", "sixes"]]
    bowl = [["innings", "bowler", "overs", "maidens", "runs", "wickets", "wides", "noballs"]]
    summ = [["innings", "team", "runs", "wickets", "overs", "byes", "legbyes", "wides", "noballs", "penalties"]]
    for n, inn in enumerate(d["innings"], 1):
        order, bs, bo, bw = [], {}, [], {}
        ext = dict(b=0, lb=0, w=0, nb=0, p=0)
        total = wk = legal = 0
        for ov in inn["overs"]:
            over_runs, over_bowlers, over_legal = 0, set(), 0
            for b in ov["deliveries"]:
                for p in (b["batter"], b["non_striker"]):
                    if p not in bs:
                        order.append(p)
                        bs[p] = dict(runs=0, balls=0, fours=0, sixes=0, how="not out")
                bl = b["bowler"]
                if bl not in bw:
                    bo.append(bl)
                    bw[bl] = dict(balls=0, maidens=0, runs=0, wkts=0, wides=0, noballs=0)
                e = b.get("extras", {})
                r = b["runs"]
                s = bs[b["batter"]]
                s["runs"] += r["batter"]
                if "wides" not in e:
                    s["balls"] += 1
                if r["batter"] == 4 and not r.get("non_boundary"):
                    s["fours"] += 1
                if r["batter"] == 6 and not r.get("non_boundary"):
                    s["sixes"] += 1
                conceded = r["batter"] + e.get("wides", 0) + e.get("noballs", 0)
                bw[bl]["runs"] += conceded
                over_runs += conceded
                over_bowlers.add(bl)
                bw[bl]["wides"] += e.get("wides", 0)
                if "noballs" in e:
                    bw[bl]["noballs"] += 1
                for k, kk in (("byes", "b"), ("legbyes", "lb"), ("wides", "w"), ("noballs", "nb"), ("penalty", "p")):
                    ext[kk] += e.get(k, 0)
                total += r["total"]
                if "wides" not in e and "noballs" not in e:
                    bw[bl]["balls"] += 1
                    legal += 1
                    over_legal += 1
                for x in b.get("wickets", []):
                    p = x["player_out"]
                    if p not in bs:
                        order.append(p)
                        bs[p] = dict(runs=0, balls=0, fours=0, sixes=0, how="not out")
                    kind = x["kind"]
                    fl = [f.get("name") for f in x.get("fielders", []) if f.get("name")]
                    if kind == "retired hurt":
                        bs[p]["how"] = "retired hurt"
                        continue
                    wk += 1
                    if kind in ("bowled", "lbw", "caught", "caught and bowled", "stumped", "hit wicket"):
                        bw[bl]["wkts"] += 1
                    bs[p]["how"] = {
                        "bowled": f"b {bl}", "lbw": f"lbw b {bl}", "caught and bowled": f"c & b {bl}",
                        "hit wicket": f"hit wicket b {bl}",
                        "caught": f"c {fl[0] if fl else ''} b {bl}",
                        "stumped": f"st {fl[0] if fl else ''} b {bl}",
                        "run out": f"run out ({fl[0]})" if fl else "run out",
                        "retired out": "retired out",
                        "obstructing the field": "obstructing the field",
                    }.get(kind, kind)
            if over_legal == 6 and over_runs == 0 and len(over_bowlers) == 1:
                bw[next(iter(over_bowlers))]["maidens"] += 1
        for p in order:
            s = bs[p]
            bat.append([n, p, s["how"], s["runs"], s["balls"], s["fours"], s["sixes"]])
        for p in bo:
            r = bw[p]
            bowl.append([n, p, M.overs_str(r["balls"]), r["maidens"], r["runs"], r["wkts"], r["wides"], r["noballs"]])
        summ.append([n, inn["team"], total, wk, M.overs_str(legal), ext["b"], ext["lb"], ext["w"], ext["nb"], ext["p"]])
    return bat, bowl, summ


# ------------------------------------------------------------------------------------------------ helpers
def write_card(prefix: Path, m):
    bat, bowl, summ = M.card_rows(m)
    w(prefix.with_name(prefix.name + "_batting.csv"), M.to_csv(bat))
    w(prefix.with_name(prefix.name + "_bowling.csv"), M.to_csv(bowl))
    w(prefix.with_name(prefix.name + "_summary.csv"), M.to_csv(summ))
    w(prefix.with_name(prefix.name + "_result.txt"), M.result_text(m) + "\n")


def write_rows(prefix: Path, rows3):
    for suffix, rows in zip(("batting", "bowling", "summary"), rows3):
        w(prefix.with_name(prefix.name + f"_{suffix}.csv"), M.to_csv(rows))


def body_of(text):
    return text.split("---\n", 1)[1].splitlines()


def head_of(text):
    return text.split("---\n", 1)[0] + "---\n"


def main(argv):
    facts = {}
    reg = build_register()
    alias = alias_fn(reg)
    rng = random.Random(2903)

    # ---- register (samples/league/register.csv, used from s4)
    lines = ["player_id,name,club,aliases"]
    for p in reg:
        lines.append(f"{p['id']},{p['name']},{p['club']},{'|'.join(aliases_of(p['name']))}")
    w(S / "league/register.csv", "\n".join(lines) + "\n")
    w(S / "league/clubs.csv", "division,club,home_ground\n" + "".join(
        f"{d},{c},{GROUNDS[i % len(GROUNDS)]}\n" for d in "ABC" for i, c in enumerate(CLUBS[d])))

    # ---- the 2025 Division A season (s2) and the archive (s10)
    seasons = {}
    arng = random.Random(2904)
    for season in range(2016, 2026):
        for div in "ABC":
            r = random.Random(f"{season}{div}")
            retire = ("RCCL-2025-A-R06-M3", None, None) if (season, div) == (2025, "A") else None
            books = season_books(reg, season, div, r, zones=(season == 2025 and div == "A"))
            seasons[(season, div)] = books
    # plant one v1 `retired` in a Mozang 2025 book (for the s9 migration report): re-simulate that match
    for idx, (mid, hdr, text) in enumerate(seasons[(2025, "A")]):
        if HOME in hdr["teams"] and "R06" in mid:
            r = random.Random("retire" + mid)
            first, second = hdr["teams"].split(" v ")
            h2 = dict(hdr); h2["toss"] = "x bat"
            t2, _ = simulate(r, h2, xi(r, reg, first), xi(r, reg, second), zones_for=HOME,
                             retire=(HOME, 57))
            t2 = t2.replace("toss x bat", f"toss {hdr['toss']}")
            seasons[(2025, "A")][idx] = (mid, hdr, t2)
            facts["retired_book"] = mid
    for (season, div), books in seasons.items():
        for mid, hdr, text in books:
            w(S / f"archive/{season}/{div}/{book_name(mid, hdr)}", text)
            if (season, div) == (2025, "A"):
                w(S / f"books/2025/{book_name(mid, hdr)}", text)
    all_books = [(hdr, M.replay(text)) for (sd, books) in sorted(seasons.items()) for _, hdr, text in books]
    a25 = [(hdr, M.replay(text)) for _, hdr, text in seasons[(2025, "A")]]
    facts["books_2025"] = len(a25)
    facts["books_archive"] = len(all_books)
    retired_text = next(t for mid, h, t in seasons[(2025, "A")] if mid == facts["retired_book"])
    facts["retired_name"] = re.search(r"^retired (.+)$", retired_text, re.M).group(1)

    # s2 truth: one book's card, season aggregates, zones
    mid0, hdr0, text0 = next(x for x in seasons[(2025, "A")] if HOME in x[1]["teams"])
    facts["s2_book"] = book_name(mid0, hdr0)
    write_card(T / "s2_book", M.replay(text0))
    w(T / "s2_season_batting.csv", M.run_query(
        "batting show player, team, inns, runs, balls, outs, fours, sixes, avg, sr", a25))
    w(T / "s2_season_bowling.csv", M.run_query(
        "bowling show player, team, balls, overs, runs, wkts, wides, noballs, econ, avg", a25))
    # zones for one Mozang batter across the season: runs per zone
    zrun = {}
    for hdr, m in a25:
        for inn in m.inns:
            for x in inn.deliveries:
                if x["d"]["zone"]:
                    zrun.setdefault(x["striker"], {}).setdefault(x["d"]["zone"], 0)
                    zrun[x["striker"]][x["d"]["zone"]] += x["d"]["bat"]
    zp = max(zrun, key=lambda p: sum(zrun[p].values()))
    facts["zones_player"] = zp
    w(T / "s2_zones.csv", "zone,runs\n" + "".join(f"{z},{zrun[zp].get(z, 0)}\n" for z in ZONES))

    # ---- Cricsheet (s2 four Lahore matches; s7 three with odd events)
    cs_dir = S / "cricsheet"
    src = None
    if "--cricsheet" in argv:
        src = Path(argv[argv.index("--cricsheet") + 1])
        anonymise_cricsheet(src, [(f, cs_dir) for f in ("1416472.json", "1475251.json", "1293017.json",
                                                          "1354943.json")] +
                            [(f, S / "cricsheet-2026") for f in ("1527557.json", "1354953.json", "1211658.json")])
    for p in sorted(cs_dir.glob("t20-*.json")):
        write_rows(T / f"s2_{p.stem}", cricsheet_card(json.loads(p.read_text())))
    for p in sorted((S / "cricsheet-2026").glob("t20-*.json")):
        write_rows(T / f"s7_{p.stem}", cricsheet_card(json.loads(p.read_text())))

    # ---- s1: scripts typed at the ground
    r1 = random.Random(2905)
    h1 = header_for("RCCL-2026-A-R01-M3", "2026-01-18", "Shadman Oval", "RCCL Division A", HOME, "Ichhra Sports",
                    "Ichhra Sports field", 30, "Tariq Hameed")
    full, m_full = simulate(r1, h1, xi(r1, reg, HOME), xi(r1, reg, "Ichhra Sports"))
    w(C / "scripts/s1_full_match.txt", full)
    write_card(T / "s1_full", m_full)
    facts["s1_full_result"] = M.result_text(m_full)
    # refusals: insert wrong entries the scorer makes; the product must refuse each and carry on
    body = body_of(full)
    out, inserted = [], {"consecutive": 0, "freehit": 0, "noin": 0, "maxover": 0}
    mm = M.Match(dict(h1), 1)
    for ln in body:
        inn = mm.cur
        if ln.startswith("bowl ") and inn and inn.prev_over_bowler and not inserted["consecutive"] and inn.legal > 30:
            out.append(f"bowl {inn.prev_over_bowler}  # the same bowler again: must be refused")
            inserted["consecutive"] = 1
        if ln.startswith("bowl ") and inn and not inserted["maxover"]:
            done = [b for b, r in inn.bowl.items() if r["overs_done"] >= mm.max_bowler and b != inn.prev_over_bowler]
            if done:
                out.append(f"bowl {done[0]}  # a seventh over: must be refused")
                inserted["maxover"] = 1
        if inn and inn.free_hit and not inserted["freehit"] and M.parse_delivery(ln) and not ln.startswith("W"):
            out.append("W b  # bowled on a free hit: must be refused")
            inserted["freehit"] = 1
        if inn and inn.need_in and not inserted["noin"] and ln.startswith("in "):
            out.append("1  # before the new batter is in: must be refused")
            inserted["noin"] = 1
        out.append(ln)
        mm.feed(ln)
    if not inserted["freehit"]:
        raise SystemExit("no free hit in the s1 match; change the seed")
    facts["s1_refusals"] = inserted
    w(C / "scripts/s1_refusals.txt", head_of(full) + "\n".join(out) + "\n")
    m_ref, msgs, *_ = M.run_script(head_of(full) + "\n".join(out) + "\n")
    assert sum(1 for x in msgs if x.startswith("refused")) == sum(inserted.values()), msgs
    write_card(T / "s1_refusals", m_ref)

    # ---- s3: undo / redo / edit (H1)
    hb = body_of(full)
    hhead = head_of(full)
    dels = [i for i, x in enumerate(hb) if M.is_delivery(x)]

    def script(name, lines):
        text = hhead + "\n".join(lines) + "\n"
        w(C / f"scripts/{name}.txt", text)
        m, msgs, hist, *_ = M.run_script(text)
        write_card(T / name, m)
        return m, msgs

    # undo 3 in the middle of innings 1
    cut = dels[140] + 1
    script("s3_undo3", hb[:cut] + ["undo 3"])
    # undo a caught wicket and the new batter typed after it
    wi = next(i for i in dels[60:] if hb[i].startswith("W c") or " W c " in hb[i])
    after = wi + 1 + (1 if hb[wi + 1].startswith("in ") else 0)
    script("s3_undo_wicket", hb[:after] + ["undo"])
    facts["s3_undo_wicket_line"] = hb[wi]
    # undo across an over boundary (the last ball of an over and the first of the next)
    ob = next(i for i in range(dels[100], len(hb)) if hb[i].startswith("bowl "))
    first_next = next(i for i in range(ob, len(hb)) if M.is_delivery(hb[i]))
    script("s3_undo_overend", hb[:first_next + 1] + ["undo 2"])
    # undo back across the innings break
    ib = next(i for i, x in enumerate(hb) if x.startswith("innings ") and i > 0)
    d2 = [i for i in dels if i > ib][:3]
    script("s3_undo_innings", hb[:d2[-1] + 1] + ["undo 5"])
    # undo 4, redo, redo
    script("s3_redo", hb[:dels[200] + 1] + ["undo 4", "redo", "redo"])
    # undo 2, a new ball, then redo: nothing to redo
    m_rd, msgs_rd = script("s3_redo_dropped", hb[:dels[200] + 1] + ["undo 2", "2", "redo"])
    assert any("nothing to redo" in x for x in msgs_rd)
    # edits: same-parity changes accepted; parity-changing edit refused
    pre = hb[:dels[150] + 1]
    mm = M.Match(dict(h1), 1)
    for ln in pre:
        mm.feed(ln)
    # find, in the current innings, an over with a '1' and an over with a caught
    cur_start = max(i for i, x in enumerate(pre) if x.startswith("innings "))
    legal = 0
    one_at = c_at = two_at = None
    per_over = {}
    for i in range(cur_start, len(pre)):
        d = M.parse_delivery(pre[i])
        if d is None:
            continue
        o = legal // 6 + 1
        per_over.setdefault(o, []).append(i)
        if d["kind"] == "legal":
            legal += 1
    for o, idxs in sorted(per_over.items()):
        for n, i in enumerate(idxs, 1):
            tok = pre[i]
            if tok == "1" and one_at is None and o > 2:
                one_at = (o, n)
            if tok == "2" and two_at is None and o > 4:
                two_at = (o, n)
            if tok.startswith("W c ") and c_at is None:
                c_at = (o, n)
    other_fielder = xi(random.Random(9), reg, "Ichhra Sports")[3]
    edits = [f"edit {one_at[0]}.{one_at[1]} 3", f"edit {two_at[0]}.{two_at[1]} 1"]
    if c_at:
        edits.insert(1, f"edit {c_at[0]}.{c_at[1]} W c {other_fielder}")
    m_ed, msgs_ed = script("s3_edits", pre + edits)
    assert sum(1 for x in msgs_ed if "refused" in x) == 1, msgs_ed
    # the same edits with the parity-changing one accepted (a product before the "undo back instead" rule)
    loose = list(pre)
    for e in edits:
        p_ = e.split(None, 2)
        o_, n_ = (int(v) for v in p_[1].split("."))
        loose[M.locate(loose, o_, n_)] = p_[2]
    mm = M.Match(dict(h1), 1)
    for ln in loose:
        mm.feed(ln)
    write_card(T / "s3_edits_parity_ok", mm)
    facts["s3_edits"] = edits
    # free hit derived from history: undo the no-ball, then a bowled is fine
    nbi = next(i for i in dels if hb[i].startswith("nb") and i > dels[20])
    m_fh, msgs_fh = script("s3_freehit_undo", hb[:nbi + 1] + ["W b", "undo", "W b"] +
                           ([f"in {next(n for n in xi(random.Random(5), reg, HOME))}"] if False else []))
    facts["s3_freehit_refused"] = sum(1 for x in msgs_fh if "refused" in x)
    # a long session: 400 random entries with undo/redo/edit mixed in; final card must equal the replay of what survives
    rr = random.Random(2906)
    lines, i = [], 0
    while i < len(hb):
        lines.append(hb[i])
        i += 1
        x = rr.random()
        if x < 0.05:
            lines.append(f"undo {rr.randint(1, 3)}")
            if rr.random() < 0.6:
                lines.append("redo")
        if len(lines) > 520:
            break
    # re-type undone material so the session keeps going: the reference model decides what survives
    script("s3_long_session", lines)

    # ---- s4: the league office's scoresheet CSV (support)
    office = []
    r4 = random.Random(2907)
    for k, (t1, t2) in enumerate([("Garhi Shahu CC", "Sanda Eagles"), ("Data Nagar CC", "Canal View Club"),
                                  ("Baghbanpura Stars", "Samanabad Greens")], 1):
        h = header_for(f"RCCL-2026-A-R02-M{k + 1}", "2026-01-25", GROUNDS[k], "RCCL Division A", t1, t2,
                       f"{t1} bat", 30, "league office")
        text, m = simulate(r4, h, xi(r4, reg, t1), xi(r4, reg, t2))
        # the office keys every delivery with batter and bowler; spellings vary
        variants = {}
        for p in reg:
            al = aliases_of(p["name"])
            if al:
                variants[p["name"]] = al
        rows = ["inn,over,ball,bowler,batter,non_striker,runs,extra,extra_runs,boundary,wicket,player_out,fielder"]
        for n, inn in enumerate(m.inns, 1):
            per = {}
            for x in inn.deliveries:
                per.setdefault(x["over"], 0)
                per[x["over"]] += 1
                d = x["d"]

                def sp(nm):
                    return r4.choice(variants[nm]) if nm in variants and r4.random() < 0.5 else nm
                extra = {"wide": "wd", "noball": "nb"}.get(d["kind"], "")
                er = d["extra"] if d["kind"] in ("wide", "noball") else 0
                if d["bye"]:
                    extra, er = (extra + "+b" if extra else "b"), er + d["bye"]
                if d["legbye"]:
                    extra, er = (extra + "+lb" if extra else "lb"), er + d["legbye"]
                wk = d["wicket"]
                how = {"b": "bowled", "lbw": "lbw", "c": "caught", "cb": "caught and bowled", "st": "stumped",
                       "hw": "hit wicket", "ro": "run out"}[wk["how"]] if wk else ""
                rows.append(",".join(str(v) for v in [
                    n, x["over"], per[x["over"]], sp(x["bowler"]), sp(x["striker"]), sp(x["ns"]), d["bat"], extra, er,
                    "Y" if d["boundary"] or d["bye"] == 4 and d["ran"] == 0 or d["legbye"] == 4 and d["ran"] == 0
                    or (d["kind"] == "wide" and d["extra"] == 5) else "",
                    how, sp(x["dismissed"]) if x["dismissed"] else "", sp(wk["fielder"]) if wk and wk["fielder"] else ""]))
        fname = f"{h['match']}.csv"
        hdr_lines = f"# {h['match']} {h['date']} {h['ground']} | {t1} v {t2} | {t1} batted first | 30 overs\n"
        w(S / f"league-office/scoresheets/{fname}", hdr_lines + "\n".join(rows) + "\n")
        write_card(T / f"s4_{h['match']}", m)
        office.append(fname)
    facts["s4_office"] = office
    # a guest player not in the register: the import must name him
    guest_src = (S / f"league-office/scoresheets/{office[2]}").read_text().splitlines()
    gl = guest_src[:]
    victim = gl[5].split(",")[4]
    canonical = alias(victim)
    gl = [ln.replace(victim, "Shahzaib Anwar (guest)") if i > 1 else ln for i, ln in enumerate(gl)]
    w(C / "office/RCCL-2026-A-R02-M9-guest.csv", "\n".join(gl) + "\n")
    facts["s4_guest_replaced"] = canonical

    # ---- s5: two scorers' books of the same match (H7)
    r5 = random.Random(2908)
    h5 = header_for("RCCL-2026-A-R03-M1", "2026-02-01", "Canal View Ground", "RCCL Division A", "Garhi Shahu CC",
                    HOME, "Garhi Shahu CC bat", 30, "Tariq Hameed")
    base, m5 = simulate(r5, h5, xi(r5, reg, "Garhi Shahu CC"), xi(r5, reg, HOME))
    bb = body_of(base)
    a_lines, b_lines = bb[:], bb[:]
    # alias spellings in Amjad's book (no dispute once names go through the register)
    amap = {p["name"]: aliases_of(p["name"]) for p in reg if aliases_of(p["name"])}
    for i, ln in enumerate(b_lines):
        for nm, al in amap.items():
            if nm in ln and r5.random() < 0.7:
                b_lines[i] = ln.replace(nm, al[0])
    sl = M.slots(bb)
    # choose disputed slots (indices into the body)
    legal_idx = []  # (innings, over, ball, body index)
    inn_no, legal_in = 0, 0
    over_no = 0
    for i, ln in enumerate(bb):
        if ln.startswith("innings "):
            inn_no += 1; over_no = 0; legal_in = 6
            continue
        if ln.startswith("bowl ") and legal_in == 6:
            over_no += 1; legal_in = 0
            continue
        d = M.parse_delivery(ln)
        if d and d["kind"] == "legal":
            legal_in += 1
            legal_idx.append((inn_no, over_no, legal_in, i, ln))
    def find(pred, start=0):
        return next(x for x in legal_idx[start:] if pred(x))
    disputes = []
    x = find(lambda t: t[4] == "1" and t[0] == 1, 40)              # 1 vs 2 (parity changes)
    b_lines[x[3]] = "2"; disputes.append(x[:3])
    x = find(lambda t: t[4] == "4" and t[0] == 1, 90)              # four vs leg-bye four
    b_lines[x[3]] = "lb4"; disputes.append(x[:3])
    x = find(lambda t: t[4] == "." and t[0] == 1 and t[2] == 3, 120)  # Amjad missed a wide before a dot
    a_lines[x[3]] = "wd\n."; disputes.append(x[:3])
    x = find(lambda t: t[4].startswith("W c ") and t[0] == 2, 0)   # different catcher
    fl = [p for p in xi(random.Random(7), reg, HOME)]
    alt = next(f for f in fl if f not in t_names(x[4]))
    b_lines[x[3]] = f"W c {alt}"; disputes.append(x[:3])
    x = find(lambda t: t[4] == "2" and t[0] == 2, 60)              # 2 vs 3 (parity)
    a_lines[x[3]] = "3"; disputes.append(x[:3])
    # a bowler dispute: over 9 of innings 1
    bi = [i for i, ln in enumerate(bb) if ln.startswith("bowl ")]
    ov9 = bi[8]
    bowl_alt = next(p for p in xi(r5, reg, HOME) if p not in bb[ov9])
    # pick a bowler who did not bowl over 8 or 10 so both books stay legal
    cand = [p for p in set(l[5:] for l in bb[:bi[12]] if l.startswith("bowl ")) if p not in (bb[bi[7]][5:], bb[bi[9]][5:], bb[ov9][5:])]
    b_lines[ov9] = "bowl " + sorted(cand)[0]
    a_text = head_of(base).replace("scorer Tariq Hameed", "scorer Tariq Hameed") + "\n".join(a_lines) + "\n"
    b_text = head_of(base).replace("scorer Tariq Hameed", "scorer Amjad Butt") + "\n".join(b_lines) + "\n"
    a_text = a_text.replace("\nwd\n.\n", "\nwd\n.\n")
    w(S / "merge/RCCL-2026-A-R03-M1-tariq.book", a_text)
    w(S / "merge/RCCL-2026-A-R03-M1-amjad.book", b_text)
    for t in (a_text, b_text):
        M.replay(t, alias)   # both books are valid on their own
    rows = M.merge_disputes(a_text, b_text, alias)
    rows_rev = M.merge_disputes(b_text, a_text, alias)
    assert sorted(rows) == sorted(rows_rev)
    w(T / "s5_disputes.csv", M.to_csv([["innings", "over", "ball", "scorer", "entry"]] + sorted(rows)))
    keys = sorted({r[:3] for r in rows})
    facts["s5_disputes"] = [list(k) for k in keys]
    # resolutions: what the two scorers agreed on Wednesday at the league office
    choice = {}
    rr5 = random.Random(2909)
    res_lines = []
    for k in keys:
        who = rr5.choice(["Tariq Hameed", "Amjad Butt"])
        choice[k] = who
        res_lines.append(f"{k[0]} {k[1]} {k[2]} {who}")
    w(C / "merge/s5_resolutions.txt", "# innings over ball scorer-whose-entry-stands\n" + "\n".join(res_lines) + "\n")
    w(C / "merge/s5_resolutions_reversed.txt",
      "# innings over ball scorer-whose-entry-stands\n" + "\n".join(reversed(res_lines)) + "\n")
    resolved = M.resolve(a_text, b_text, alias, choice)
    m_res = M.Match(dict(h5), 1)
    for ln in resolved:
        m_res.feed(ln)
    write_card(T / "s5_resolved", m_res)
    # a book from another match must be refused
    w(C / "merge/RCCL-2026-A-R03-M2-other.book", head_of(base).replace("R03-M1", "R03-M2").replace(
        "scorer Tariq Hameed", "scorer Amjad Butt") + "\n".join(bb) + "\n")

    # ---- s6: query language (H8) over the 2025 Division A books
    queries = {
        "q1_top_run_scorers": "batting where season = 2025 show player, team, runs, balls, outs, avg, sr sort runs desc top 10",
        "q2_shadman_wickets": "bowling where ground = 'Shadman Oval' show player, balls, runs, wkts, econ sort wkts desc top 5",
        "q3_death_overs": "batting where over between 26 and 30 show player, runs, balls, sr sort runs desc top 8",
        "q4_by_team": "bowling by team show team, balls, runs, wkts, wides, noballs",
        "q5_multiline": "batting\n  where date >= 2025-03-02\n    and opponent != 'Ichhra Sports'\n  by ground\n  show ground, runs, balls, outs, sr",
        "q6_innings2": "bowling where innings = 2 and competition = 'RCCL Division A' show player, balls, runs, wkts sort wkts desc top 6",
    }
    # a matchup query: Mozang batters against two named bowlers
    bw = {}
    for hdr, m in a25:
        for inn in m.inns:
            if inn.team == HOME:
                for x in inn.deliveries:
                    bw[x["bowler"]] = bw.get(x["bowler"], 0) + 1
    two = sorted(bw, key=lambda b: (-bw[b], b))[:2]
    queries["q7_matchup"] = f"batting where team = '{HOME}' and bowler in ('{two[0]}', '{two[1]}') show player, runs, balls, outs"
    for name, q in queries.items():
        w(C / f"queries/{name}.q", q + "\n")
        w(T / f"s6_{name}.csv", M.run_query(q, a25))
    errors = {
        "e1_unknown_field": ("batting where runz > 50 show player", (1, 15)),
        "e2_unterminated": ("bowling\nwhere ground = 'Shadman Oval\nshow player", (2, 16)),
        "e3_unknown_column": ("batting\nwhere season = 2025\nshow player, runz, balls", (3, 14)),
    }
    for name, (q, pos) in errors.items():
        w(C / f"queries/{name}.q", q + "\n")
        try:
            M.run_query(q, a25)
            raise SystemExit(f"{name} parsed")
        except M.QueryError as e:
            assert (e.line, e.col) == pos, (name, e.line, e.col)
    facts["s6_errors"] = {k: v[1] for k, v in errors.items()}
    facts["s6_matchup_bowlers"] = two

    # ---- s7: new data (reliability): an umpires' report with penalty runs and an injured bowler; Cricsheet odd matches
    r7 = random.Random(2910)
    h7 = header_for("RCCL-2026-A-R05-M2", "2026-02-15", "Ravi Bank Ground", "RCCL Division A", HOME, "Sanda Eagles",
                    f"{HOME} bat", 30, "Tariq Hameed")
    t7, m7 = simulate(r7, h7, xi(r7, reg, HOME), xi(r7, reg, "Sanda Eagles"))
    b7 = body_of(t7)
    # 5 penalty runs to the batting side in innings 1 (ball struck a fielder's helmet lying on the ground, Law 28.3)
    d7 = [i for i, x in enumerate(b7) if M.is_delivery(x)]
    b7.insert(d7[70] + 1, "pen 5 batting  # ball hit the helmet behind the keeper, umpire Waseem signalled 5")
    # the bowler of innings 2 over 7 pulls a hamstring after two balls; over finished by another bowler
    b7 = [ln for ln in b7]
    i2 = next(i for i, x in enumerate(b7) if x.startswith("innings ") and i > 0)
    bows = [i for i, x in enumerate(b7) if x.startswith("bowl ") and i > i2]
    o7 = bows[6]
    dl = [i for i in range(o7, bows[7]) if M.is_delivery(b7[i])]
    names_used = set(x[5:] for x in b7[i2:] if x.startswith("bowl "))
    prev_b, next_b = b7[bows[5]][5:], b7[bows[7]][5:]
    sub = sorted(n for n in names_used if n not in (prev_b, next_b, b7[o7][5:]))[0]
    b7.insert(dl[1] + 1, f"bowl {sub}  # {b7[o7][5:]} off injured, over finished by {sub}")
    t7b = head_of(t7) + "\n".join(b7) + "\n"
    try:
        m7b = M.replay(t7b)
    except M.Refused as e:
        raise SystemExit(f"s7 book invalid: {e}")
    w(S / "books/2026/RCCL-2026-A-R05-M2-mozang-v-sanda.book", t7b)
    write_card(T / "s7_club_book", m7b)
    facts["s7_injured"] = [b7[o7][5:], sub]

    # ---- s8: zones go; queries that use zone must say so
    w(C / "queries/s8_zone_query.q", "batting where zone = 'cover' show player, runs\n")

    # ---- s9: book format v2 (H3): interruptions, ARR targets, retired hurt / retired out; v1 still loads
    r9 = random.Random(2911)
    def v2_book(mid, date, ground, t1, t2, inserts, seed, xis=None):
        rr = random.Random(seed)
        h = header_for(mid, date, ground, "RCCL Division A", t1, t2, f"{t1} bat", 30, "Tariq Hameed")
        x1, x2 = xi(rr, reg, t1), xi(rr, reg, t2)
        text, m = simulate(rr, h, x1, x2)
        if xis is not None:
            xis.extend([x1, x2])
        return h, text, m
    # (a) smog stops play in the second innings at 14.2; restart with 24 overs; ARR target
    ha, ta, ma = v2_book("RCCL-2026-A-R02-M1", "2026-01-25", "Shadman Oval", HOME, "Krishan Nagar Gymkhana", [], 2912)
    body = body_of(ta)
    i2 = next(i for i, x in enumerate(body) if x.startswith("innings ") and i > 0)
    dl = [i for i in range(i2, len(body)) if M.is_delivery(body[i])]
    # find the delivery that completes 14.2 (86 legal balls)
    legal = 0
    cut = None
    for i in range(i2, len(body)):
        d = M.parse_delivery(body[i])
        if d and d["kind"] == "legal":
            legal += 1
            if legal == 86:
                cut = i
                break
    tail = body[cut + 1:]
    if tail and tail[0].startswith("in "):
        cut += 1
    first_total = ma.inns[0].total
    v2a = ["overs-book 2"] + head_of(ta).splitlines()[1:-1] + ["---"] + body[:cut + 1] + [
        "stop smog 15:42  # visibility under 100 m, umpires off", "restart 16:31 overs 24"]
    # continue the chase from the model: simulate the rest with the revised target
    mv = M.Match(dict(ha), 2)
    for ln in v2a[v2a.index("---") + 1:]:
        mv.feed(ln)
    cont = continue_innings(random.Random(2913), mv, xi(random.Random(2914), reg, "Krishan Nagar Gymkhana"),
                            [x for x in body[:cut + 1] if x.startswith("in ") or x.startswith("bat ")],
                            ma.inns[0])
    v2a_text = "\n".join(v2a + cont) + "\n"
    mva = M.replay(v2a_text)
    w(S / "books/2026/RCCL-2026-A-R02-M1-mozang-v-krishan-v2.book", v2a_text)
    write_card(T / "s9_smog", mva)
    facts["s9_smog"] = dict(first_total=first_total, target=mva.inns[1].target, overs=24,
                           result=M.result_text(mva))
    # (b) a Ramadan night match: iftar interval in the first innings, no overs lost
    hb_, tb_, mb_ = v2_book("RCCL-2026-A-R07-M4", "2026-03-01", "Old Campus Ground", "Samanabad Greens", HOME, [], 2915)
    body = body_of(tb_)
    dl = [i for i, x in enumerate(body) if M.is_delivery(x)]
    k = dl[80]
    if body[k + 1].startswith("in "):
        k += 1
    v2b = ["overs-book 2"] + head_of(tb_).splitlines()[1:-1] + ["---"] + body[:k + 1] + [
        "stop iftar 17:51", "restart 18:20 overs 30"] + body[k + 1:]
    v2b_text = "\n".join(v2b) + "\n"
    mvb = M.replay(v2b_text)
    w(S / "books/2026/RCCL-2026-A-R07-M4-samanabad-v-mozang-v2.book", v2b_text)
    write_card(T / "s9_iftar", mvb)
    facts["s9_iftar_result"] = M.result_text(mvb)
    # (c) retired out vs retired hurt in a v2 book (check input): a batter retires out in innings 1
    seed = 2916
    while True:
        xis = []
        hc, tc, mc = v2_book("RCCL-2026-A-R08-M2", "2026-03-08", "Model Colony Park", HOME, "Data Nagar CC", [], seed,
                             xis)
        if mc.inns[0].wkts <= 7:
            break
        seed += 100
    body = body_of(tc)
    i2 = next(i for i, x in enumerate(body) if x.startswith("innings ") and i > 0)
    dl = [i for i, x in enumerate(body[:i2]) if M.is_delivery(x)]
    k = dl[40]
    if body[k + 1].startswith("in "):
        k += 1
    mm = M.Match(dict(hc), 2)
    for ln in body[:k + 1]:
        mm.feed(ln)
    out_name = mm.cur.nonstriker
    incoming = [x[3:] for x in body[k + 1:i2] if x.startswith("in ")]
    spare = [p for p in xis[0] if p not in mm.cur.order and p not in incoming]
    new_seq = incoming + spare[:1]
    seq = iter(new_seq[1:])
    rest = [("in " + next(seq)) if x.startswith("in ") else x for x in body[k + 1:i2]]
    v2c_body = body[:k + 1] + [f"retired out {out_name}  # walked off to give the U-19 player a bat (league rule 9.3)",
                               f"in {new_seq[0]}"] + rest + body[i2:]
    v2c_text = "\n".join(["overs-book 2"] + head_of(tc).splitlines()[1:-1] + ["---"] + v2c_body) + "\n"
    mvc = M.replay(v2c_text)
    w(C / "books/RCCL-2026-A-R08-M2-retired-out-v2.book", v2c_text)
    write_card(T / "s9_retired_out", mvc)
    facts["s9_retired_out"] = out_name
    # (d) a version 3 book from a newer copy of the program
    w(C / "books-v3/RCCL-2026-A-R09-M1-v3.book", v2a_text.replace("overs-book 2", "overs-book 3", 1).replace(
        "restart 16:31 overs 24", "restart 16:31 overs 24 dls-par 131"))
    # migration of the v1 retired book
    v1_text = (S / f"books/2025/{book_name(facts['retired_book'], next(h for m_, h, t in seasons[(2025, 'A')] if m_ == facts['retired_book']))}").read_text()
    v2_text, rep = M.migrate(v1_text)
    facts["s9_migration_report"] = rep
    facts["s9_retired_book_file"] = book_name(facts["retired_book"], next(h for m_, h, t in seasons[(2025, 'A')] if m_ == facts["retired_book"]))
    write_card(T / "s9_migrated", M.replay(v2_text))
    # queries after v2: retired out counts as out (avg)
    w(C / "queries/s9_retired_out.q", f"batting where match = 'RCCL-2026-A-R08-M2' show player, runs, outs\n")
    w(T / "s9_retired_out_query.csv", M.run_query("batting where match = 'RCCL-2026-A-R08-M2' show player, runs, outs",
                                                  [(hc, mvc)]))

    # ---- s10: the archive (optimise): counted books read
    arch = [(h, m) for h, m in all_books]
    q10 = {
        "q10_div_b_2019": "batting where season = 2019 and competition = 'RCCL Division B' show player, team, runs, balls, outs sort runs desc top 10",
        "q10_by_season": "batting where team = 'Mozang Gymkhana' by season show season, runs, balls, outs, avg",
        "q10_bowling_c_2023": "bowling where season = 2023 and competition = 'RCCL Division C' and over between 21 and 25 show player, balls, runs, wkts sort wkts desc top 5",
    }
    for name, q in q10.items():
        w(C / f"queries/{name}.q", q + "\n")
        w(T / f"s10_{name}.csv", M.run_query(q, arch))
    facts["s10_matching_books"] = {"q10_div_b_2019": 45, "q10_bowling_c_2023": 45}
    # a corrected 2019 Division B book replaces the archived one: a stale index must not survive it
    top = M.run_query(q10["q10_div_b_2019"], arch).splitlines()[1:]
    top_names = {r.split(",")[0] for r in top}
    found = None
    for mid_b, hdr_b, text_b in seasons[(2019, "B")]:
        mb = M.replay(text_b)
        tb = body_of(text_b)
        k = 0
        for inn in mb.inns:
            for x in inn.deliveries:
                pass
        # walk the body with the model to know the striker of each line
        mm = M.Match(dict(hdr_b), 1)
        for j, ln in enumerate(tb):
            striker = mm.cur.striker if mm.cur else None
            mm.feed(ln)
            if ln == "1" and striker in top_names:
                found = (j, striker)
                break
        if found:
            break
    j = found[0]
    facts["s10_fixed_batter"] = found[1]
    tb[j] = "3  # corrected from the paper book: they ran three"
    corrected = head_of(text_b) + "\n".join(tb) + "\n"
    w(C / f"archive-fix/{book_name(mid_b, hdr_b)}", corrected)
    facts["s10_fixed_file"] = book_name(mid_b, hdr_b)
    facts["s10_fixed_book"] = f"archive/2019/B/{book_name(mid_b, hdr_b)}"
    arch2 = []
    for (sd, books) in sorted(seasons.items()):
        for mid, h, t in books:
            arch2.append((h, M.replay(corrected if mid == mid_b else t)))
    w(T / "s10_after_fix.csv", M.run_query(q10["q10_div_b_2019"], arch2))

    w(T / "facts.json", json.dumps(facts, indent=1, sort_keys=True) + "\n")


def t_names(line):
    return line[4:] if line.startswith("W c ") else ""


def continue_innings(rng, m, xi_bat, typed, first_inn):
    """Simulate the rest of the current (second) innings after a restart; returns the new body lines."""
    inn = m.cur
    out = []
    used = set(inn.order)
    order = [p for p in xi_bat if p not in used]
    bowlers = list(dict.fromkeys(list(inn.bowl_order)))
    while not m.finished(inn):
        if inn.bowler is None:
            cands = [b for b in bowlers if b != inn.prev_over_bowler and inn.bowl[b]["overs_done"] < m.max_bowler]
            ln = "bowl " + rng.choice(cands)
        else:
            r = rng.random()
            if r < 0.05 and not inn.free_hit:
                ln = rng.choice(["W b", "W lbw", "W cb"])
            else:
                ln = rng.choices([".", "1", "2", "4", "6", "wd"], [36, 30, 9, 11, 4, 4])[0]
        m.feed(ln)
        out.append(ln)
        if inn.need_in and not m.finished(inn):
            ln = f"in {order.pop(0)}"
            m.feed(ln)
            out.append(ln)
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
