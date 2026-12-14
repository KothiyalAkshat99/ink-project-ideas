"""Reference model of Aroha's hive logger, written from the docs in samples/docs/ (not from any product).

It runs the firmware's documented behaviour at the level of records, frames and flash bytes: aligned wakes,
measurements and fixed-point conversions, the v1/v2 flash log, the send policy, alerts, downlinks, the service-button
flush, brown-out cuts (power lost before the k-th flash operation of a kind), and the NZ daily summary.
"""
import datetime as dt
import struct

SECTOR = 4096
LOG_SECTORS = 8
CFG_A, CFG_B = 8, 9
FLASH_SIZE = 10 * SECTOR
SLOT = 16
FREE, PENDING, COMMITTED, SENT = 0xFF, 0x7F, 0x3F, 0x1F
PAYLOAD_MAX = 51


def crc8(data):
    c = 0
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return int(dt.datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp())


# ------------------------------------------------------------------------------------------- conversions
def fdiv(a, b):
    return a // b  # Python floors


def temp_reg(board, mc):
    """register value the board's sensor returns for milli-degrees C"""
    if board == "B":
        return fdiv(mc * 16, 1000)      # 12-bit, 1/16 degC
    return fdiv(mc * 128, 1000)         # rev C: 16-bit, 1/128 degC


def t16_of(board, reg):
    return reg if board == "B" else fdiv(reg, 8)


def batt_reg(board, mv):
    return fdiv(mv * 4096, 6600) if board == "B" else fdiv(mv * 4096, 9900)


def batt_mv(board, reg):
    return fdiv(reg * 6600, 4096) if board == "B" else fdiv(reg * 9900, 4096)


def temp_field(t16):
    return fdiv(t16 * 10 + 8, 16)


def batt_field(mv):
    return max(0, min(255, fdiv(mv - 2000, 10)))


def weight_field(cfg, raw, t16):
    off = cfg["offset"]
    gpc = cfg["gpc_q16"]
    if cfg.get("cell", "T1") == "T2":
        d = t16 - 400
        off = off + ((cfg["tco_q12"] * d) >> 12)
        gpc = (gpc * ((1 << 24) + cfg["tcs_q24"] * d)) >> 24
    grams = ((raw - off) * gpc + 0x8000) >> 16
    return max(-32768, min(32767, fdiv(grams + 5, 10)))


# ------------------------------------------------------------------------------------------- NZ time
def nz_offset(t):
    """Pacific/Auckland: NZDT (+13) from the last Sunday of September 02:00 NZST to the first Sunday of April
    03:00 NZDT, else NZST (+12)."""
    y = dt.datetime.fromtimestamp(t, dt.timezone.utc).year

    def last_sunday_sep(yy):
        d = dt.date(yy, 9, 30)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)

    def first_sunday_apr(yy):
        d = dt.date(yy, 4, 1)
        return d + dt.timedelta(days=(6 - d.weekday()) % 7)

    def utc(d, hh, off):
        return int(dt.datetime(d.year, d.month, d.day, hh, tzinfo=dt.timezone.utc).timestamp()) - off * 3600

    start = utc(last_sunday_sep(y), 2, 12)   # 02:00 NZST
    end = utc(first_sunday_apr(y), 3, 13)    # 03:00 NZDT
    return 13 if (t >= start or t < end) else 12


def nz_date(t):
    return dt.datetime.fromtimestamp(t + nz_offset(t) * 3600, dt.timezone.utc).date()


# ------------------------------------------------------------------------------------------- flash
class Cut(Exception):
    pass


class Flash:
    def __init__(self, data=None):
        self.b = bytearray(data) if data is not None else bytearray([0xFF]) * FLASH_SIZE
        self.counts = {}
        self.cut = None  # (kind, k)

    def _step(self, kind):
        self.counts[kind] = self.counts.get(kind, 0) + 1
        if self.cut and self.cut[0] == kind and self.cut[1] == self.counts[kind]:
            self.cut = None
            return True
        return False

    def program(self, addr, data, kind):
        if self._step(kind):
            raise Cut(kind)
        for i, v in enumerate(data):
            self.b[addr + i] &= v

    def erase(self, sector, kind):
        if self._step(kind):
            self.b[sector * SECTOR:(sector + 1) * SECTOR] = bytes(SECTOR)
            raise Cut(kind)
        self.b[sector * SECTOR:(sector + 1) * SECTOR] = b"\xff" * SECTOR


