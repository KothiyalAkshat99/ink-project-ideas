"""Generate tslog's samples/, check_inputs/ and truth/ (seeded, standard library only, deterministic).

    python3 -I gen/tsgen.py                      # everything committed (run from the assets folder)
    python3 -I gen/tsgen.py --big check_inputs/big   # the two large card images (not committed): 2 GiB + 4 GiB sparse

Everything is synthetic: the stations are real Apuseni place names, the association, its people and its data are
invented. The model of the formats and outputs is gen/tsmodel.py."""
import argparse
import hashlib
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tsmodel as M  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = M.parse_iso
DAY = 86400


def put(rel, data):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    with open(p, "wb") as f:
        f.write(data)


STD = [M.chan(1, "level", "m", 3), M.chan(2, "temp_w", "degC", 2), M.chan(3, "temp_air", "degC", 1),
       M.chan(4, "rain", "mm", 1, "counter"), M.chan(5, "batt", "V", 2)]
CHAN_FILE = ("# Apuseni standard logger channels (firmware 3.x)\n# id name unit decimals [counter]\n"
             "1 level m 3\n2 temp_w degC 2\n3 temp_air degC 1\n4 rain mm 1 counter\n5 batt V 2\n")


def wave(t, period, amp):
    """integer parabola wave, deterministic everywhere: +amp at period/4, -amp at 3*period/4."""
    p = t % period
    half = period // 2
    if p < half:
        return amp * 4 * p * (half - p) // (half * half)
    q = p - half
    return -amp * 4 * q * (half - q) // (half * half)


YEAR = 365 * DAY
SEASON0 = T("2025-04-20T00:00:00Z")      # the seasonal wave crosses zero here, peaks in late July


