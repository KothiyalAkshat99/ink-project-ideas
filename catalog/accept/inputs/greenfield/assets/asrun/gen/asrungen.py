"""asrun asset generator: Jules's traffic schedules, master control's as-run logs (two playout systems), avails,
competitor and category lists, rate cards, sales notes and format documents, plus check_inputs/ and truth/.
Deterministic (random.Random seeds, no clock, no network). Run from the assets folder:
    python3 -I gen/asrungen.py
A small playout simulation writes the logs; a reference reconciler applies the rules in docs/ to those logs to write
truth/ (so truth follows the stated rules, not the simulation's intentions)."""
import csv
import io
import json
import os
import random
import shutil
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))
FPS = 25


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def csv_text(header, rows, crlf=True):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\r\n" if crlf else "\n")
    wr.writerow(header)
    wr.writerows(rows)
    return b.getvalue()


def _h(s):
    import zlib
    return zlib.crc32(s.encode())


def tc(frames):
    """frames since broadcast-day midnight -> HH:MM:SS:FF (HH may exceed 23)"""
    s, f = divmod(frames, FPS)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"


def dur_tc(frames):
    return tc(frames)


CHANNELS = {
    "KID": dict(name="Kids", start=6, end=20, fmt="A"),
    "CKG": dict(name="Cooking", start=6, end=27, fmt="A"),
    "MTR": dict(name="Motoring", start=6, end=27, fmt="A"),
    "DOC": dict(name="Documentaries", start=6, end=27, fmt="B"),
    "CLS": dict(name="Classic Films", start=6, end=27, fmt="B"),
}
DAYPARTS = [("BT", 6, 9), ("DT", 9, 17), ("PT", 17, 23), ("LN", 23, 30)]


def daypart(frames):
    h = frames // (FPS * 3600)
    for code, a, b in DAYPARTS:
        if a <= h < b:
            return code
    return "LN"


# advertiser, product, category, durations
ADS = {
    "KID": [("Brightbrick Toys", "Brightbrick Castle Set", "TOYS"), ("Puddleworks", "Puddleworks Wellies", "CLOTHING"),
            ("Sunnyvale Farm Dairy", "Sunnyvale Yoghurt Tubes", "DAIRY"), ("Zoomster Bikes", "Zoomster Balance Bike", "TOYS"),
            ("Paintpot Crafts", "Paintpot Glitter Kit", "CRAFTS"), ("Lanternhouse Cinemas", "Half-term Matinees", "LEISURE"),
            ("Orbit Games", "Orbit Racers", "TOYS"), ("Greenacre Cereals", "Greenacre Oat Hoops", "CEREAL")],
    "CKG": [("Copperpan Cookware", "Copperpan Pro Range", "COOKWARE"), ("Hartley's Kitchens", "Spring Kitchen Sale", "KITCHENS"),
            ("Morrow Supermarkets", "Morrow Weekly Deals", "GROCERY"), ("Valeside Wines", "Valeside Rioja", "WINE"),
            ("Fennick Foods", "Fennick Stock Pots", "FOOD"), ("Brightline Grocers", "Brightline Price Lock", "GROCERY"),
            ("Oakhurst Ovens", "Oakhurst Range Cooker", "APPLIANCES"), ("Saltmarsh Sea Salt", "Saltmarsh Flakes", "FOOD"),
            ("Hearthbox Meal Kits", "Hearthbox Classic", "FOOD"), ("Granite Worktops", "Granite Fit Week", "KITCHENS")],
    "MTR": [("Ironbridge Motors", "Ironbridge EV5", "CARS"), ("Westgate Tyres", "Westgate All-Season", "TYRES"),
            ("Quayside Insurance", "Quayside Car Cover", "INSURANCE"), ("Summit Motors", "Summit Crossover", "CARS"),
            ("Ridgeway Breakdown", "Ridgeway Rescue", "BREAKDOWN"), ("Lantern Oil", "Lantern 5W-30", "OIL"),
            ("Northmoor Insurance", "Northmoor Motor", "INSURANCE"), ("Fenwick Auto Parts", "Fenwick Brakes", "PARTS")],
    "DOC": [("Riverside Streaming", "Riverside Docs+", "STREAMING"), ("Meridian Bank", "Meridian Saver", "BANKING"),
            ("Atlas Travel", "Atlas Iceland Tours", "TRAVEL"), ("Bluebell Broadband", "Bluebell Fibre", "BROADBAND"),
            ("Harbourline Bank", "Harbourline ISA", "BANKING"), ("Copperleaf Books", "Copperleaf Audiobooks", "BOOKS"),
            ("Ironbridge Motors", "Ironbridge EV5", "CARS"), ("Valeside Wines", "Valeside Rioja", "WINE")],
    "CLS": [("Granite Funeral Plans", "Granite Plan", "FUNERAL"), ("Meridian Bank", "Meridian Saver", "BANKING"),
            ("Oakhurst Stairlifts", "Oakhurst Glide", "MOBILITY"), ("Atlas Travel", "Atlas River Cruises", "TRAVEL"),
            ("Lantern Hearing", "Lantern Aid", "HEALTH"), ("Copperpan Cookware", "Copperpan Pro Range", "COOKWARE"),
            ("Harbourline Bank", "Harbourline ISA", "BANKING"), ("Quayside Insurance", "Quayside Home Cover", "INSURANCE")],
}
COMPETITORS = [("Morrow Supermarkets", "Brightline Grocers"), ("Ironbridge Motors", "Summit Motors"),
               ("Quayside Insurance", "Northmoor Insurance"), ("Meridian Bank", "Harbourline Bank"),
               ("Brightbrick Toys", "Orbit Games"), ("Hartley's Kitchens", "Granite Worktops")]
DUR = [10, 20, 30, 30, 30, 40, 60]


class Ev:
    __slots__ = ("chan", "bday", "no", "brk", "pos", "start", "dur", "house", "typ", "adv", "prod", "cat", "camp", "dp",
                 "prog")

    def __init__(self, **k):
        for a in self.__slots__:
            setattr(self, a, k.get(a, ""))