def rec_bytes(r, v):
    b = struct.pack("<IHhhB", r["t"], r["seq"], r["w"], r["temp"], r["batt"])
    if v == 2:
        b += bytes([0xFF if r.get("hum") is None else r["hum"]])
    return b


def rec_from(b, v):
    t, seq, w, temp, batt = struct.unpack("<IHhhB", b[:11])
    r = {"t": t, "seq": seq, "w": w, "temp": temp, "batt": batt, "hum": None}
    if v == 2 and b[11] != 0xFF:
        r["hum"] = b[11]
    return r


def header_ok(fl, s):
    h = fl.b[s * SECTOR:s * SECTOR + 9]
    if h[:4] not in (b"HVL1", b"HVL2") or crc8(h[:8]) != h[8]:
        return None
    return (1 if h[:4] == b"HVL1" else 2, struct.unpack("<I", h[4:8])[0])


def scan(fl):
    """-> current sector, its version, next free slot index, records (committed/sent) by seq."""
    best = None
    recs = []
    for s in range(LOG_SECTORS):
        h = header_ok(fl, s)
        if not h:
            continue
        v, sseq = h
        if best is None or sseq > best[1]:
            best = (s, sseq, v)
        for i in range(1, SECTOR // SLOT):
            a = s * SECTOR + i * SLOT
            st = fl.b[a]
            if st not in (COMMITTED, SENT):
                continue
            n = 11 if v == 1 else 12
            body = bytes(fl.b[a + 1:a + 1 + n])
            if crc8(body) != fl.b[a + 1 + n]:
                continue
            r = rec_from(body, v)
            r["sent"] = st == SENT
            r["addr"] = a
            recs.append(r)
    nxt = None
    if best:
        s = best[0]
        last = 0
        for i in range(1, SECTOR // SLOT):
            if fl.b[s * SECTOR + i * SLOT] != FREE or any(x != 0xFF for x in fl.b[s * SECTOR + i * SLOT:s * SECTOR + (i + 1) * SLOT]):
                last = i
        nxt = last + 1
    recs.sort(key=lambda r: r["seq"])
    return best, nxt, recs


class Logger:
    def __init__(self, cfg, fw=1, policy="s3", alerts=True, summary=False, flash=None):
        self.cfg = dict(cfg)
        self.fw = fw
        self.policy = policy
        self.alerts = alerts
        self.summary = summary
        self.fl = flash or Flash()
        self.tx = []
        self.gw = {}
        self.gwsum = {}
        self.boots = []
        self.reboot("power", None)

    # ---- boot
    def reboot(self, reason, t):
        self.boots.append((t, reason))
        self.cur, self.nxt, recs = scan(self.fl)
        self.recs = recs
        self.seq = (max(r["seq"] for r in recs) + 1) if recs else 0
        self.last_w = recs[-1]["w"] if recs else None
        self.sum_done = set()

    # ---- log
    def write_record(self, r):
        v = self.fw
        need_new = self.cur is None or self.nxt >= SECTOR // SLOT or (self.cur[2] != v)
        if need_new:
            s = 0 if self.cur is None else (self.cur[0] + 1) % LOG_SECTORS
            sseq = 1 if self.cur is None else self.cur[1] + 1
            if any(x != 0xFF for x in self.fl.b[s * SECTOR:s * SECTOR + SLOT]):
                self.fl.erase(s, "erase")
                self.recs = [x for x in self.recs if not (s * SECTOR <= x["addr"] < (s + 1) * SECTOR)]
            h = (b"HVL1" if v == 1 else b"HVL2") + struct.pack("<I", sseq)
            self.fl.program(s * SECTOR, h + bytes([crc8(h)]), "header")
            self.cur, self.nxt = (s, sseq, v), 1
        a = self.cur[0] * SECTOR + self.nxt * SLOT
        self.nxt += 1
        body = rec_bytes(r, v)
        self.fl.program(a, bytes([PENDING]), "pending")
        self.fl.program(a + 1, body + bytes([crc8(body)]), "data")
        self.fl.program(a, bytes([COMMITTED]), "commit")
        r = dict(r, sent=False, addr=a)
        self.recs.append(r)
        self.seq += 1
        return r

    # ---- frames
    def frames(self, unsent, flags_base, t, alert):
        v = 2 if self.cfg.get("humidity") == "yes" and self.fw == 2 else 1
        per = 4 if v == 1 else 3
        chunks = [unsent[i:i + per] for i in range(0, len(unsent), per)]
        out = []
        for k, chunk in enumerate(chunks):
            fl = flags_base
            if alert and k == len(chunks) - 1:
                fl |= 1
            if t - chunk[0]["t"] > 7200:
                fl |= 2
            body = bytes([v]) + struct.pack("<H", self.cfg["hive_id"]) + bytes([(len(chunk) << 4) | fl])
            for r in chunk:
                body += rec_bytes(r, v)
            body += struct.pack("<H", crc16(body))
            assert len(body) <= PAYLOAD_MAX
            out.append((v, chunk, fl, body))
        return out

    def send(self, t, link, unsent, flags, limit):
        if limit:
            unsent = unsent[:3 * (4 if not (self.cfg.get("humidity") == "yes" and self.fw == 2) else 3)]
        fr = self.frames(unsent, flags, t, self._alert_now)
        for v, chunk, fl, body in fr:
            self.tx.append((t, v, len(chunk), fl, body.hex()))
            if not link.up(t):
                return
            for r in chunk:
                self.gw.setdefault(r["seq"], r)
            for r in chunk:
                self.fl.program(r["addr"], bytes([SENT]), "sent")
                r["sent"] = True
            dl = link.downlink(t)
            if dl:
                self.apply_downlink(dl)

    def apply_downlink(self, hexs):
        b = bytes.fromhex(hexs)
        i = 0
        while i < len(b):
            c = b[i]
            if c == 1:
                self.cfg["interval_min"] = struct.unpack("<H", b[i + 1:i + 3])[0]
                i += 3
            elif c == 2:
                self.cfg["offset"] = self._raw
                i += 1
            elif c == 3:
                self.cfg["alert_threshold"] = struct.unpack("<H", b[i + 1:i + 3])[0]
                i += 3
            else:
                break

    # ---- one wake
    def wake(self, t, row, link):
        board = self.cfg.get("board", "B")
        raw = row["adc"]
        self._raw = raw
        t16 = t16_of(board, temp_reg(board, row["temp_mc"]))
        mv = batt_mv(board, batt_reg(board, row["batt_mv"]))
        hum = None
        if self.cfg.get("humidity") == "yes" and self.fw == 2:
            hum = row["rh_centi"] // 100
        if self.summary:
            self.daily_summary(t, link)
        r = {"t": t, "seq": self.seq, "w": weight_field(self.cfg, raw, t16), "temp": temp_field(t16),
             "batt": batt_field(mv), "hum": hum}
        r = self.write_record(r)
        self._alert_now = bool(self.alerts and self.last_w is not None
                               and r["w"] <= self.last_w - self.cfg.get("alert_threshold", 150))
        self.last_w = r["w"]
        unsent = [x for x in self.recs if not x["sent"]]
        if self.policy == "s1":
            go = True
        else:
            nxt = t + self.cfg["interval_min"] * 60
            go = self._alert_now or len(unsent) >= 4 or unsent[0]["t"] + 3600 <= nxt
        if go and unsent:
            self.send(t, link, unsent, 0, True)
        self._alert_now = False

    def daily_summary(self, t, link):
        today = nz_date(t)
        prev = today - dt.timedelta(days=1)
        if prev in self.sum_done:
            return
        day = [r for r in self.recs if nz_date(r["t"]) == prev]
        if not day:
            return
        self.sum_done.add(prev)
        ws = [r["w"] for r in sorted(day, key=lambda r: r["t"])]
        ymd = prev.year * 10000 + prev.month * 100 + prev.day
        body = bytes([0x11]) + struct.pack("<HIBhhhh", self.cfg["hive_id"], ymd, len(ws), min(ws), max(ws), ws[0], ws[-1])
        body += struct.pack("<H", crc16(body))
        self.tx.append((t, 0x11, len(ws), 0, body.hex()))
        if link.up(t):
            self.gwsum.setdefault(prev.isoformat(), {"date": prev.isoformat(), "n": len(ws), "min": min(ws), "max": max(ws),
                               "first": ws[0], "last": ws[-1]})

    def button(self, t):
        self._alert_now = False
        unsent = [x for x in self.recs if not x["sent"]]
        if unsent:
            self.send(t, AlwaysUp(), unsent, 4, False)


class AlwaysUp:
    def up(self, t):
        return True

    def downlink(self, t):
        return None


class Link:
    def __init__(self, text=""):
        self.down = []
        self.q = []
        for ln in text.splitlines():
            p = ln.split("#")[0].split()
            if not p:
                continue
            if p[0] == "down":
                self.down.append((parse_iso(p[1]), parse_iso(p[2])))
            elif p[0] == "downlink":
                self.q.append([parse_iso(p[1]), p[2]])

    def up(self, t):
        return not any(a <= t < b for a, b in self.down)

    def downlink(self, t):
        for i, (q, h) in enumerate(self.q):
            if q <= t:
                del self.q[i]
                return h
        return None


def read_scenario(text):
    rows = []
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    head = lines[0].split(",")
    for ln in lines[1:]:
        p = ln.split(",")
        r = {"t": parse_iso(p[0])}
        for k, v in zip(head[1:], p[1:]):
            r[k] = int(v)
        rows.append(r)
    return rows


def read_cfg(text):
    c = {}
    for ln in text.splitlines():
        ln = ln.split("#")[0].strip()
        if not ln:
            continue
        k, v = [x.strip() for x in ln.split("=", 1)]
        c[k] = int(v) if v.lstrip("-").isdigit() else v
    return c


def run(cfg_text, scen_text, link_text="", flash_in=None, fw=1, policy="s3", alerts=True, summary=False, cut=None):
    cfg = read_cfg(cfg_text)
    fl = Flash(flash_in)
    if flash_in is not None:
        # config sector in the image wins (written by the bench); the model keeps cfg (same values by construction)
        pass
    lg = Logger(cfg, fw, policy, alerts, summary, fl)
    fl.cut = cut
    rows = read_scenario(scen_text)
    link = Link(link_text)
    t0, t1 = rows[0]["t"], rows[-1]["t"]
    t = t0
    iv = lg.cfg["interval_min"] * 60
    if t % iv:
        t += iv - t % iv
    j = 0
    while t <= t1:
        while j + 1 < len(rows) and rows[j + 1]["t"] <= t:
            j += 1
        try:
            lg.wake(t, rows[j], link)
        except Cut:
            lg.reboot("brownout", t)
        iv = lg.cfg["interval_min"] * 60
        t = (t // iv + 1) * iv
    try:
        lg.button(t1 + 60)
    except Cut:
        lg.reboot("brownout", t1 + 60)
        lg.button(t1 + 60)
    return lg


def gw_lines(lg):
    out = []
    for r in sorted(lg.gw.values(), key=lambda r: (r["t"], r["seq"])):
        s = f"GW t={r['t']} seq={r['seq']} w={r['w']} temp={r['temp']} batt={r['batt']}"
        if r.get("hum") is not None:
            s += f" hum={r['hum']}"
        out.append(s)
    return out


def write_image(cfg, records, sent_upto, cur_sector=0, first_seq_sector=1, fill_to=None):
    """A v1 flash image as a v1 logger would leave it: records in slots from sector cur_sector-... ."""
    fl = Flash()
    s = cur_sector
    sseq = first_seq_sector
    slot = 1
    for i, r in enumerate(records):
        if slot >= SECTOR // SLOT or i == 0:
            if i:
                s = (s + 1) % LOG_SECTORS
                sseq += 1
            h = b"HVL1" + struct.pack("<I", sseq)
            fl.b[s * SECTOR:s * SECTOR + SLOT] = b"\xff" * SLOT
            fl.program(s * SECTOR, h + bytes([crc8(h)]), "header")
            slot = 1
        a = s * SECTOR + slot * SLOT
        body = rec_bytes(r, 1)
        fl.program(a, bytes([PENDING]), "pending")
        fl.program(a + 1, body + bytes([crc8(body)]), "data")
        fl.program(a, bytes([SENT if r["seq"] < sent_upto else COMMITTED]), "commit")
        slot += 1
    write_cfg(fl, cfg)
    return bytes(fl.b)


def write_cfg(fl, cfg):
    b = b"HVC1" + struct.pack("<IHiIHHc", 1, cfg["interval_min"], cfg["offset"], cfg["gpc_q16"],
                             cfg.get("alert_threshold", 150), cfg["hive_id"], cfg.get("board", "B").encode())
    fl.b[CFG_A * SECTOR:CFG_A * SECTOR + len(b) + 1] = b + bytes([crc8(b)])
