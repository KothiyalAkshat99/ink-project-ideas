"""Reference model for tslog: the v3 card format (docs/FORMAT.md, FORMAT-4K.md), the legacy v2 card folders
(docs/LEGACY.md), Romanian legal time (EET/EEST), and every output the checks compare (docs/CLI.md, DAILY.md,
MIGRATION.md, STITCH.md). Standard library only; deterministic."""
import calendar
import struct
import time
import zlib

SB_MAGIC = b"TSLOG3\r\n"
BLK_MAGIC = b"TB"
RING_START = 4
REC = struct.Struct("<Ii")
HDR = struct.Struct("<2sHII")          # magic, count, seq, base_utc (then crc u32 at 12)

COMMA = str.maketrans({"ş": "ș", "ţ": "ț", "Ş": "Ș", "Ţ": "Ț"})


def norm_name(s):
    return s.translate(COMMA)


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def parse_iso(s):
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def fmt(raw, d):
    sign = "-" if raw < 0 else ""
    a = abs(raw)
    if d == 0:
        return f"{sign}{a}"
    p = 10 ** d
    return f"{sign}{a // p}.{a % p:0{d}d}"


def round_half_away(num, den):
    """round(num/den) half away from zero, integers only."""
    s = -1 if (num < 0) != (den < 0) and num != 0 else 1
    num, den = abs(num), abs(den)
    return s * ((2 * num + den) // (2 * den))


def parse_value(text, d):
    """'12.3456' or '-0,5' (decimal comma) -> raw int at d decimals, half away from zero."""
    t = text.strip().replace(",", ".")
    neg = t.startswith("-")
    if neg or t.startswith("+"):
        t = t[1:]
    if not t or t.count(".") > 1 or not t.replace(".", "").isdigit():
        raise ValueError(text)
    ip, _, fp = t.partition(".")
    num = int((ip or "0") + fp) if (ip or fp) else 0
    den = 10 ** len(fp)
    raw = round_half_away(num * 10 ** d, den)
    return -raw if neg else raw


# ---------------------------------------------------------------- Romanian legal time (EU rules since 1996)
def _last_sunday(y, m):
    nd = calendar.monthrange(y, m)[1]
    wd = calendar.weekday(y, m, nd)           # Monday 0 .. Sunday 6
    return nd - ((wd - 6) % 7)


def dst_bounds(y):
    a = calendar.timegm((y, 3, _last_sunday(y, 3), 1, 0, 0))
    b = calendar.timegm((y, 10, _last_sunday(y, 10), 1, 0, 0))
    return a, b


def ro_offset(t):
    y = time.gmtime(t).tm_year
    a, b = dst_bounds(y)
    return 10800 if a <= t < b else 7200


def local_parts(t):
    return time.gmtime(t + ro_offset(t))


def local_to_utc(y, mo, d, h, mi, s, second=False):
    """None for a local time that does not exist; the first (EEST) or second (EET) occurrence of a repeated one."""
    naive = calendar.timegm((y, mo, d, h, mi, s))
    c = [naive - off for off in (10800, 7200) if ro_offset(naive - off) == off]
    if not c:
        return None
    if len(c) == 2:
        return c[1] if second else c[0]
    return c[0]


def is_repeated(y, mo, d, h, mi, s):
    naive = calendar.timegm((y, mo, d, h, mi, s))
    return sum(1 for off in (10800, 7200) if ro_offset(naive - off) == off) == 2


# ---------------------------------------------------------------- v3 card writer
def chan(i, name, unit, dec, kind="sample"):
    return {"id": i, "name": name, "unit": unit, "dec": dec, "kind": kind}


def superblock(bs, total, gen, created, sid, name, ckpt, nch):
    b = bytearray(bs)
    b[0:8] = SB_MAGIC
    struct.pack_into("<HHIIIII", b, 8, 3, bs, total, RING_START, total - RING_START, gen, created)
    b[32:48] = sid.encode("ascii").ljust(16, b"\0")
    nb = name.encode("utf-8")
    assert len(nb) <= 64
    b[48:112] = nb.ljust(64, b"\0")
    struct.pack_into("<IHH", b, 112, ckpt, nch, 0)
    struct.pack_into("<I", b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def chantable(bs, chans):
    b = bytearray(bs)
    assert len(chans) <= 15
    for k, c in enumerate(chans):
        o = 32 * k
        struct.pack_into("<BBBB", b, o, c["id"], c["dec"], 1 if c["kind"] == "counter" else 0, 0)
        b[o + 4:o + 20] = c["name"].encode("ascii").ljust(16, b"\0")
        b[o + 20:o + 28] = c["unit"].encode("ascii").ljust(8, b"\0")
    struct.pack_into("<I", b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def data_block(bs, seq, base, recs):
    """recs: list of (t, ch, raw), t >= base."""
    body = b"".join(REC.pack(ch | ((t - base) << 8), raw) for t, ch, raw in recs)
    hdr = HDR.pack(BLK_MAGIC, len(recs), seq, base)
    crc = zlib.crc32(hdr + body)
    return (hdr + struct.pack("<I", crc) + body).ljust(bs, b"\0")


class Card:
    """An in-memory v3 card image built the way the logger firmware fills it (fill each block, then the next)."""

    def __init__(self, total, sid, name, chans, created, bs=512, gen=1, ckpt=0):
        self.bs, self.total, self.sid, self.name, self.chans = bs, total, sid, name, chans
        self.R = total - RING_START
        self.maxrec = (bs - 16) // 8
        self.img = bytearray(total * bs)
        self.created, self.gen, self.ckpt = created, gen, ckpt
        self.seq = 0
        self.write_super()
        self.img[2 * bs:3 * bs] = chantable(bs, chans)
        self.last_t = None

    def write_super(self, copies=(0, 1), gen=None, ckpt=None):
        sb = superblock(self.bs, self.total, self.gen if gen is None else gen, self.created, self.sid, self.name,
                        self.ckpt if ckpt is None else ckpt, len(self.chans))
        for c in copies:
            self.img[c * self.bs:(c + 1) * self.bs] = sb

    def pos_of(self, seq):
        return RING_START + (seq - 1) % self.R

    def put_block(self, seq, base, recs):
        o = self.pos_of(seq) * self.bs
        self.img[o:o + self.bs] = data_block(self.bs, seq, base, recs)

    def append(self, recs):
        cur, base = [], None
        for r in recs:
            t = r[0]
            assert self.last_t is None or t >= self.last_t, (t, self.last_t)
            self.last_t = t
            if cur and (len(cur) == self.maxrec or t - base >= 1 << 24):
                self.seq += 1
                self.put_block(self.seq, base, cur)
                cur = []
            if not cur:
                base = t
            cur.append(r)
        if cur:
            self.seq += 1
            self.put_block(self.seq, base, cur)

    def bytes(self):
        return bytes(self.img)


# ---------------------------------------------------------------- v3 card reader (the truth's view of a card)
def parse_super(b):
    if b[:8] != SB_MAGIC or struct.unpack_from("<I", b, 508)[0] != zlib.crc32(bytes(b[:508])):
        return None
    ver, bs, total, rs, rb, gen, created = struct.unpack_from("<HHIIIII", b, 8)
    ckpt, nch, _ = struct.unpack_from("<IHH", b, 112)
    return {"ver": ver, "bs": bs, "total": total, "ring_start": rs, "R": rb, "gen": gen, "created": created,
            "sid": b[32:48].rstrip(b"\0").decode("ascii"), "name": b[48:112].rstrip(b"\0").decode("utf-8"),
            "ckpt": ckpt, "nch": nch}


def parse_chans(b, n):
    assert struct.unpack_from("<I", b, 508)[0] == zlib.crc32(bytes(b[:508])), "channel table crc"
    out = []
    for k in range(n):
        o = 32 * k
        i, dec, kind, _ = struct.unpack_from("<BBBB", b, o)
        out.append(chan(i, b[o + 4:o + 20].rstrip(b"\0").decode(), b[o + 20:o + 28].rstrip(b"\0").decode(), dec,
                        "counter" if kind else "sample"))
    return out


def parse_block(b, bs, pos, R):
    """(seq, base, recs) or None. pos is the ring position (0-based)."""
    if b[:2] != BLK_MAGIC:
        return None
    _, count, seq, base = HDR.unpack_from(b, 0)
    if not 1 <= count <= (bs - 16) // 8 or seq < 1:
        return None
    crc = struct.unpack_from("<I", b, 12)[0]
    if zlib.crc32(bytes(b[:12]) + bytes(b[16:16 + 8 * count])) != crc:
        return None
    if (seq - 1) % R != pos:
        return None
    recs = []
    for k in range(count):
        w, raw = REC.unpack_from(b, 16 + 8 * k)
        recs.append((base + (w >> 8), w & 0xFF, raw))
    return seq, base, recs


def open_card(img):
    """Read a whole card image the way the docs define it (after the s6 errata: only blocks within ring_blocks of
    the head count). Returns a dict with everything the outputs need."""
    s0 = parse_super(img[0:512])
    s1 = None
    if s0:
        bs = s0["bs"]
        s1 = parse_super(img[bs:bs + 512])
    else:
        for bs in (512, 4096):
            s1 = parse_super(img[bs:bs + 512])
            if s1 and s1["bs"] == bs:
                break
    sbs = [s for s in (s0, s1) if s]
    sb = s1 if s0 is None or (s1 and s1["gen"] > s0["gen"]) else s0
    chans = parse_chans(img[2 * bs:3 * bs], sb["nch"])
    R = sb["R"]
    valid, nonzero_bad = {}, []
    for pos in range(R):
        o = (RING_START + pos) * bs
        b = img[o:o + bs]
        p = parse_block(b, bs, pos, R)
        if p:
            valid[p[0]] = (pos, p[1], p[2])
        elif any(b):
            nonzero_bad.append(pos)
    head = max(valid) if valid else 0
    stale = [s for s in valid if s <= head - R]
    for s in stale:
        nonzero_bad.append(valid.pop(s)[0])
    seqs = sorted(valid)
    return {"sb": sb, "sb_ok": len(sbs) == 2, "chans": chans, "bs": bs, "R": R, "valid": valid, "seqs": seqs,
            "dropped": sorted(nonzero_bad), "head": head, "oldest": seqs[0] if seqs else 0}


def card_records(c):
    for s in c["seqs"]:
        for r in c["valid"][s][2]:
            yield r


def chan_by_name(chans, name):
    for ch in chans:
        if ch["name"] == name:
            return ch
    raise KeyError(name)


def extract_csv(records, ch, frm=None, to=None):
    lines = ["utc,value"]
    for t, cid, raw in records:
        if cid != ch["id"] or (frm is not None and t < frm) or (to is not None and t >= to):
            continue
        lines.append(f"{iso(t)},{fmt(raw, ch['dec'])}")
    return "\n".join(lines) + "\n"


def info_text(sid, name, fmt_line, blocks_line, records, chans):
    first = last = None
    counts = {ch["id"]: 0 for ch in chans}
    for t, cid, _ in records:
        first = t if first is None else first
        last = t
        if cid in counts:
            counts[cid] += 1
    out = [f"station: {sid} {norm_name(name)}", fmt_line]
    if blocks_line:
        out.append(blocks_line)
    out.append(f"time: {iso(first)} .. {iso(last)}" if first is not None else "time: -")
    for ch in chans:
        out.append(f"channel {ch['id']} {ch['name']} {ch['unit']} decimals={ch['dec']} records={counts[ch['id']]}")
    return "\n".join(out) + "\n"


def card_info(c):
    sb = c["sb"]
    bl = f"blocks: oldest_seq={c['oldest']} head_seq={c['head']}" if c["head"] else "blocks: empty"
    return info_text(sb["sid"], sb["name"], f"format: v3 block_size={c['bs']} blocks={sb['total']} ring={c['R']}",
                     bl, list(card_records(c)), c["chans"])


def missing_ranges(c):
    out = []
    seqs = c["seqs"]
    for a, b in zip(seqs, seqs[1:]):
        if b != a + 1:
            out.append((a + 1, b - 1, c["valid"][a][2][-1][0], c["valid"][b][1]))
    return out


def fsck_text(c):
    out = ["fsck: superblock ok" if c["sb_ok"] else "fsck: superblock repaired"]
    if c["head"]:
        out.append(f"fsck: blocks valid={len(c['seqs'])} dropped={len(c['dropped'])} oldest_seq={c['oldest']} "
                   f"head_seq={c['head']}")
        for a, b, t1, t2 in missing_ranges(c):
            out.append(f"fsck: missing seq={a}..{b} ({iso(t1)} .. {iso(t2)})")
        out.append(f"fsck: last_record={iso(c['valid'][c['head']][2][-1][0])}")
    else:
        out.append(f"fsck: blocks valid=0 dropped={len(c['dropped'])} oldest_seq=- head_seq=-")
        out.append("fsck: last_record=-")
    out.append("fsck: clean" if c["sb_ok"] and not c["dropped"] else "fsck: repaired")
    return "\n".join(out) + "\n"


def gap_lines(c):
    return [f"gap: seq {a}..{b} missing ({iso(t1)} .. {iso(t2)})" for a, b, t1, t2 in missing_ranges(c)]


# ---------------------------------------------------------------- daily summaries (docs/DAILY.md)
def hydro_day(t):
    """The hydrological day (07:00 local to 07:00 local) holding UTC t: (date string, start utc, end utc)."""
    lp = local_parts(t)
    y, m, d = lp.tm_year, lp.tm_mon, lp.tm_mday
    if lp.tm_hour < 7:
        prev = calendar.timegm((y, m, d, 12, 0, 0)) - 86400
        g = time.gmtime(prev)
        y, m, d = g.tm_year, g.tm_mon, g.tm_mday
    start = local_to_utc(y, m, d, 7, 0, 0)
    g = time.gmtime(calendar.timegm((y, m, d, 12, 0, 0)) + 86400)
    end = local_to_utc(g.tm_year, g.tm_mon, g.tm_mday, 7, 0, 0)
    return f"{y:04d}-{m:02d}-{d:02d}", start, end


def daily_csv(records, ch, day_from=None, day_to=None):
    days = {}
    order = []
    cache = {}
    for t, cid, raw in records:
        if cid != ch["id"]:
            continue
        key = t // 3600
        hd = cache.get(key)
        if hd is None or not (hd[1] <= t < hd[2]):
            hd = hydro_day(t)
            cache[key] = hd
        day = hd[0]
        if (day_from and day < day_from) or (day_to and day > day_to):
            continue
        a = days.get(day)
        if a is None:
            a = days[day] = [hd, 0, None, None, 0]
            order.append(day)
        a[1] += 1
        a[2] = raw if a[2] is None else min(a[2], raw)
        a[3] = raw if a[3] is None else max(a[3], raw)
        a[4] += raw
    d = ch["dec"]
    if ch["kind"] == "counter":
        lines = ["day,hours,n,sum"]
    else:
        lines = ["day,hours,n,min,max,mean"]
    for day in sorted(order):
        (_, st, en), n, mn, mx, sm = days[day]
        hours = (en - st) // 3600
        if ch["kind"] == "counter":
            lines.append(f"{day},{hours},{n},{fmt(sm, d)}")
        else:
            lines.append(f"{day},{hours},{n},{fmt(mn, d)},{fmt(mx, d)},{fmt(round_half_away(sm * 10, n), d + 1)}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- legacy v2 card folders (docs/LEGACY.md)
def legacy_station_txt(sid, name_cedilla, fw, chans):
    lines = [f"ID={sid}", f"NAME={name_cedilla}", f"FW={fw}"]
    for k, c in enumerate(chans, 1):
        lines.append(f"CH{k}={c['name']},{c['unit']},{c['dec']}" + (",counter" if c["kind"] == "counter" else ""))
    return ("\r\n".join(lines) + "\r\n").encode("iso-8859-2")


def legacy_value(raw, d):
    return fmt(raw, d).replace(".", ",")


def read_legacy(files):
    """files: {relative path: bytes} of one card folder. Returns dict(sid, name, chans, records, skipped, days,
    ignored, lines) where records are (utc, ch_id, raw, src) in the order the docs define and skipped lists
    (src, reason). Implements docs/LEGACY.md and, for the report, docs/MIGRATION.md."""
    st = files["STATION.TXT"].decode("iso-8859-2").replace("\r\n", "\n").split("\n")
    kv = dict(l.split("=", 1) for l in st if "=" in l)
    chans = []
    for k in range(1, 16):
        v = kv.get(f"CH{k}")
        if not v:
            continue
        p = v.split(",")
        chans.append(chan(k, p[0], p[1], int(p[2]), "counter" if len(p) > 3 and p[3] == "counter" else "sample"))
    byid = {c["id"]: c for c in chans}
    names = sorted(n for n in files if n.startswith("DATA/"))
    data = [n for n in names if len(n) == 17 and n[5:13].isdigit() and n.endswith(".TXT")]
    ignored = [n for n in names if n not in data]
    records, skipped = [], []
    last_t = None
    nlines = 0
    for fn in data:
        y, mo, d = int(fn[5:9]), int(fn[9:11]), int(fn[11:13])
        raw = files[fn]
        parts = raw.split(b"\n")
        complete = parts[:-1]
        tail = parts[-1]
        seen_back = False
        prev_local = None
        for ln, line in enumerate(complete, 1):
            nlines += 1
            src = f"{fn}:{ln}"
            s = line.rstrip(b"\r").decode("ascii", "replace")
            f = s.split(";")
            try:
                hh, mm, ss = (int(x) for x in f[0].split(":"))
                assert len(f) == 3 and len(f[0]) == 8 and 0 <= hh < 24 and 0 <= mm < 60 and 0 <= ss < 60
                cid = int(f[1])
            except (ValueError, AssertionError, IndexError):
                skipped.append((src, "bad line"))
                continue
            loc = hh * 3600 + mm * 60 + ss
            if prev_local is not None and loc < prev_local:
                seen_back = True
            prev_local = loc
            if cid not in byid:
                skipped.append((src, "unknown channel"))
                continue
            try:
                v = parse_value(f[2], byid[cid]["dec"])
            except ValueError:
                skipped.append((src, "bad line"))
                continue
            t = local_to_utc(y, mo, d, hh, mm, ss, second=seen_back and is_repeated(y, mo, d, hh, mm, ss))
            if t is None:
                skipped.append((src, "nonexistent local time"))
                continue
            if last_t is not None and t < last_t:
                skipped.append((src, "time goes backwards"))
                continue
            last_t = t
            records.append((t, cid, v, src))
        if tail.strip():
            nlines += 1
            skipped.append((f"{fn}:{len(complete) + 1}", "torn last line"))
    return {"sid": kv["ID"], "name": kv["NAME"], "chans": chans, "records": records, "skipped": skipped,
            "days": len(data), "ignored": ignored, "lines": nlines}


def legacy_info(L):
    return info_text(L["sid"], L["name"], f"format: legacy-v2 days={L['days']}", None,
                     [(t, c, v) for t, c, v, _ in L["records"]], L["chans"])


def migration_report(L):
    out = [f"migrate: {L['sid']} {norm_name(L['name'])}",
           f"source: legacy-v2 days={L['days']} lines={L['lines']}"]
    for n in L["ignored"]:
        out.append(f"ignored: {n}")
    counts = {c["id"]: 0 for c in L["chans"]}
    for _, cid, _, _ in L["records"]:
        counts[cid] += 1
    for c in L["chans"]:
        out.append(f"channel {c['name']} records={counts[c['id']]}")
    for src, why in L["skipped"]:
        out.append(f"skipped: {src} {why}")
    out.append(f"result: records={len(L['records'])} skipped={len(L['skipped'])}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- stitch (docs/STITCH.md)
def stitch(cards, chname, gap):
    """cards: list of opened cards (open_card), in the order given. Returns (csv, stdout text)."""
    sid = cards[0]["sb"]["sid"]
    for c in cards:
        assert c["sb"]["sid"] == sid
    lastt = [max((r[0] for r in card_records(c)), default=0) for c in cards]
    rank = sorted(range(len(cards)), key=lambda i: (lastt[i], i))   # newer card wins a conflict
    pri = {i: k for k, i in enumerate(rank)}
    rows = {}
    dup = 0
    conflicts = []
    ch0 = None
    for i, c in enumerate(cards):
        ch = chan_by_name(c["chans"], chname)
        ch0 = ch0 or ch
        for t, cid, raw in card_records(c):
            if cid != ch["id"]:
                continue
            if t not in rows:
                rows[t] = (raw, pri[i])
                continue
            praw, pp = rows[t]
            if praw == raw:
                dup += 1
            else:
                win, lose = (raw, praw) if pri[i] > pp else (praw, raw)
                conflicts.append((t, win, lose))
            if pri[i] > pp:
                rows[t] = (raw, pri[i])
    conf = len(conflicts)
    d = ch0["dec"]
    ts = sorted(rows)
    lines = ["utc,value"] + [f"{iso(t)},{fmt(rows[t][0], d)}" for t in ts]
    gaps = [(a, b) for a, b in zip(ts, ts[1:]) if b - a > gap]
    out = [f"stitch: {sid} cards={len(cards)} rows={len(ts)} duplicates={dup} conflicts={conf} gaps={len(gaps)}"]
    for t, win, lose in sorted(conflicts):
        out.append(f"conflict: {iso(t)} kept={fmt(win, d)} dropped={fmt(lose, d)}")
    for a, b in gaps:
        out.append(f"gap: {iso(a)} .. {iso(b)}")
    return "\n".join(lines) + "\n", "\n".join(out) + "\n"