def make_schedule(rng, chan, bday, copies):
    """one broadcast day: programmes every 30 min with one break before each half-hour boundary"""
    ch = CHANNELS[chan]
    evs = []
    no = 1
    t = ch["start"] * 3600 * FPS
    end = ch["end"] * 3600 * FPS
    brk = 0
    progs = PROGS[chan]
    while t < end:
        slot_end = t + 1800 * FPS
        pname = progs[(t // (1800 * FPS)) % len(progs)]
        bb = Ev(chan=chan, bday=bday, no=no, brk="", pos="", start=t, dur=5 * FPS, house=f"{chan}-B-{_h(pname) % 900 + 100:04d}",
                typ="BILLBOARD", adv=SPONSORS.get(chan, ("", ""))[0], prod=SPONSORS.get(chan, ("", ""))[1], cat="", camp="", dp=daypart(t), prog=pname)
        no += 1
        evs.append(bb)
        # break content
        n_spots = rng.randrange(3, 7)
        spots = []
        used_cat = set()
        for _ in range(n_spots):
            for _try in range(10):
                adv, prod, cat = rng.choice(ADS[chan])
                if cat not in used_cat:
                    break
            used_cat.add(cat)
            d = rng.choice(DUR)
            house = copies.setdefault((chan, adv, prod, d), f"{chan}-C-{len(copies) * 37 % 9000 + 1000:05d}")
            spots.append((adv, prod, cat, d, house))
        promo_d = rng.choice((10, 20, 30))
        blen = sum(s[3] for s in spots) * FPS + promo_d * FPS
        prog_len = slot_end - t - 5 * FPS - blen
        evs.append(Ev(chan=chan, bday=bday, no=no, brk="", pos="", start=t + 5 * FPS, dur=prog_len, house=f"{chan}-P-{_h(pname) % 9000 + 1000:05d}",
                      typ="PROG", adv="", prod=pname, cat="", camp="", dp=daypart(t), prog=pname))
        no += 1
        bstart = t + 5 * FPS + prog_len
        brk += 1
        bid = f"{chan}{bday.strftime('%y%m%d')}B{brk:03d}"
        cur = bstart
        for i, (adv, prod, cat, d, house) in enumerate(spots, 1):
            evs.append(Ev(chan=chan, bday=bday, no=no, brk=bid, pos=i, start=cur, dur=d * FPS, house=house, typ="SPOT", adv=adv,
                          prod=prod, cat=cat, camp=f"{adv.split()[0].upper()}-{bday.strftime('%y')}Q{(bday.month - 1) // 3 + 1}",
                          dp=daypart(bstart), prog=pname))
            no += 1
            cur += d * FPS
        evs.append(Ev(chan=chan, bday=bday, no=no, brk=bid, pos=len(spots) + 1, start=cur, dur=promo_d * FPS,
                      house=f"{chan}-R-{rng.randrange(100, 999):04d}", typ="PROMO", adv="", prod="Channel promo", cat="", camp="",
                      dp=daypart(bstart), prog=pname))
        no += 1
        t = slot_end
    return evs


PROGS = {"KID": ["Puffin Island", "Robo Pals", "The Sock Drawer", "Captain Comet", "Mudlarks", "Story Bus"],
         "CKG": ["Kitchen Rescue", "Bake Off Island", "Street Food Nation", "Simply Supper", "The Butcher's Block", "Chef vs Clock"],
         "MTR": ["Garage Heroes", "Classic Car Hunters", "Rally Season", "Long Drive Home", "Wheels of Fortune", "Track Day"],
         "DOC": ["Planet Deep", "Lost Empires", "The Big Build", "Wild Coast", "Inside the Machine", "Cold Case Files"],
         "CLS": ["Sunday Matinee", "Noir Night", "Western Afternoon", "Golden Comedies", "The Big Musical", "War Classics"]}
SPONSORS = {"CKG": ("Copperpan Cookware", "Copperpan sponsors Kitchen Rescue"), "MTR": ("Westgate Tyres", "Westgate sponsors Garage Heroes"),
            "KID": ("Paintpot Crafts", "Paintpot sponsors Story Bus"), "DOC": ("Riverside Streaming", "Riverside presents"),
            "CLS": ("Granite Funeral Plans", "Granite presents Sunday Matinee")}

SCHED_HDR = ["BroadcastDay", "EventNo", "BreakId", "Position", "Start", "Duration", "HouseId", "EventType", "Advertiser",
             "Product", "Category", "Campaign", "Daypart", "Programme"]


def sched_rows(evs):
    return [[e.bday.isoformat(), e.no, e.brk, e.pos, tc(e.start), dur_tc(e.dur), e.house, e.typ, e.adv, e.prod, e.cat, e.camp, e.dp, e.prog]
            for e in evs]


def simulate(rng, evs, knobs):
    """-> list of as-run entries dict(frames (broadcast-day), dur, house, typ, status, title) and the simulation's notes"""
    out = []
    drift = 0
    by_brk = {}
    for e in evs:
        if e.brk:
            by_brk.setdefault(e.brk, []).append(e)
    done_brk = set()
    notes = {"dropped": [], "reordered": [], "truncated": [], "short_copy": [], "unscheduled": []}
    for e in evs:
        if e.start % (3600 * FPS) == 0 and rng.random() < .5:
            drift = 0
        if e.typ in ("BILLBOARD", "PROG"):
            if e.typ == "BILLBOARD":
                drift += int(rng.gauss(0, 18) * FPS)
                drift = max(-150 * FPS, min(240 * FPS, drift))
                if e.no == 1:
                    drift = abs(drift)   # the day never starts before 06:00, so nothing crosses into the previous broadcast day
                if e.no in knobs.get("bb_mis", ()):
                    out.append(dict(frames=e.start + drift - 40 * FPS, dur=e.dur, house=e.house, typ=e.typ, status="PLAYED", title=e.prod))
                    notes.setdefault("bb_mis", []).append(e.no)
                    continue
                if e.no in knobs.get("bb_drop", ()):
                    continue
            out.append(dict(frames=e.start + drift, dur=e.dur, house=e.house, typ=e.typ, status="PLAYED", title=e.prod))
            continue
        if e.brk in done_brk:
            continue
        done_brk.add(e.brk)
        items = list(by_brk[e.brk])
        if e.brk in knobs.get("drop", ()):
            notes["dropped"].append(e.brk)
            if knobs.get("drop_skipped", True):
                for it in items:
                    out.append(dict(frames=it.start + drift, dur=0, house=it.house, typ=it.typ, status="SKIPPED", title=it.prod))
            continue
        extra = knobs.get("late", {}).get(e.brk, 0) * FPS
        if e.brk in knobs.get("reorder", ()):
            sp = [i for i in items if i.typ == "SPOT"]
            if len(sp) >= 3:
                sp[0], sp[-1] = sp[-1], sp[0]
                items = sp + [i for i in items if i.typ != "SPOT"]
                notes["reordered"].append(e.brk)
        cur = items[0].start + drift + extra
        for k, it in enumerate(items):
            d = it.dur
            if it.typ == "SPOT" and (e.brk, k) in knobs.get("short", ()) and it.dur >= 20 * FPS:
                d = it.dur - 10 * FPS
                notes["short_copy"].append(it.no)
            if it.typ == "SPOT" and e.brk in knobs.get("truncate", ()) and k == len([i for i in items if i.typ == "SPOT"]) - 1:
                d = max(FPS * 4, it.dur // 3)
                notes["truncated"].append(it.no)
            out.append(dict(frames=cur, dur=d, house=it.house, typ=it.typ, status="PLAYED", title=it.prod))
            cur += d
        if e.brk in knobs.get("unsched", ()):
            out.append(dict(frames=cur, dur=30 * FPS, house=knobs["unsched"][e.brk], typ="SPOT", status="PLAYED", title="Unscheduled spot"))
            notes["unscheduled"].append(e.brk)
    return out, notes


def to_calendar(bday, frames):
    return datetime.combine(bday, datetime.min.time()) + timedelta(seconds=frames / FPS)


def asrun_xml_by_calendar(chan, entries):
    """playout A: one XML file per calendar date, local time, event class names of that playout system"""
    files = {}
    cls = {"SPOT": "COMM", "PROMO": "PROMO", "BILLBOARD": "BB", "PROG": "PROG"}
    for bday, e in entries:
        dt = to_calendar(bday, e["frames"])
        fr = int(round((dt - datetime.combine(dt.date(), datetime.min.time())).total_seconds() * FPS))
        files.setdefault(dt.date(), []).append((fr, e))
    out = {}
    for d, lst in sorted(files.items()):
        lst.sort(key=lambda x: x[0])
        L = ['<?xml version="1.0" encoding="UTF-8"?>', f'<AsRunLog channel="{chan}" date="{d.isoformat()}" system="MCR-A" fps="25">']
        for fr, e in lst:
            title = e["title"].replace("&", "&amp;")
            L.append(f'  <Event><HouseId>{e["house"]}</HouseId><Class>{cls[e["typ"]]}</Class><Title>{title}</Title>'
                     f'<ActualStart>{d.isoformat()} {tc(fr)}</ActualStart><ActualDuration>{dur_tc(e["dur"])}</ActualDuration>'
                     f'<Status>{e["status"]}</Status></Event>')
        L.append("</AsRunLog>")
        out[d] = "\n".join(L) + "\n"
    return out


def asrun_b_by_utc_day(chan, entries, utc_offset_h):
    """playout B: pipe-delimited text, one file per UTC date, times in UTC with centiseconds, duration in frames"""
    files = {}
    cls = {"SPOT": "AD", "PROMO": "PRM", "BILLBOARD": "SPN", "PROG": "PGM"}
    for bday, e in entries:
        dt = to_calendar(bday, e["frames"]) - timedelta(hours=utc_offset_h)
        files.setdefault(dt.date(), []).append((dt, e))
    out = {}
    for d, lst in sorted(files.items()):
        lst.sort(key=lambda x: x[0])
        L = [f"# playout B as-run | channel {chan} | {d.isoformat()} | times UTC | duration in frames @25"]
        for dt, e in lst:
            L.append(f"{dt.strftime('%Y-%m-%d %H:%M:%S')}.{dt.microsecond // 10000:02d}|{e['house']}|{cls[e['typ']]}|{e['dur']}|"
                     f"{'OK' if e['status'] == 'PLAYED' else 'NOT PLAYED'}|{e['title']}")
        out[d] = "\n".join(L) + "\n"
    return out


# ---------------------------------------------------------------------------------------------- reference reconciler
def reconcile(sched, asrun_bd, types=("SPOT",), window_s=1800, ontime_s=60):
    """sched: list of Ev of one broadcast day; asrun_bd: list of (frames, dur, house, typ, status) already in broadcast-day
    frames. Greedy one-to-one by smallest |offset|. Returns rows and the unscheduled list."""
    S = [e for e in sched if e.typ in types]
    A = [a for a in asrun_bd if a["typ"] in types and a["status"] == "PLAYED"]
    pairs = []
    for i, e in enumerate(S):
        for j, a in enumerate(A):
            if a["house"] == e.house:
                off = a["frames"] - e.start
                if abs(off) <= window_s * FPS:
                    pairs.append((abs(off), e.no, j, i, off))
    pairs.sort()
    ms, ma, res = set(), set(), {}
    for _, _, j, i, off in pairs:
        if i in ms or j in ma:
            continue
        ms.add(i)
        ma.add(j)
        res[i] = (j, off)
    rows = []
    for i, e in enumerate(S):
        if i in res:
            j, off = res[i]
            a = A[j]
            st = "aired" if abs(off) <= ontime_s * FPS else ("early" if off < 0 else "late")
            rows.append([e.no, e.house, tc(e.start), tc(a["frames"]), f"{off / FPS:.2f}", st])
        else:
            rows.append([e.no, e.house, tc(e.start), "", "", "missed"])
    uns = [A[j] for j in range(len(A)) if j not in ma]
    return rows, uns, res, S, A


RECON_HDR = ["event_no", "house_id", "scheduled", "actual", "offset_s", "status"]


def to_bd(bday_of, entries):
    return entries


def main():
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(4141)
    copies = {}
    facts = {}
    world = {}   # (chan, bday) -> (evs, asrun entries in bday frames, notes)

    def run_week(chan, days, knobs_fn):
        for bday in days:
            evs = make_schedule(rng, chan, bday, copies)
            kn = knobs_fn(chan, bday, evs)
            ar, notes = simulate(rng, evs, kn)
            world[(chan, bday)] = (evs, ar, notes)

    def spot_breaks(evs):
        return sorted({e.brk for e in evs if e.brk})

    def kn_default(chan, bday, evs):
        brks = spot_breaks(evs)
        r = random.Random(f"{chan}{bday}")
        kn = {"drop": set(), "reorder": set(r.sample(brks, 2)), "late": {b: r.choice((95, 140, -80)) for b in r.sample(brks, 2)},
              "truncate": set(r.sample(brks, 1)), "short": set(), "unsched": {}}
        if r.random() < .5:
            kn["drop"].add(r.choice(brks))
        b = r.choice(brks)
        kn["short"].add((b, 0))
        kn["unsched"][r.choice(brks)] = f"{chan}-X-{r.randrange(100, 999):04d}"
        bbs = [e.no for e in evs if e.typ == "BILLBOARD"][1:]
        kn["bb_mis"] = set(r.sample(bbs, 1)) if r.random() < .6 else set()
        kn["bb_drop"] = set(r.sample(bbs, 1)) if r.random() < .3 else set()
        return kn

    wk1 = [date(2026, 3, 2) + timedelta(days=i) for i in range(7)]
    wk2 = [date(2026, 3, 9) + timedelta(days=i) for i in range(14)]   # CKG/MTR: 2 weeks (avails for make-goods)
    wk16 = [date(2026, 4, 13) + timedelta(days=i) for i in range(7)]
    run_week("KID", wk1, kn_default)
    run_week("CKG", wk2, kn_default)
    run_week("MTR", wk2[:7], kn_default)
    for ch in ("KID", "CKG", "MTR", "DOC", "CLS"):
        run_week(ch, wk16, kn_default)

    # ---- write schedules and as-runs
    def write_chan(chan, days, offset_h=0, base=SAM):
        ents = []
        for bday in days:
            evs, ar, _ = world[(chan, bday)]
            w(f"{base}/traffic/{chan}/{chan}_{bday.strftime('%Y%m%d')}.csv", csv_text(SCHED_HDR, sched_rows(evs)))
            ents += [(bday, e) for e in ar]
        if CHANNELS[chan]["fmt"] == "A":
            for d, txt in asrun_xml_by_calendar(chan, ents).items():
                w(f"{base}/asrun/{chan}/{chan}_asrun_{d.isoformat()}.xml", txt)
        else:
            for d, txt in asrun_b_by_utc_day(chan, ents, offset_h).items():
                w(f"{base}/asrun/{chan}/{chan}_{d.strftime('%Y%m%d')}_utc.log", txt)

    write_chan("KID", wk1)
    write_chan("CKG", wk2[:7])
    write_chan("MTR", wk2[:7])
    for ch in ("KID", "CKG", "MTR"):
        write_chan(ch, wk16)
    for ch in ("DOC", "CLS"):
        write_chan(ch, wk16, offset_h=1)   # BST: UTC+1

    # ---- truth: spot reconciliation per channel/day
    recon = {}
    for (chan, bday), (evs, ar, notes) in sorted(world.items()):
        if chan == "CKG" and bday > date(2026, 3, 15) and bday < date(2026, 4, 1):
            continue   # week 2 of CKG exists only as avails
        rows, uns, res, S, A = reconcile(evs, ar)
        recon[(chan, bday)] = (rows, uns, res, S, A)
        w(f"{TRU}/recon/{chan}_{bday.strftime('%Y%m%d')}_spots.csv", csv_text(RECON_HDR, rows, crlf=False))
    # unscheduled lists
    for (chan, bday), (rows, uns, *_r) in recon.items():
        if uns:
            w(f"{TRU}/recon/{chan}_{bday.strftime('%Y%m%d')}_unscheduled.txt", "\n".join(f"{u['house']} {tc(u['frames'])}" for u in uns) + "\n")

    def stats(chan, days):
        c = {}
        for bday in days:
            for r in recon[(chan, bday)][0]:
                c[r[5]] = c.get(r[5], 0) + 1
        return c
    facts["s1"] = {"KID_week": stats("KID", wk1)}
    facts["s2"] = {"CKG_week": stats("CKG", wk2[:7]), "MTR_week": stats("MTR", wk2[:7])}
    # post-midnight spots of CKG on 2026-03-09 (broadcast day) for the s2 spec
    pm = [r for r in recon[("CKG", date(2026, 3, 9))][0] if r[2] >= "24"]
    facts["s2"]["ckg_0309_after_midnight"] = len(pm)
    facts["s2"]["ckg_0309_after_midnight_aired"] = sum(1 for r in pm if r[5] in ("aired", "early", "late"))

    # ---- s3 break-level: per break: aired?, start offset, spots aired/scheduled, reordered, truncated, duration mismatch
    BRK_HDR = ["break_id", "scheduled", "actual", "offset_s", "spots_scheduled", "spots_aired", "issues"]
    for chan, days in (("CKG", wk2[:7]), ("MTR", wk2[:7])):
        for bday in days:
            rows, uns, res, S, A = recon[(chan, bday)]
            evs = world[(chan, bday)][0]
            out = []
            issues_spot = []
            for b in sorted({e.brk for e in evs if e.brk}):
                sp = [(i, e) for i, e in enumerate(S) if e.brk == b]
                aired = [(i, e) for i, e in sp if i in res]
                iss = []
                first_actual = ""
                off = ""
                if aired:
                    order_actual = sorted(aired, key=lambda x: A[res[x[0]][0]]["frames"])
                    if [e.pos for _, e in order_actual] != sorted(e.pos for _, e in order_actual):
                        iss.append("reordered")
                    for i, e in aired:
                        a = A[res[i][0]]
                        if a["dur"] < e.dur - FPS:
                            # truncated: shorter than booked and the next event started early (cut) vs copy short: copy short = exactly booked-10s
                            kind = "short-copy" if a["dur"] == e.dur - 10 * FPS else "truncated"
                            iss.append(f"{kind}:{e.no}")
                            issues_spot.append([e.no, e.house, kind, f"{e.dur / FPS:.2f}", f"{a['dur'] / FPS:.2f}"])
                    fa = min(A[res[i][0]]["frames"] for i, _ in aired)
                    first_actual = tc(fa)
                    off = f"{(fa - sp[0][1].start) / FPS:.2f}"
                else:
                    iss.append("not aired")
                out.append([b, tc(sp[0][1].start), first_actual, off, len(sp), len(aired), ";".join(iss)])
            w(f"{TRU}/breaks/{chan}_{bday.strftime('%Y%m%d')}_breaks.csv", csv_text(BRK_HDR, out, crlf=False))
            w(f"{TRU}/breaks/{chan}_{bday.strftime('%Y%m%d')}_spot_issues.csv",
              csv_text(["event_no", "house_id", "issue", "booked_s", "aired_s"], issues_spot, crlf=False))

    # ---- s4 make-good proposals for CKG week 2026-03-09..15: avails for 03-09..03-22, competitor/category rules
    avails = {}
    AV_HDR = ["BreakId", "BroadcastDay", "Start", "Daypart", "Programme", "Capacity_s", "Booked_s"]
    av_rows = []
    for bday in wk2:
        evs = world[("CKG", bday)][0]
        for b in sorted({e.brk for e in evs if e.brk}):
            items = [e for e in evs if e.brk == b]
            booked = sum(e.dur for e in items) // FPS
            cap = booked + random.Random(b).choice((0, 0, 20, 30, 40, 60, 90))
            avails[b] = dict(bday=bday, start=items[0].start, dp=items[0].dp, prog=items[0].prog, cap=cap, booked=booked,
                             cats={e.cat for e in items if e.typ == "SPOT"}, advs={e.adv for e in items if e.typ == "SPOT"})
            av_rows.append([b, bday.isoformat(), tc(items[0].start), items[0].dp, items[0].prog, cap, booked])
    w(f"{SAM}/traffic/CKG/avails_2026-03-09_to_2026-03-22.csv", csv_text(AV_HDR, av_rows))
    comp = {}
    for a, b in COMPETITORS:
        comp.setdefault(a, set()).add(b)
        comp.setdefault(b, set()).add(a)
    w(f"{SAM}/sales/competitors.csv", csv_text(["advertiser", "competitor"], sorted(COMPETITORS)))
    owed = []
    for bday in wk2[:7]:
        rows, uns, res, S, A = recon[("CKG", bday)]
        for i, e in enumerate(S):
            if i not in res:
                owed.append(e)
    owed.sort(key=lambda e: (e.bday, e.start, e.no))
    props = []
    for n, e in enumerate(owed, 1):
        pick = None
        for b in sorted(avails, key=lambda b: (avails[b]["bday"], avails[b]["start"])):
            v = avails[b]
            if not (v["bday"] > e.bday or (v["bday"] == e.bday and v["start"] > e.start)):
                continue
            if (v["bday"] - e.bday).days > 7 or v["dp"] != e.dp:
                continue
            if v["cap"] - v["booked"] < e.dur // FPS:
                continue
            if e.cat in v["cats"] or (comp.get(e.adv, set()) & v["advs"]) or e.adv in v["advs"]:
                continue
            pick = b
            break
        if pick:
            v = avails[pick]
            v["booked"] += e.dur // FPS
            v["cats"].add(e.cat)
            v["advs"].add(e.adv)
            props.append([f"MG{e.bday.strftime('%m%d')}-{n:03d}", e.bday.isoformat(), e.no, e.house, e.adv, e.prod, e.dur // FPS,
                          e.dp, v["bday"].isoformat(), pick, tc(v["start"]), v["prog"]])
        else:
            props.append([f"MG{e.bday.strftime('%m%d')}-{n:03d}", e.bday.isoformat(), e.no, e.house, e.adv, e.prod, e.dur // FPS,
                          e.dp, "", "", "", "no slot"])
    PROP_HDR = ["proposal_id", "missed_day", "event_no", "house_id", "advertiser", "product", "duration_s", "daypart",
                "proposed_day", "proposed_break", "proposed_start", "programme"]
    w(f"{TRU}/s4_makegoods_CKG_2026-03-09.csv", csv_text(PROP_HDR, props, crlf=False))
    facts["s4"] = {"owed": len(owed), "placed": sum(1 for p in props if p[9]), "first": props[0][:4] if props else None}

    # ---- s7 rate card and value
    rates = []
    base = {"KID": 140, "CKG": 220, "MTR": 260, "DOC": 300, "CLS": 180}
    mult = {"BT": .7, "DT": .5, "PT": 1.6, "LN": .4}
    for ch in CHANNELS:
        for dp, _, _ in DAYPARTS:
            rates.append([ch, dp, f"{base[ch] * mult[dp]:.2f}"])
    w(f"{SAM}/sales/ratecard-2026.csv", csv_text(["channel", "daypart", "rate_per_30s"], rates))
    rate = {(r[0], r[1]): float(r[2]) for r in rates}
    disc = {}
    for ch in CHANNELS:
        for adv, _, _ in ADS[ch]:
            disc[adv] = disc.get(adv, [0, 5, 10, 12.5, 15, 20][len(disc) % 6])
    w(f"{SAM}/sales/contract-discounts.csv", csv_text(["advertiser", "discount_pct"], sorted([a, f"{d:g}"] for a, d in disc.items())))

    def spot_value(chan, dp, dur_s, adv):
        return round(rate[(chan, dp)] * dur_s / 30 * (1 - disc[adv] / 100), 2)

    risk = {}
    VAL_HDR = ["channel", "broadcast_day", "event_no", "advertiser", "reason", "value"]
    vrows = []
    for chan in CHANNELS:
        for bday in wk16:
            rows, uns, res, S, A = recon[(chan, bday)]
            for i, e in enumerate(S):
                st = rows[i][5]
                full = spot_value(chan, e.dp, e.dur // FPS, e.adv)
                v, why = 0.0, None
                if st == "missed":
                    v, why = full, "missed"
                else:
                    a = A[res[i][0]]
                    if a["dur"] < e.dur - FPS:
                        lost = (e.dur - a["dur"]) / e.dur
                        v, why = round(full * lost, 2), "short"
                    adp = daypart(a["frames"])
                    if adp != e.dp:
                        diff = round(full - spot_value(chan, adp, e.dur // FPS, e.adv), 2)
                        if diff > 0:
                            v, why = round(v + diff, 2), (why + "+daypart" if why else "daypart")
                if why:
                    vrows.append([chan, bday.isoformat(), e.no, e.adv, why, f"{v:.2f}"])
                    risk[e.adv] = round(risk.get(e.adv, 0) + v, 2)
    w(f"{TRU}/s7_discrepancy_values.csv", csv_text(VAL_HDR, vrows, crlf=False))
    w(f"{TRU}/s7_money_at_risk.csv", csv_text(["advertiser", "value_at_risk"], sorted([a, f"{v:.2f}"] for a, v in risk.items()), crlf=False))
    facts["s7"] = {"total": f"{sum(risk.values()):.2f}", "rows": len(vrows)}

    # ---- s8 billboards and promos (CKG/MTR wk2): per-type policies
    BB_HDR = ["event_no", "house_id", "scheduled", "actual", "offset_s", "status"]
    for chan in ("CKG", "MTR"):
        for bday in wk2[:7]:
            evs, ar, _ = world[(chan, bday)]
            rb, *_ = reconcile(evs, ar, types=("BILLBOARD",), window_s=1800, ontime_s=0)
            # billboard policy: must air within 2 s of its programme's actual start -> derived: within the drift of the prog
            out = []
            progs = [a for a in ar if a["typ"] == "PROG"]
            for r in rb:
                if r[5] == "missed":
                    out.append(r)
                    continue
                fr = int(round(float(r[4]) * FPS)) + next(e.start for e in evs if e.no == r[0])
                nxt = min((p["frames"] for p in progs if p["frames"] >= fr), default=None)
                gap = (nxt - fr) / FPS if nxt is not None else 999
                out.append(r[:5] + ["aired" if abs(gap - 5) <= 2 else "misplaced"])
            w(f"{TRU}/recon/{chan}_{bday.strftime('%Y%m%d')}_billboards.csv", csv_text(BB_HDR, out, crlf=False))
            rp, *_ = reconcile(evs, ar, types=("PROMO",), window_s=1800, ontime_s=300)
            rp = [r if r[5] != "early" and r[5] != "late" else r[:5] + ["moved"] for r in rp]
            w(f"{TRU}/recon/{chan}_{bday.strftime('%Y%m%d')}_promos.csv", csv_text(BB_HDR, rp, crlf=False))

    # ---- s9 group report week 16 per advertiser + affidavit v1; s10 v2
    grp = {}
    aff = {}
    owed16 = {}
    for chan in CHANNELS:
        for bday in wk16:
            rows, uns, res, S, A = recon[(chan, bday)]
            for i, e in enumerate(S):
                g = grp.setdefault(e.adv, dict(booked=0, delivered=0, missed=0, booked_value=0.0, delivered_value=0.0))
                v = spot_value(chan, e.dp, e.dur // FPS, e.adv)
                g["booked"] += 1
                g["booked_value"] += v
                if rows[i][5] == "missed":
                    g["missed"] += 1
                    owed16.setdefault(e.adv, []).append((chan, bday, e))
                else:
                    g["delivered"] += 1
                    g["delivered_value"] += v
                    a = A[res[i][0]]
                    aff.setdefault(e.adv, []).append((chan, bday, e, a))
    # sales confirmed make-goods: first missed spot of each of three advertisers
    conf = []
    for adv in sorted(owed16)[:3]:
        chan, bday, e = owed16[adv][0]
        conf.append([adv, chan, bday.isoformat(), e.no, e.house, f"MG-SALES-{len(conf) + 1:03d}"])
    w(f"{SAM}/sales/makegoods-confirmed-2026-w16.csv", csv_text(["advertiser", "channel", "missed_day", "event_no", "house_id", "traffic_ref"], conf))
    confirmed = {(c[1], c[2], int(c[3])) for c in conf}
    G_HDR = ["advertiser", "booked_spots", "delivered_spots", "missed_spots", "booked_value", "delivered_value", "outstanding_makegoods"]
    grows = []
    for adv, g in sorted(grp.items()):
        outst = sum(1 for chan, bday, e in owed16.get(adv, []) if (chan, bday.isoformat(), e.no) not in confirmed)
        grows.append([adv, g["booked"], g["delivered"], g["missed"], f"{g['booked_value']:.2f}", f"{g['delivered_value']:.2f}", outst])
    w(f"{TRU}/s9_group_2026-w16.csv", csv_text(G_HDR, grows, crlf=False))
    pick_adv = "Meridian Bank"   # on DOC and CLS
    pick2 = "Ironbridge Motors"  # on MTR and DOC
    for adv in (pick_adv, pick2):
        L = [f"AFFIDAVIT OF BROADCAST v1", f"Advertiser: {adv}", "Week: 2026-04-13 to 2026-04-19", ""]
        L.append("channel,broadcast_day,scheduled,aired,house_id,product,duration_s")
        for chan, bday, e, a in sorted(aff[adv], key=lambda x: (x[0], x[1], x[2].start)):
            L.append(f"{chan},{bday.isoformat()},{tc(e.start)},{tc(a['frames'])},{e.house},{e.prod},{e.dur // FPS}")
        L.append("")
        L.append(f"Total spots aired: {len(aff[adv])}")
        w(f"{TRU}/affidavits/{adv.replace(' ', '_')}_2026-w16_v1.txt", "\n".join(L) + "\n")
        L2 = ["AFFIDAVIT OF BROADCAST", "format: 2", f"advertiser: {adv}", "week: 2026-W16", ""]
        L2.append("channel,broadcast_day,break_id,position,scheduled,aired_utc,house_id,product,booked_s,aired_s")
        for chan, bday, e, a in sorted(aff[adv], key=lambda x: (x[0], x[1], x[2].start)):
            utc = to_calendar(bday, a["frames"]) - timedelta(hours=1)
            L2.append(f"{chan},{bday.isoformat()},{e.brk},{e.pos},{tc(e.start)},{utc.strftime('%Y-%m-%dT%H:%M:%S')}.{utc.microsecond // 10000:02d}Z,"
                      f"{e.house},{e.prod},{e.dur // FPS},{a['dur'] / FPS:.2f}")
        L2.append("")
        L2.append(f"spots: {len(aff[adv])}")
        w(f"{TRU}/affidavits/{adv.replace(' ', '_')}_2026-w16_v2.txt", "\n".join(L2) + "\n")
    facts["s9"] = {"advertisers": len(grows), "affidavit_counts": {a: len(aff[a]) for a in (pick_adv, pick2)}, "confirmed": conf}

    # ---- held-out days (check time only): a Kids day, a Cooking day with post-midnight spots, a Documentaries UTC day
    rng2 = random.Random(7741)
    hold = {}
    for name, chan, bday, off in (("kid", "KID", date(2026, 3, 23), 0), ("ckg", "CKG", date(2026, 3, 24), 0),
                                  ("doc", "DOC", date(2026, 4, 21), 1)):
        evs = make_schedule(rng2, chan, bday, copies)
        ar, _ = simulate(rng2, evs, kn_default(chan, bday, evs))
        world[(chan, bday)] = (evs, ar, {})
        write_chan(chan, [bday], offset_h=off, base=f"{CHK}/holdout-{name}")
        rows, uns, res, S, A = reconcile(evs, ar)
        w(f"{TRU}/holdout/{chan}_{bday.strftime('%Y%m%d')}_spots.csv", csv_text(RECON_HDR, rows, crlf=False))
        hold[name] = {r[5]: sum(1 for x in rows if x[5] == r[5]) for r in rows}
        hold[name]["after_midnight"] = sum(1 for r in rows if r[2] >= "24")
    facts["holdout"] = hold
    # TUI snapshot day: the Cooking day of week 2 with the most advertisers that had a missed spot
    best = None
    for bday in wk2[:7]:
        rows, uns, res, S, A = recon[("CKG", bday)]
        ms = sorted({e.adv for i, e in enumerate(S) if rows[i][5] == "missed"})
        lt = sorted({e.adv for i, e in enumerate(S) if rows[i][5] == "late"})
        if best is None or len(ms) > len(best[1]):
            best = (bday.isoformat(), ms, lt)
    facts["s4"]["tui_day"] = {"day": best[0], "missed_advertisers": best[1]}
    # ---- documents
    docs(facts)
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: v for k, v in facts.items() if k != "s4"}, default=str)[:1500])
    print("s4", facts["s4"])


def docs(facts):
    w(f"{SAM}/docs/traffic-export.md", """# Traffic system: daily playlist export (what the traffic team sends master control)

One CSV per channel per day in traffic/<CHANNEL>/<CHANNEL>_<YYYYMMDD>.csv, UTF-8, comma-separated, header row.

| Column | Content |
|---|---|
| BroadcastDay | the day the playlist belongs to (YYYY-MM-DD) |
| EventNo | running number within the playlist |
| BreakId | the commercial break the event sits in (blank for programmes and billboards) |
| Position | position in the break, 1 = first |
| Start | scheduled start, HH:MM:SS:FF at 25 frames per second |
| Duration | HH:MM:SS:FF |
| HouseId | the house number of the material (copy) to play; the same copy can play several times a day |
| EventType | PROG, SPOT, PROMO, BILLBOARD |
| Advertiser, Product, Category, Campaign | for spots; Category is the product category used for separation |
| Daypart | BT 06-09, DT 09-17, PT 17-23, LN 23 onwards |
| Programme | the programme the event belongs to or follows |
""")
    w(f"{SAM}/docs/asrun-playout-a.md", """# As-run log, playout system A (master control: Kids, Cooking, Motoring)

One XML file per channel per calendar date: asrun/<CHANNEL>/<CHANNEL>_asrun_<YYYY-MM-DD>.xml. Root <AsRunLog
channel date system fps>, one <Event> per event played or skipped, in time order:
HouseId, Class (COMM commercial, PROMO, BB billboard, PROG programme), Title, ActualStart (date and HH:MM:SS:FF,
local time), ActualDuration (HH:MM:SS:FF), Status (PLAYED or SKIPPED). A break dropped by the operator may appear as
SKIPPED events or not at all.
""")
    w(f"{SAM}/docs/reconciliation-rules.md", """# Reconciling spots (Jules, ops procedure draft)

- A scheduled SPOT matches a PLAYED commercial in the as-run with the same house ID whose actual start is within 30
  minutes of the scheduled start. Matches are one-to-one; when a copy plays several times, the pairs closest in time
  win (smallest absolute difference first).
- Status: `aired` if the actual start is within 60 seconds of the scheduled start, `early` / `late` beyond that,
  `missed` if nothing matches. A PLAYED commercial that matches nothing is `unscheduled`.
- Output per channel per day: recon/<CHANNEL>_<YYYYMMDD>_spots.csv with columns
  event_no,house_id,scheduled,actual,offset_s,status. Times as HH:MM:SS:FF on the schedule's clock; offset_s is
  actual minus scheduled in seconds, two decimals; actual and offset_s empty for missed spots. Unscheduled
  commercials are listed separately with their house ID and time.
""")
    w(f"{SAM}/notes/mcr-first-week.txt", """From: master control (night shift supervisor)
To: Jules
Date: 16 March 2026
Subject: why Cooking and Motoring show dozens of "missed" spots every night

Your tool says every spot after midnight on Cooking and Motoring was missed. They weren't: our playout logs are per
calendar date, so a spot at 00:40 on Tuesday morning is in Tuesday's file, dated Tuesday. Traffic works in broadcast
days, 06:00 to 05:59, and writes the small hours as 24:00 to 29:59 on Monday's playlist (00:40 is 24:40:00:00).
Both are right; they just count days differently. Kids closes at 20:00, which is why you never saw it there.
""")
    w(f"{SAM}/docs/break-rules.md", """# Break-level checks (sales and traffic, agreed March 2026)

Per break: the actual start of its first spot, the offset from the scheduled break start, spots scheduled and aired.
Per spot that aired: `truncated` if it ran more than one second shorter than booked and the break was cut (the next
event started before the spot's full length); `short-copy` if the copy itself was 10 seconds shorter than booked
(wrong copy version); `reordered` on the break if its spots aired in a different order from their positions.
Output: breaks/<CHANNEL>_<YYYYMMDD>_breaks.csv (break_id,scheduled,actual,offset_s,spots_scheduled,spots_aired,issues)
and breaks/<CHANNEL>_<YYYYMMDD>_spot_issues.csv (event_no,house_id,issue,booked_s,aired_s).
""")
    w(f"{SAM}/docs/makegood-rules.md", """# Make-good rules (sales, March 2026)

For each missed spot, in order of its scheduled time: the first break after it, on the same channel within 7 days,
in the same daypart, with enough unsold seconds (Capacity_s - Booked_s in the avails export, counting make-goods
already proposed), with no spot of the same product category, no spot of the same advertiser and no spot of a
competitor (sales/competitors.csv) in it. If none, the proposal says "no slot".
Proposals CSV: proposal_id,missed_day,event_no,house_id,advertiser,product,duration_s,daypart,proposed_day,
proposed_break,proposed_start,programme. proposal_id is MG<MMDD of the missed day>-<running number over the whole run, 3 digits>.
""")
    w(f"{SAM}/docs/traffic-import-format.md", """# Traffic system: make-good import file

Plain text, one line per booking, fields separated by "|":
MG|<proposal_id>|<BreakId>|<HouseId>|<Advertiser>|<duration in seconds>|<booked by>
File name traffic-import/makegoods_<YYYYMMDD-HHMM>.txt. The traffic system books every line it reads.
""")
    w(f"{SAM}/docs/asrun-playout-b.md", """# As-run log, playout system B (Documentaries, Classic Films; moved to the new playout centre in April)

Text, one file per channel per UTC date: asrun/<CHANNEL>/<CHANNEL>_<YYYYMMDD>_utc.log. A first comment line, then one
line per event: time|house_id|class|duration|result|title. time is UTC (YYYY-MM-DD HH:MM:SS.cc, centiseconds),
class AD (commercial), PRM (promo), SPN (sponsor billboard), PGM (programme); duration in frames at 25 fps; result
OK or NOT PLAYED. The UK is on BST (UTC+1) from 29 March to 25 October 2026.
""")
    w(f"{SAM}/notes/sponsorship-clash.txt", """From: Head of Sales
To: Jules
Date: 20 April 2026
Subject: Auto-booked make-goods

Two make-goods that asrun booked straight into traffic last week landed inside Kitchen Rescue, which Copperpan
Cookware sponsors with exclusivity over kitchen categories: an Oakhurst Ovens spot and a Hartley's Kitchens spot. Copperpan's agency has invoked the
exclusivity clause. Traffic checks sponsorship deals when sales book; asrun cannot see them.

From now on asrun proposes, sales confirms in traffic. Please take the booking out of asrun; we want the proposals as
a file (with the programme each proposed break sits in) that sales can work through.
""")
    w(f"{SAM}/notes/promos-and-billboards.txt", """From: Head of Presentation
To: Jules
Date: 4 May 2026

Sponsors are asking for proof that their billboards ran where they bought them, and the promotions team wants to know
which promos moved. Can asrun reconcile those too?
- Billboards: a sponsor billboard must air immediately before its programme: it ran right if the programme started
  between 3 and 7 seconds after the billboard started (the billboard is 5 seconds); otherwise `misplaced`; `missed`
  if it did not play. Output recon/<CHANNEL>_<YYYYMMDD>_billboards.csv.
- Promos: matched like spots, but anything within 5 minutes is `aired`, beyond that `moved`, else `missed`; promos
  never get make-goods or a value. Output recon/<CHANNEL>_<YYYYMMDD>_promos.csv.
Both with the spot file's columns. The spot files must not change.
""")
    w(f"{SAM}/notes/rate-card-request.txt", """From: Head of Sales
Date: 27 April 2026

Sales needs money, not counts. Value every discrepancy at rate card (sales/ratecard-2026.csv, per 30 seconds by
channel and daypart, pro rata for other lengths) less the advertiser's contract discount (sales/contract-discounts.csv):
missed = the spot's full value; short (truncated or short copy) = the full value times the share of seconds lost;
aired in a cheaper daypart than booked = the difference between the two values (added to any short value).
Round each value to pence. Weekly "money at risk" report per advertiser for Monday's sales meeting.
""")
    w(f"{SAM}/docs/affidavit-v1.md", """# Affidavit of broadcast, format v1 (what agencies receive)

Plain text per advertiser per week:
line 1 `AFFIDAVIT OF BROADCAST v1`, line 2 `Advertiser: <name>`, line 3 `Week: <first day> to <last day>`, a blank line,
then a CSV block with header channel,broadcast_day,scheduled,aired,house_id,product,duration_s and one line per spot
that aired (sorted by channel, broadcast day, scheduled time), a blank line and `Total spots aired: <n>`.
Times HH:MM:SS:FF on the broadcast-day clock; duration_s is the booked length.
""")
    w(f"{SAM}/docs/affidavit-v2.md", """# Affidavit of broadcast, format 2 (requested by Harbour Media Agency from May 2026)

Plain text per advertiser per week:
`AFFIDAVIT OF BROADCAST`, `format: 2`, `advertiser: <name>`, `week: <ISO week, e.g. 2026-W16>`, a blank line, a CSV
block with header channel,broadcast_day,break_id,position,scheduled,aired_utc,house_id,product,booked_s,aired_s, one
line per spot that aired (sorted by channel, broadcast day, scheduled time), a blank line and `spots: <n>`.
aired_utc is ISO 8601 UTC with centiseconds and a Z (YYYY-MM-DDTHH:MM:SS.ccZ); aired_s two decimals.
Agencies not on format 2 keep receiving v1, byte for byte as before.
""")


if __name__ == "__main__":
    main()