def stream(seed, t0, t1, ids=(1, 2, 3, 4, 5), level_step=60, level_ten=False):
    """Weather-like records (t, ch, raw) in time order then channel order; t0 on a 10-minute boundary."""
    rng = random.Random(seed)
    base = 300 + rng.randrange(250)
    lvl = base
    wet = 0
    rain_left, inten = 0, 0
    rain = 0
    tw_off = rng.randrange(-80, 80)
    ta_off = rng.randrange(-40, 20)
    step = 600 if level_ten else level_step
    for t in range(t0, t1, step):
        season = wave(t - SEASON0, YEAR, 1000)            # -1000..1000
        diur = wave(t - 6 * 3600, DAY, 1000)
        if t % 600 == 0:
            if rain_left == 0 and rng.random() < 0.006:
                rain_left, inten = rng.randrange(4, 50), rng.randrange(1, 30)
            rain = 0
            if rain_left:
                rain = max(0, inten + rng.randrange(-4, 5))
                rain_left -= 1
            wet = wet * 97 // 100 + rain * 6
        target = base + season * 60 // 1000 + wet
        lvl += (target - lvl) // 15 + rng.choice((-1, 0, 0, 0, 1))
        out = []
        if 1 in ids:
            out.append((t, 1, lvl))
        if t % 600 == 0:
            if 2 in ids:
                out.append((t, 2, max(2, 450 + tw_off + season * 380 // 1000 + diur * 90 // 1000 + rng.randrange(-6, 7))))
            if 3 in ids:
                out.append((t, 3, 60 + ta_off + season * 140 // 1000 + diur * 55 // 1000 + rng.randrange(-4, 5)))
            if 4 in ids:
                out.append((t, 4, rain))
            if 5 in ids and t % 3600 == 0:
                out.append((t, 5, 1262 + diur * 25 // 1000 + season * 18 // 1000 + rng.randrange(-2, 3)))
        for r in out:
            yield r


def card(total, sid, name, t0, t1, seed, chans=STD, bs=512, gen=1, ckpt=0, ids=None, created=None):
    c = M.Card(total, sid, name, chans, created or t0 - 3600, bs=bs, gen=gen, ckpt=ckpt)
    c.append(list(stream(seed, t0, t1, ids=ids or tuple(ch["id"] for ch in chans))))
    return c


def csv_records(recs, chans):
    byid = {c["id"]: c for c in chans}
    lines = ["utc,channel,value"]
    for t, cid, raw in recs:
        ch = byid[cid]
        lines.append(f"{M.iso(t)},{ch['name']},{M.fmt(raw, ch['dec'])}")
    return "\n".join(lines) + "\n"


def truth_card(prefix, img, chans_to_extract=(), ranges=()):
    c = M.open_card(img)
    put(f"truth/{prefix}_info.txt", M.card_info(c))
    recs = list(M.card_records(c))
    for name in chans_to_extract:
        put(f"truth/{prefix}_{name}.csv", M.extract_csv(recs, M.chan_by_name(c["chans"], name)))
    for tag, name, a, b in ranges:
        put(f"truth/{prefix}_{name}_{tag}.csv", M.extract_csv(recs, M.chan_by_name(c["chans"], name), a, b))
    return c, recs


# ------------------------------------------------------------------------------------------------ legacy folders
def legacy_folder(recs, chans, sid, name_cedilla, late_spring=None, torn_tail=False, extra=None, fw="2.4"):
    """{path: bytes}: records written in local time (EET/EEST) into per-local-day files, as the v2 loggers did.
    late_spring: seconds the logger was late switching to summer time (writes nonexistent local times)."""
    idx = {c["id"]: k for k, c in enumerate(chans, 1)}
    dec = {c["id"]: c["dec"] for c in chans}
    files = {"STATION.TXT": M.legacy_station_txt(sid, name_cedilla, fw, chans)}
    days = {}
    for t, cid, raw in recs:
        off = M.ro_offset(t)
        if late_spring:
            a, _ = M.dst_bounds(int(M.iso(t)[:4]))
            if a <= t < a + late_spring:
                off = 7200
        g = M.time.gmtime(t + off)
        key = f"DATA/{g.tm_year:04d}{g.tm_mon:02d}{g.tm_mday:02d}.TXT"
        days.setdefault(key, []).append(f"{g.tm_hour:02d}:{g.tm_min:02d}:{g.tm_sec:02d};{idx[cid]};"
                                        f"{M.legacy_value(raw, dec[cid])}")
    for k, lines in days.items():
        files[k] = ("\r\n".join(lines) + "\r\n").encode("ascii")
    if torn_tail:
        last = sorted(k for k in files if k.startswith("DATA/"))[-1]
        files[last] += b"14:5"
    for k, v in (extra or {}).items():
        files[k] = v
    return files


def put_folder(rel, files):
    for k, v in files.items():
        put(f"{rel}/{k}", v)


def legacy_truth(prefix, files, extract=(), daily=()):
    L = M.read_legacy(files)
    put(f"truth/{prefix}_info.txt", M.legacy_info(L))
    recs = [(t, c, v) for t, c, v, _ in L["records"]]
    for name in extract:
        put(f"truth/{prefix}_{name}.csv", M.extract_csv(recs, M.chan_by_name(L["chans"], name)))
    for name in daily:
        put(f"truth/{prefix}_daily_{name}.csv", M.daily_csv(recs, M.chan_by_name(L["chans"], name)))
    return L


# ------------------------------------------------------------------------------------------------ main sets
def make_all():
    # ---------------- s1: three cards from the field, the channel file, an import CSV
    ari = card(2048, "RO-AP-01", "Arieșeni", T("2026-02-01T00:00:00Z"), T("2026-03-01T13:20:00Z"), 101)
    put("samples/cards/arieseni-2026-02.img", ari.bytes())
    alb = card(1024, "RO-AP-07", "Albac", T("2025-11-01T00:00:00Z"), T("2026-01-10T06:00:00Z"), 107)
    assert alb.seq > alb.R
    put("samples/cards/albac-2026-01.img", alb.bytes())
    mar = card(1024, "RO-AP-06", "Mărişel", T("2026-03-10T00:00:00Z"), T("2026-04-02T09:30:00Z"), 106)
    put("samples/cards/marisel-2026-04.img", mar.bytes())
    put("samples/channels/apuseni.chan", CHAN_FILE)
    rac_recs = list(stream(108, T("2026-04-01T00:00:00Z"), T("2026-04-03T00:00:00Z")))
    put("samples/import/rachitele-2026-04-01.csv", csv_records(rac_recs, STD))

    truth_card("s1_arieseni", ari.bytes(), ("level", "temp_air", "rain", "batt"),
               [("mar1", "level", T("2026-02-14T06:00:00Z"), T("2026-02-14T07:00:00Z"))])
    truth_card("s1_albac", alb.bytes(), ("temp_w", "rain"))
    truth_card("s1_marisel", mar.bytes(), ("temp_air",))

    # check_inputs s1: a fresh card from mkfs + appends; refusals; retention on a tiny ring
    put("check_inputs/s1/apuseni.chan", CHAN_FILE)
    gil = list(stream(110, T("2026-05-01T00:00:00Z"), T("2026-05-02T12:00:00Z")))
    half = len(gil) // 2
    while gil[half][0] == gil[half - 1][0]:
        half += 1
    put("check_inputs/s1/append_1.csv", csv_records(gil[:half], STD))
    put("check_inputs/s1/append_2.csv", csv_records(gil[half:], STD))
    c = M.Card(512, "RO-AP-11", "Gilău", STD, T("2026-04-30T00:00:00Z"))
    c.append(gil)
    put("truth/s1_append_level.csv", M.extract_csv(gil, STD[0]))
    put("truth/s1_append_rain.csv", M.extract_csv(gil, STD[3]))
    put("truth/s1_append_info_sel.txt", sel_info(M.card_info(M.open_card(c.bytes()))))
    back = gil[:300] + [(gil[299][0] - 600, 2, 512)] + gil[300:400]
    put("check_inputs/s1/append_back.csv", csv_records(back, STD))
    lines = csv_records(gil[:200], STD).splitlines()
    lines.insert(150, f"{M.iso(gil[149][0])},humidity,81.5")
    put("check_inputs/s1/append_badch.csv", "\n".join(lines) + "\n")
    # retention: 68 blocks (ring 64), 9,000 records -> the ring wraps; only the newest blocks remain
    ret = list(stream(111, T("2026-05-10T00:00:00Z"), T("2026-05-15T00:00:00Z")))[:9000]
    put("check_inputs/s1/retention.csv", csv_records(ret, STD))
    rc = M.Card(68, "RO-AP-11", "Gilău", STD, T("2026-05-09T00:00:00Z"))
    rc.append(ret)
    rcard = M.open_card(rc.bytes())
    put("truth/s1_retention_level.csv", M.extract_csv(list(M.card_records(rcard)), STD[0]))
    put("truth/s1_retention_blocks.txt", f"blocks: oldest_seq={rcard['oldest']} head_seq={rcard['head']}\n")

    # ---------------- s2: legacy v2 folders, seek by time, --stats
    sca_recs = list(stream(203, T("2025-10-19T21:00:00Z"), T("2025-11-02T22:00:00Z"), ids=(1, 2, 4, 5),
                           level_ten=True))
    LCH = [STD[0], STD[1], STD[3], STD[4]]
    sca = legacy_folder(sca_recs, LCH, "RO-AP-03", "Scărişoara")
    put_folder("samples/legacy/scarisoara-2025-11", sca)
    legacy_truth("s2_scarisoara", sca, ("level", "rain"))
    Ls = M.read_legacy(sca)
    put("truth/s2_scarisoara_level_oct26.csv", M.extract_csv([(t, c_, v) for t, c_, v, _ in Ls["records"]], STD[0],
                                                             T("2025-10-25T22:00:00Z"), T("2025-10-26T03:00:00Z")))
    rch_recs = list(stream(208, T("2026-03-23T22:00:00Z"), T("2026-04-03T21:00:00Z"), ids=(1, 2, 4, 5),
                           level_ten=True))
    rch = legacy_folder(rch_recs, LCH, "RO-AP-08", "Răchiţele", late_spring=40 * 60, torn_tail=True)
    put_folder("samples/legacy/rachitele-2026-04", rch)
    legacy_truth("s2_rachitele", rch, ("level", "temp_w"))
    # check-only legacy folder: decimal commas, a channel the station file does not know, a bad line, odd files
    bai_recs = list(stream(205, T("2025-07-01T21:00:00Z"), T("2025-07-12T21:00:00Z"), ids=(1, 2, 4, 5),
                           level_ten=True))
    bai = legacy_folder(bai_recs, LCH, "RO-AP-05", "Băişoara",
                        extra={"DATA/README.TXT": b"Logger v2.3, card swapped by Ioana\r\n"})
    k = "DATA/20250705.TXT"
    ls = bai[k].split(b"\r\n")
    ls.insert(40, b"10:15:00;7;3,5")
    ls.insert(80, b"10:2x:00;1;0,412")
    bai[k] = b"\r\n".join(ls)
    put_folder("check_inputs/s2/legacy-baisoara-2025-07", bai)
    legacy_truth("s2_baisoara", bai, ("level", "temp_w"))
    # seek: a 2 MiB card, about 130 days, never wrapped
    bel = card(4096, "RO-AP-04", "Beliș", T("2025-03-01T00:00:00Z"), T("2025-07-08T00:00:00Z"), 204)
    put("check_inputs/s2/belis-2025-07.img", bel.bytes())
    truth_card("s2_belis", bel.bytes(), (),
               [("h1", "level", T("2025-05-17T10:00:00Z"), T("2025-05-17T11:00:00Z")),
                ("d1", "temp_w", T("2025-06-01T00:00:00Z"), T("2025-06-02T00:00:00Z")),
                ("from", "batt", T("2025-07-06T00:00:00Z"), None),
                ("to", "rain", None, T("2025-03-03T00:00:00Z"))])
    truth_card("s2_albac", alb.bytes(), (),
               [("wrapjan", "level", T("2026-01-02T00:00:00Z"), T("2026-01-02T03:00:00Z")),
                ("early", "temp_w", T("2025-10-01T00:00:00Z"), T("2025-12-01T00:00:00Z"))])

    # ---------------- s3: torn writes; field cards torn by brown-outs; sweep set-ups
    PROBE = STD + [M.chan(9, "probe", "n", 0)]
    sw1 = M.Card(1024, "RO-AP-12", "Test bench", PROBE, T("2026-01-09T00:00:00Z"))
    a1 = list(stream(301, T("2026-01-10T00:00:00Z"), T("2026-01-12T00:00:00Z")))
    sw1.append(a1)
    put("check_inputs/s3/sweep-plain.img", sw1.bytes())
    put("truth/s3_plain_level_sha.txt", hashlib.sha256(M.extract_csv(a1, STD[0]).encode()).hexdigest() + "\n")
    tb = a1[-1][0] + 60
    probe = [(tb + 60 * i, 9, i + 1) for i in range(200)]
    put("check_inputs/s3/probe-200.csv", csv_records(probe, PROBE))
    sw2 = M.Card(100, "RO-AP-12", "Test bench", PROBE, T("2026-01-09T00:00:00Z"))
    a2 = list(stream(302, T("2026-01-10T00:00:00Z"), T("2026-01-21T00:00:00Z")))[:96 * 62 * 3 + 40]
    sw2.append(a2)
    assert sw2.seq > 2 * sw2.R
    put("check_inputs/s3/sweep-wrap.img", sw2.bytes())
    c2 = M.open_card(sw2.bytes())
    keep_from = c2["valid"][c2["oldest"] + 40][1]
    put("truth/s3_wrap_keep_from.txt", M.iso(keep_from) + "\n")
    put("truth/s3_wrap_level_sha.txt",
        hashlib.sha256(M.extract_csv(list(M.card_records(c2)), STD[0], keep_from).encode()).hexdigest() + "\n")
    tb2 = a2[-1][0] + 60
    put("check_inputs/s3/probe-200-wrap.csv", csv_records([(tb2 + 60 * i, 9, i + 1) for i in range(200)], PROBE))

    def torn(c, seq, nbytes, base, recs):
        o = c.pos_of(seq) * c.bs
        new = M.data_block(c.bs, seq, base, recs)
        c.img[o:o + nbytes] = new[:nbytes]

    # field card 1: the head block torn over an empty sector (Arieșeni, January)
    f1r = list(stream(311, T("2026-01-05T00:00:00Z"), T("2026-01-17T04:10:00Z")))
    f1 = M.Card(1024, "RO-AP-01", "Arieșeni", STD, T("2026-01-04T00:00:00Z"), gen=3, ckpt=1)
    f1.append(f1r)
    nxt = list(stream(312, T("2026-01-17T04:10:00Z"), T("2026-01-17T05:10:00Z")))[:62]
    torn(f1, f1.seq + 1, 200, nxt[0][0], nxt)
    put("samples/torn/arieseni-2026-01-17.img", f1.bytes())
    truth_card("s3_arieseni_torn", f1.bytes(), ("temp_w",))
    put("truth/s3_arieseni_torn_fsck.txt", M.fsck_text(M.open_card(f1.bytes())))
    # check card A: wrapped ring, torn over the oldest block
    f2r = list(stream(313, T("2025-12-01T00:00:00Z"), T("2026-01-02T00:00:00Z")))
    f2 = M.Card(512, "RO-AP-07", "Albac", STD, T("2025-11-30T00:00:00Z"), gen=9, ckpt=400)
    f2.append(f2r)
    assert f2.seq > f2.R
    nxt = list(stream(314, T("2026-01-02T00:00:00Z"), T("2026-01-02T01:00:00Z")))[:62]
    torn(f2, f2.seq + 1, 300, nxt[0][0], nxt)
    put("check_inputs/s3/albac-torn-wrap.img", f2.bytes())
    truth_card("s3_albac_torn", f2.bytes(), ("batt", "temp_w"))
    put("truth/s3_albac_torn_fsck.txt", M.fsck_text(M.open_card(f2.bytes())))
    # check card B: the newer superblock copy torn (written at power-up when the battery sagged)
    f3r = list(stream(315, T("2026-02-02T00:00:00Z"), T("2026-02-11T00:00:00Z")))
    f3 = M.Card(1024, "RO-AP-06", "Mărișel", STD, T("2026-02-01T00:00:00Z"), gen=4, ckpt=60)
    f3.append(f3r)
    sbB = M.superblock(512, 1024, 5, f3.created, "RO-AP-06", "Mărișel", 250, len(STD))
    f3.img[512:512 + 100] = sbB[:100]
    f3.img[512 + 100:1024] = b"\0" * 412
    put("check_inputs/s3/marisel-torn-super.img", f3.bytes())
    truth_card("s3_marisel_torn", f3.bytes(), ("temp_air",))
    put("truth/s3_marisel_torn_fsck.txt", M.fsck_text(M.open_card(f3.bytes())))
    # check card C: torn head over an empty sector, then the logger restarted and kept logging after it
    # (a torn block in the middle: fsck drops it and keeps what follows)
    f4r = list(stream(316, T("2026-01-20T00:00:00Z"), T("2026-01-24T00:00:00Z")))
    f4 = M.Card(1024, "RO-AP-02", "Gârda de Sus", STD, T("2026-01-19T00:00:00Z"), gen=2)
    f4.append(f4r)
    torn(f4, f4.seq + 1, 140, f4r[-1][0] + 60, [(f4r[-1][0] + 60 + 60 * i, 1, 400 + i) for i in range(62)])
    f4.seq += 1
    more = list(stream(317, T("2026-01-24T02:00:00Z"), T("2026-01-25T00:00:00Z")))
    f4.last_t = None
    f4.append(more)
    put("check_inputs/s3/garda-torn-mid.img", f4.bytes())
    truth_card("s3_garda_torn", f4.bytes(), ("level",))
    put("truth/s3_garda_torn_fsck.txt", M.fsck_text(M.open_card(f4.bytes())))
    put("truth/s3_garda_torn_gap.txt", "\n".join(M.gap_lines(M.open_card(f4.bytes()))) + "\n")

    # ---------------- s4: daily summaries (07:00 to 07:00 local)
    for pre, img, names in (("arieseni", ari.bytes(), ("rain", "level", "temp_air")),
                            ("marisel", mar.bytes(), ("rain", "temp_air")),
                            ("albac", alb.bytes(), ("batt",))):
        c = M.open_card(img)
        recs = list(M.card_records(c))
        for n in names:
            put(f"truth/s4_{pre}_daily_{n}.csv", M.daily_csv(recs, M.chan_by_name(c["chans"], n)))
    c = M.open_card(bel.bytes())
    put("truth/s4_belis_daily_level_jun.csv",
        M.daily_csv(list(M.card_records(c)), STD[0], "2025-06-01", "2025-06-30"))
    for pre, fol, names in (("scarisoara", sca, ("rain", "level")), ("rachitele", rch, ("temp_w",))):
        L = M.read_legacy(fol)
        recs = [(t, c_, v) for t, c_, v, _ in L["records"]]
        for n in names:
            put(f"truth/s4_{pre}_daily_{n}.csv", M.daily_csv(recs, M.chan_by_name(L["chans"], n)))

    # ---------------- s6: a failing card (stale sectors from the card's FTL, a misdirected one, garbage)
    def field_card(seed, total, sid, name, t0, t1):
        c = card(total, sid, name, t0, t1, seed)
        assert c.seq > c.R + 200
        rng = random.Random(seed)
        old = {}
        # rebuild the previous lap's blocks so stale copies can be planted
        prev = M.Card(c.seq + 8, sid, name, STD, c.created)
        prev.append(list(stream(seed, t0, t1)))
        assert prev.seq == c.seq
        for s in range(1, c.seq - c.R + 1):
            o = prev.pos_of(s) * c.bs
            old[s] = bytes(prev.img[o:o + c.bs])   # what the block of seq s held before it was overwritten
        return c, old, rng

    vt, old, rng = field_card(611, 1024, "RO-AP-04", "Vârtop", T("2025-10-20T00:00:00Z"), T("2026-01-05T00:00:00Z"))
    # (in this card every overwritten block's earlier content is known from the same stream)
    stale_targets = [vt.seq - vt.R - 1 - 300, vt.seq - vt.R - 1 - 299, vt.seq - vt.R - 1 - 120]
    for s in stale_targets:                         # the FTL handed back the previous lap's sector
        newer = s + vt.R
        o = vt.pos_of(newer) * vt.bs
        vt.img[o:o + vt.bs] = old[s]
    mis = vt.seq - 500                              # a block written to the wrong sector
    o_src = vt.pos_of(mis) * vt.bs
    o_dst = vt.pos_of(mis + 7) * vt.bs
    vt.img[o_dst:o_dst + vt.bs] = vt.img[o_src:o_src + vt.bs]
    gb = vt.seq - 50                                # a sector that reads back as all 0xFF
    o = vt.pos_of(gb) * vt.bs
    vt.img[o:o + vt.bs] = b"\xff" * vt.bs
    put("samples/field/vartop-2026-01.img", vt.bytes())
    cv = M.open_card(vt.bytes())
    put("truth/s6_vartop_info.txt", M.card_info(cv))
    put("truth/s6_vartop_fsck.txt", M.fsck_text(cv))

    bi, old, rng = field_card(612, 1024, "RO-AP-09", "Bistra", T("2025-09-01T00:00:00Z"), T("2025-11-18T00:00:00Z"))
    for s in (bi.seq - bi.R - 1 - 700, bi.seq - bi.R - 1 - 40, bi.seq - bi.R - 1 - 39, bi.seq - bi.R - 1 - 38):
        o = bi.pos_of(s + bi.R) * bi.bs
        bi.img[o:o + bi.bs] = old[s]
    z = bi.seq - 333                                 # a lost write: the sector is still erased
    o = bi.pos_of(z) * bi.bs
    bi.img[o:o + bi.bs] = b"\0" * bi.bs
    gb = bi.seq - 90
    o = bi.pos_of(gb) * bi.bs
    bi.img[o:o + 37] = b"\xff" * 37
    put("check_inputs/s6/bistra-2025-11.img", bi.bytes())
    cb = M.open_card(bi.bytes())
    recs = list(M.card_records(cb))
    put("truth/s6_bistra_info.txt", M.card_info(cb))
    put("truth/s6_bistra_fsck.txt", M.fsck_text(cb))
    put("truth/s6_bistra_temp_w.csv", M.extract_csv(recs, STD[1]))
    put("truth/s6_bistra_gaps.txt", "\n".join(M.gap_lines(cb)) + "\n")
    first = cb["valid"][cb["oldest"]][1]
    put("truth/s6_bistra_level_first_day.csv", M.extract_csv(recs, STD[0], first, first + DAY))
    put("truth/s6_bistra_first.txt", M.iso(first) + "\n")
    put("truth/s6_bistra_daily_rain.csv", M.daily_csv(recs, STD[3]))

    # ---------------- s7: quick fsck on the torn s3 cards
    for pre, img in (("arieseni", f1.bytes()),):
        put(f"truth/s7_{pre}_quick.txt", quick_text(M.open_card(img), img))
    for pre, rel in (("albac", "check_inputs/s3/albac-torn-wrap.img"), ("marisel", "check_inputs/s3/marisel-torn-super.img")):
        img = open(os.path.join(ROOT, rel), "rb").read()
        put(f"truth/s7_{pre}_quick.txt", quick_text(M.open_card(img), img))

    # ---------------- s8: 4096-byte blocks (format v3.1 loggers)
    CH4K = STD
    lu = card(256, "RO-AP-10", "Lunca Arieșului", T("2026-06-01T00:00:00Z"), T("2026-10-25T00:00:00Z"), 801, bs=4096)
    assert lu.seq > lu.R
    put("samples/cards-4k/lunca-2026-10.img", lu.bytes())
    truth_card("s8_lunca", lu.bytes(), ("temp_air", "batt"))
    sc = card(200, "RO-AP-03", "Scărișoara", T("2026-07-01T00:00:00Z"), T("2026-09-30T00:00:00Z"), 802, bs=4096)
    put("check_inputs/s8/scarisoara-4k.img", sc.bytes())
    csc, _ = truth_card("s8_scarisoara", sc.bytes(), ("temp_air", "rain"),
                        [("aug", "level", T("2026-08-15T00:00:00Z"), T("2026-08-16T00:00:00Z"))])
    put("truth/s8_scarisoara_fsck.txt", M.fsck_text(csc))
    put("truth/s8_scarisoara_daily_rain.csv", M.daily_csv(list(M.card_records(csc)), STD[3]))
    sw4 = M.Card(64, "RO-AP-12", "Test bench", PROBE, T("2026-01-09T00:00:00Z"), bs=4096)
    a4 = list(stream(803, T("2026-01-10T00:00:00Z"), T("2026-01-20T00:00:00Z")))[:15 * 510 + 77]
    sw4.append(a4)
    assert sw4.seq < sw4.R
    put("check_inputs/s8/sweep-4k.img", sw4.bytes())
    put("truth/s8_sweep_level_sha.txt", hashlib.sha256(M.extract_csv(a4, STD[0]).encode()).hexdigest() + "\n")
    tb4 = a4[-1][0] + 60
    put("check_inputs/s8/probe-600.csv", csv_records([(tb4 + 60 * i, 9, i + 1) for i in range(600)], PROBE))
    g = list(stream(804, T("2026-08-01T00:00:00Z"), T("2026-08-03T00:00:00Z")))
    put("check_inputs/s8/append_4k.csv", csv_records(g, STD))
    put("truth/s8_append_level.csv", M.extract_csv(g, STD[0]))

    # ---------------- s9: the legacy archive to migrate (and the s2 folders again)
    put("truth/s9_scarisoara_report.txt", M.migration_report(M.read_legacy(sca)))
    put("truth/s9_rachitele_report.txt", M.migration_report(M.read_legacy(rch)))
    put("truth/s9_baisoara_report.txt", M.migration_report(M.read_legacy(bai)))
    # an archive card with a clock reset (time goes backwards), a duplicated day file, a torn line
    ar_recs = list(stream(901, T("2024-10-20T21:00:00Z"), T("2024-11-03T22:00:00Z"), ids=(1, 2, 4, 5), level_ten=True))
    ar = legacy_folder(ar_recs, LCH, "RO-AP-02", "Gârda de Sus", torn_tail=True, fw="2.1")
    k = "DATA/20241029.TXT"
    ls = ar[k].split(b"\r\n")
    reset = [b"00:00:00;1;" + ls[100].split(b";")[2], b"00:00:00;2;" + ls[101].split(b";")[2]]
    ls[150:150] = reset
    ar[k] = b"\r\n".join(ls)
    ar["DATA/20241030 (2).TXT"] = ar["DATA/20241030.TXT"]
    put_folder("check_inputs/s9/arhiva-garda-2024-11", ar)
    La = M.read_legacy(ar)
    put("truth/s9_garda_report.txt", M.migration_report(La))
    put("truth/s9_garda_level.csv", M.extract_csv([(t, c_, v) for t, c_, v, _ in La["records"]], STD[0]))
    put("truth/s9_garda_info_sel.txt", sel_info(M.legacy_info(La)))

    # ---------------- s10: stitching a station's cards into one series
    def history(seed, sid, name, starts, conflict_card=None, gap_after=None):
        cards = []
        full = list(stream(seed, starts[0], starts[-1]))
        for k in range(len(starts) - 1):
            a = starts[k] - (DAY if k else 0)
            b = starts[k + 1]
            if gap_after is not None and k == gap_after:
                b -= 3 * DAY
            recs = [r for r in full if a <= r[0] < b]
            if conflict_card is not None and k == conflict_card:
                w0 = starts[k] - DAY + 5 * 3600
                recs = [(t, c_, v + (7 if c_ == 1 and w0 <= t < w0 + 600 else 0)) for t, c_, v in recs]
            c = M.Card(512, sid, name, STD, a - 600)
            c.append(recs)
            assert c.seq <= c.R
            cards.append(c)
        return cards

    hs = [T("2026-08-01T00:00:00Z"), T("2026-08-13T00:00:00Z"), T("2026-08-25T00:00:00Z"),
          T("2026-09-06T00:00:00Z"), T("2026-09-18T00:00:00Z")]
    hist = history(1001, "RO-AP-05", "Băișoara", hs, conflict_card=2, gap_after=1)
    names = []
    for k, c in enumerate(hist):
        n = f"baisoara-card{k + 1}.img"
        names.append(n)
        put(f"samples/history/{n}", c.bytes())
    hs2 = [T("2026-05-02T00:00:00Z"), T("2026-05-14T00:00:00Z"), T("2026-05-26T00:00:00Z"), T("2026-06-07T00:00:00Z")]
    h2 = history(1002, "RO-AP-06", "Mărișel", hs2, conflict_card=2, gap_after=0)
    for k, c in enumerate(h2):
        put(f"check_inputs/s10/marisel-c{k + 1}.img", c.bytes())
    put("check_inputs/s10/other-station.img", card(512, "RO-AP-07", "Albac", T("2026-05-20T00:00:00Z"),
                                                    T("2026-05-25T00:00:00Z"), 1003).bytes())
    opened = [M.open_card(c.bytes()) for c in h2]
    order = [2, 0, 1]                                  # the order the check passes them in
    csv, out = M.stitch([opened[i] for i in order], "level", 1800)
    put("truth/s10_marisel_level.csv", csv)
    put("truth/s10_marisel_level_out.txt", out)
    csv, out = M.stitch([opened[i] for i in order], "rain", 1800)
    put("truth/s10_marisel_rain.csv", csv)
    put("truth/s10_marisel_rain_out.txt", out)


def sel_info(text):
    """the info lines that do not depend on how a writer packs blocks: station, time, channels."""
    return "\n".join(l for l in text.splitlines() if l.startswith(("station:", "time:", "channel "))) + "\n"


def quick_text(c, img):
    """fsck --quick (docs/FSCK-QUICK.md): the same superblock and last-record lines; the blocks line names only the
    oldest and head seq and the blocks dropped right after the head."""
    R, bs = c["R"], c["bs"]
    head = c["head"]
    dropped = 0
    pos = (head % R)                                   # position after the head
    for _ in range(8):
        o = (M.RING_START + pos) * bs
        b = img[o:o + bs]
        if not any(b) or M.parse_block(b, bs, pos, R):
            break
        dropped += 1
        pos = (pos + 1) % R
    out = ["fsck: superblock ok" if c["sb_ok"] else "fsck: superblock repaired",
           f"fsck: quick oldest_seq={c['oldest']} head_seq={head} dropped={dropped}",
           f"fsck: last_record={M.iso(c['valid'][head][2][-1][0])}",
           "fsck: clean" if c["sb_ok"] and not dropped else "fsck: repaired"]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------ big images
BIG_CH = [M.chan(1, "stage", "m", 3), M.chan(2, "turb", "NTU", 1), M.chan(3, "temp_w", "degC", 2),
          M.chan(4, "rain", "mm", 1, "counter"), M.chan(5, "batt", "V", 2)]
W = 40                                                 # seconds per block in the big cards (1 Hz stage)


class BigStream:
    """Block content as a pure function of seq: block s covers [T0 + (s-1)*40, T0 + s*40)."""

    def __init__(self, seed, t0, nblocks):
        assert t0 % 3600 == 0
        self.t0 = t0
        rng = random.Random(seed)
        hours = nblocks * W // 3600 + 2
        lvl, wet, rain_left, inten = 420, 0, 0, 0
        self.L, self.TU, self.BA = [], [], []
        self.TW, self.RA = [], []
        for h in range(hours):
            t = t0 + h * 3600
            season = wave(t - SEASON0, YEAR, 1000)
            for k in range(6):
                tk = t + 600 * k
                if rain_left == 0 and rng.random() < 0.006:
                    rain_left, inten = rng.randrange(4, 50), rng.randrange(1, 30)
                r = 0
                if rain_left:
                    r = max(0, inten + rng.randrange(-4, 5))
                    rain_left -= 1
                wet = wet * 97 // 100 + r * 6
                self.RA.append(r)
                diur = wave(tk - 6 * 3600, DAY, 1000)
                self.TW.append(450 + season * 380 // 1000 + diur * 90 // 1000 + rng.randrange(-6, 7))
            lvl += (420 + season * 60 // 1000 + wet - lvl) // 3 + rng.randrange(-2, 3)
            self.L.append(lvl)
            self.TU.append(30 + wet // 4 + rng.randrange(0, 5))
            self.BA.append(1262 + wave(t - 6 * 3600, DAY, 25) + season * 18 // 1000 + rng.randrange(-2, 3))
        rip = [rng.randrange(-6, 7) for _ in range(1009)]
        self.RIP = rip + rip
        # per phase (block index mod 90): record layout in time then channel order
        self.phase = []
        for ph in range(90):
            off = ph * W                             # seconds into the hour
            lay = []
            for i in range(W):
                s = off + i
                lay.append((i, 1))
                if s % 4 == 0:
                    lay.append((i, 2))
                if s % 600 == 0:
                    lay.append((i, 3))
                    lay.append((i, 4))
                if s == 0:
                    lay.append((i, 5))
            n = len(lay)
            tmpl = b"".join(struct.pack("<Ii", ch | (dt << 8), 0) for dt, ch in lay)
            st = struct.Struct("<" + "4xi" * n)
            # where each record's value comes from: ('s', i) stage second i, ('t', i) turb, ('w',), ('r',), ('b',)
            order = []
            tcount = 0
            for dt, ch in lay:
                if ch == 1:
                    order.append(dt)
                elif ch == 2:
                    order.append(W + tcount)
                    tcount += 1
                else:
                    order.append({3: W + 10, 4: W + 11, 5: W + 12}[ch])
            self.phase.append((n, int.from_bytes(tmpl, "little"), st, order, lay))

    def records(self, s):
        """(t, ch, raw) of block s, plus base."""
        n, _, _, order, lay = self.phase[(s - 1) % 90]
        vals = self._vals(s)
        base = self.t0 + (s - 1) * W
        return base, [(base + dt, ch, vals[order[k]]) for k, (dt, ch) in enumerate(lay)]

    def _vals(self, s):
        e = (s - 1) * W
        h = e // 3600
        tenth = e // 600
        o = e % 1009
        L = self.L[h]
        stage = [L + r for r in self.RIP[o:o + W]]
        tu = self.TU[h]
        turb = [tu + r for r in self.RIP[o + 3:o + 13]]
        return stage + turb + [self.TW[tenth], self.RA[tenth], self.BA[h]]

    def block(self, s):
        n, tmpl, st, order, _ = self.phase[(s - 1) % 90]
        vals = self._vals(s)
        body = (int.from_bytes(st.pack(*[vals[k] for k in order]), "little") | tmpl).to_bytes(8 * n, "little")
        hdr = M.HDR.pack(M.BLK_MAGIC, n, s, self.t0 + (s - 1) * W)
        crc = zlib.crc32(body, zlib.crc32(hdr))
        return hdr + struct.pack("<I", crc) + body + bytes(512 - 16 - 8 * n)


def big_2g(out_dir):
    total = 4194304                                    # 2 GiB of 512-byte blocks
    R = total - M.RING_START
    X = 1000003
    H = R + X
    t0 = T("2020-03-13T00:00:00Z")
    bsm = BigStream(2002, t0, H + 1)
    sb = M.superblock(512, total, 31, t0 - 7200, "RO-AP-02", "Gârda de Sus", R - 300, len(BIG_CH))
    path = os.path.join(out_dir, "garda-2gb.img")
    h = hashlib.sha256()
    with open(path, "wb") as f:
        head = sb + sb + M.chantable(512, BIG_CH) + bytes(512)
        f.write(head)
        h.update(head)
        chunk = []
        for pos in range(R):
            s = R + pos + 1 if pos < X else pos + 1
            chunk.append(bsm.block(s))
            if len(chunk) == 4096:
                b = b"".join(chunk)
                f.write(b)
                h.update(b)
                chunk = []
        if chunk:
            b = b"".join(chunk)
            f.write(b)
            h.update(b)
    return path, h.hexdigest(), bsm, (R, X, H, total)


def big_4g(out_dir):
    total = 8388608                                    # 4 GiB, written only at the start: sparse
    R = total - M.RING_START
    H = 393216
    t0 = T("2026-06-01T00:00:00Z")
    bsm = BigStream(4004, t0, H + 2)
    sbA = M.superblock(512, total, 6, t0 - 3600, "RO-AP-08", "Răchițele", 1024, len(BIG_CH))
    sbB = M.superblock(512, total, 5, t0 - 3600, "RO-AP-08", "Răchițele", 1, len(BIG_CH))
    path = os.path.join(out_dir, "rachitele-4gb-sparse.img")
    h = hashlib.sha256()
    with open(path, "wb") as f:
        head = sbA + sbB + M.chantable(512, BIG_CH) + bytes(512)
        f.write(head)
        h.update(head)
        chunk = []
        for s in range(1, H + 1):
            chunk.append(bsm.block(s))
            if len(chunk) == 4096:
                b = b"".join(chunk)
                f.write(b)
                h.update(b)
                chunk = []
        tornb = bsm.block(H + 1)[:200] + bytes(312)
        chunk.append(tornb)
        b = b"".join(chunk)
        f.write(b)
        h.update(b)
        written = (M.RING_START + H + 1) * 512
        f.truncate(total * 512)
    z = bytes(1 << 20)
    left = total * 512 - written
    while left:
        n = min(left, len(z))
        h.update(z[:n])
        left -= n
    return path, h.hexdigest(), bsm, (R, H, total)


def big_truth(bsm2, p2, bsm4, p4):
    R, X, H, total = p2
    oldest, t0 = X + 1, bsm2.t0
    first = t0 + X * W
    last = t0 + H * W - 1
    ch = BIG_CH
    # info
    counts = {1: R * W, 2: R * 10}
    n10 = len(range((first + 599) // 600 * 600, last + 1, 600))
    counts[3] = counts[4] = n10
    counts[5] = len(range((first + 3599) // 3600 * 3600, last + 1, 3600))
    lines = ["station: RO-AP-02 Gârda de Sus", f"format: v3 block_size=512 blocks={total} ring={R}",
             f"blocks: oldest_seq={oldest} head_seq={H}", f"time: {M.iso(first)} .. {M.iso(last)}"]
    for c in ch:
        lines.append(f"channel {c['id']} {c['name']} {c['unit']} decimals={c['dec']} records={counts[c['id']]}")
    put("truth/s5_garda_info.txt", "\n".join(lines) + "\n")

    def recs_of(cid, a, b):
        """records of channel cid with a <= t < b, from the block function (only blocks that hold them)."""
        out = []
        s0 = max(oldest, (a - t0) // W + 1)
        s1 = min(H, (b - 1 - t0) // W + 1)
        if cid in (3, 4, 5):
            step = {3: 600, 4: 600, 5: 3600}[cid]
            t = (max(a, first) + step - 1) // step * step
            while t < min(b, last + 1):
                s = (t - t0) // W + 1
                base, rs = bsm2.records(s)
                out += [r for r in rs if r[1] == cid and r[0] == t]
                t += step
            return out
        for s in range(s0, s1 + 1):
            base, rs = bsm2.records(s)
            out += [r for r in rs if r[1] == cid and a <= r[0] < b]
        return out

    put("truth/s5_garda_batt.csv", M.extract_csv(recs_of(5, first, last + 1), ch[4]))
    day = recs_of(1, T("2026-03-29T00:00:00Z"), T("2026-03-29T06:00:00Z"))
    assert len(day) == 21600
    put("truth/s5_garda_stage_0329.csv", M.extract_csv(day, ch[0]))
    tw = recs_of(3, first, last + 1)
    put("truth/s5_garda_daily_temp_w.csv", M.daily_csv(tw, ch[2]))
    put("truth/s7_garda_quick.txt", "\n".join([
        "fsck: superblock ok", f"fsck: quick oldest_seq={oldest} head_seq={H} dropped=0",
        f"fsck: last_record={M.iso(last)}", "fsck: clean"]) + "\n")
    # 4 GiB sparse card
    R4, H4, total4 = p4
    last4 = bsm4.t0 + H4 * W - 1
    put("truth/s7_rachitele_quick.txt", "\n".join([
        "fsck: superblock ok", f"fsck: quick oldest_seq=1 head_seq={H4} dropped=1",
        f"fsck: last_record={M.iso(last4)}", "fsck: repaired"]) + "\n")
    # append after the head (the logger's next two minutes), then extract stage from five minutes before the end
    nb = []
    for s in (H4 + 1, H4 + 2, H4 + 3):
        nb += bsm4.records(s)[1]
    put("check_inputs/s7/rachitele-next.csv", csv_records(nb, BIG_CH))
    frm = last4 - 299
    old = []
    for s in range((frm - bsm4.t0) // W + 1, H4 + 1):
        old += [r for r in bsm4.records(s)[1] if r[1] == 1 and r[0] >= frm]
    put("truth/s7_rachitele_from.txt", M.iso(frm) + "\n")
    put("truth/s7_rachitele_stage_tail.csv", M.extract_csv(old + [r for r in nb if r[1] == 1], BIG_CH[0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--big", metavar="DIR", help="write the two big card images (2 GiB, 4 GiB sparse) into DIR")
    ap.add_argument("--truth-only", action="store_true", help="with --big: only the truth that depends on them")
    a = ap.parse_args()
    if a.big:
        os.makedirs(a.big, exist_ok=True)
        if a.truth_only:
            b2 = BigStream(2002, T("2020-03-13T00:00:00Z"), 4194300 + 1000003 + 1)
            b4 = BigStream(4004, T("2026-06-01T00:00:00Z"), 393216 + 2)
            big_truth(b2, (4194300, 1000003, 4194300 + 1000003, 4194304), b4, (8388604, 393216, 8388608))
            return
        p2, h2, b2, x2 = big_2g(a.big)
        print(f"{p2} {h2}")
        p4, h4, b4, x4 = big_4g(a.big)
        print(f"{p4} {h4}")
        big_truth(b2, x2, b4, x4)
        return
    make_all()
    b2 = BigStream(2002, T("2020-03-13T00:00:00Z"), 4194300 + 1000003 + 1)
    b4 = BigStream(4004, T("2026-06-01T00:00:00Z"), 393216 + 2)
    big_truth(b2, (4194300, 1000003, 4194300 + 1000003, 4194304), b4, (8388604, 393216, 8388608))


if __name__ == "__main__":
    main()
