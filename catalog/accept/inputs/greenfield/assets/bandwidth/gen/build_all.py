#!/usr/bin/env python3
"""Build every bandwidth fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Needs Python 3.10+ and numpy (only for the month capture).

  python3 -I gen/build_all.py           captures for s1-s8, subscribers, bundles, notes, the BS table, truth
  python3 -I gen/build_all.py --month   + samples/captures/shrawan_2082.bwcap (31 days, 40 routers, about 1.4 GB,
                                        not committed) and its truth

Real material: the Bikram Sambat month lengths for BS 2080-2085 from the nepali-datetime project
(gen/bs/calendar_bs.csv, Apache-2.0, gen/bs/license.txt). Everything else (network, routers, subscribers, flows,
the ISP, its people) is generated or written for the card.

Every capture is built from known flows; a reference decoder (decode_capture) reads the capture back exactly as
the notes describe and the truth is computed from what it decodes, so the notes and the truth cannot drift apart.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random, struct
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C, G = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs", ROOT / "gen"
NPT = timezone(timedelta(hours=5, minutes=45))
U32 = 2 ** 32


def w(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)


# ------------------------------------------------------------------ Bikram Sambat
MONTHS = ["Baisakh", "Jestha", "Ashar", "Shrawan", "Bhadra", "Asoj", "Kartik", "Mangsir", "Poush", "Magh", "Falgun", "Chait"]


def bs_table():
    rows = list(csv.reader(open(G / "bs" / "calendar_bs.csv")))[1:]
    tab, d = {}, date(1918, 4, 13)
    for r in rows:
        y = int(r[0])
        lens = [int(x) for x in r[1:]]
        if 2080 <= y <= 2085:
            tab[y] = (d, lens)
        d += timedelta(days=sum(lens))
    return tab


BS = None


def bs_month_start(y, m):
    first, lens = BS[y]
    return first + timedelta(days=sum(lens[:m - 1])), lens[m - 1]


def ad_to_bs(d):
    for y in sorted(BS):
        first, lens = BS[y]
        off = (d - first).days
        if 0 <= off < sum(lens):
            m = 0
            while off >= lens[m]:
                off -= lens[m]; m += 1
            return y, m + 1, off + 1
    raise ValueError(d)


# ------------------------------------------------------------------ network
VILLAGES = ["Lukla", "Chaurikharka", "Cheplung", "Ghat", "Phakding", "Toktok", "Benkar", "Monjo", "Jorsalle", "Namche",
            "Syangboche", "Khumjung", "Khunde", "Kyangjuma", "Phortse Tenga", "Tengboche", "Deboche", "Pangboche",
            "Phortse", "Somare", "Dingboche", "Pheriche", "Thukla", "Lobuche", "Gorakshep", "Thame", "Thamo", "Mende",
            "Lawudo", "Kongde", "Surke", "Paiya", "Kharikhola", "Bupsa", "Nunthala", "Junbesi", "Salleri", "Phaplu",
            "Ringmo", "Taksindu"]
FIRST = ["Pasang", "Dawa", "Lhakpa", "Mingma", "Nima", "Pemba", "Tashi", "Ang", "Phurba", "Sonam", "Dorje", "Karma",
         "Chhiring", "Tenzing", "Ongchu", "Kami", "Phinjo", "Lakpa", "Fura", "Dolma"]
LAST = ["Sherpa", "Rai", "Tamang", "Sherpa", "Sherpa", "Gurung"]


def sites(n=40):
    return [{"site": i + 1, "name": VILLAGES[i], "exporter": f"172.16.0.{i + 11}", "firmware": "7.16" if i % 3 == 0 else "6.49",
             "boot_ms": None} for i in range(n)]


BACKBONE = {"site": 0, "name": "Lukla core", "exporter": "172.16.0.2", "firmware": "7.16"}


def subscribers(rng, site_list, per_site, bundles):
    subs = []
    for s in site_list:
        for k in range(per_site):
            ip = f"10.{s['site']}.{1 + k // 200}.{10 + k % 200}"
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}" if rng.random() < 0.85 else f"{s['name']} Guest House {k + 1}"
            b = rng.choices(list(bundles), weights=[5, 3, 1])[0]
            subs.append({"account": f"KN-{s['site']:02d}{k + 1:03d}", "name": name, "ip": ip, "site": s["site"], "bundle": b})
    return subs


BUNDLES = {"Ghar-20": (20, 1500_00, 90_00), "Basic-8": (8, 800_00, 110_00), "Lodge-100": (100, 6500_00, 60_00)}


# ------------------------------------------------------------------ flows
def ip2i(s):
    a, b, c, d = map(int, s.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def i2ip(i):
    return f"{i >> 24}.{(i >> 16) & 255}.{(i >> 8) & 255}.{i & 255}"


def make_flows(rng, subs, start_ms, end_ms, per_sub, local_share=0.03):
    flows = []
    outside = [ip2i(x) for x in ("142.250.193.110", "104.18.32.7", "151.101.1.69", "202.79.32.4", "27.34.68.10", "103.69.124.7")]
    span = end_ms - start_ms
    for s in subs:
        n = max(1, int(per_sub * (0.4 + rng.random() * 1.2)))
        for _ in range(n):
            # evening peak: mix of uniform and a bump around 20:00 NPT
            u = rng.random()
            t = start_ms + int(span * (rng.random() if u < 0.6 else min(0.999, max(0.0, rng.gauss(0.82, 0.08)))))
            dur = int(rng.expovariate(1 / 40000))
            last = min(end_ms - 1, t + dur)
            first = max(start_ms, last - dur)
            byts = int(min(4e9, rng.lognormvariate(11.5, 2.0)))
            pk = max(1, byts // 1100)
            down = rng.random() < 0.85
            if rng.random() < local_share:
                other = ip2i(rng.choice(subs)["ip"])
            else:
                other = rng.choice(outside)
            me = ip2i(s["ip"])
            src, dst = (other, me) if down else (me, other)
            flows.append({"src": src, "dst": dst, "bytes": byts, "pkts": pk, "first": first, "last": last,
                          "sport": 443 if down else rng.randrange(32768, 61000), "dport": rng.randrange(32768, 61000) if down else 443,
                          "proto": 6, "site": s["site"]})
    return flows


# ------------------------------------------------------------------ NetFlow v9 / IPFIX encoding
TPL_A = [(8, 4), (12, 4), (1, 4), (2, 4), (22, 4), (21, 4), (7, 2), (11, 2), (4, 1)]                         # 29 bytes
TPL_B = [(21, 4), (22, 4), (1, 8), (2, 8), (8, 4), (225, 4), (12, 4), (61, 1), (4, 1), (7, 2), (11, 2)]     # 42 bytes
IPFIX_TPL = [(8, 4, 0), (12, 4, 0), (1, 8, 0), (2, 8, 0), (152, 8, 0), (153, 8, 0), (7, 2, 0), (11, 2, 0), (4, 1, 0),
             (82, 65535, 0), (1, 4, 14988)]
IPFIX_OPT = (257, [(149, 4, 0)], [(34, 4, 0), (36, 2, 0)])   # options: scope observationDomainId; samplingInterval-ish, timeout


def v9_record(f, tpl, boot_ms):
    out = b""
    for fid, ln in tpl:
        if fid == 8: v = f["src"]
        elif fid == 12: v = f["dst"]
        elif fid == 1: v = f["bytes"]
        elif fid == 2: v = f["pkts"]
        elif fid == 22: v = (f["first"] - boot_ms) % U32
        elif fid == 21: v = (f["last"] - boot_ms) % U32
        elif fid == 7: v = f["sport"]
        elif fid == 11: v = f["dport"]
        elif fid == 4: v = f["proto"]
        elif fid == 225: v = ip2i("103.10.28.%d" % (f["site"] % 250 + 1)) if (f["src"] >> 24) == 10 else f["src"]
        elif fid == 61: v = 0 if (f["dst"] >> 24) == 10 else 1
        out += v.to_bytes(ln, "big")
    return out


def v9_template_flowset(tid, tpl):
    body = struct.pack(">HH", tid, len(tpl)) + b"".join(struct.pack(">HH", a, b) for a, b in tpl)
    return struct.pack(">HH", 0, 4 + len(body)) + body


def pad4(b):
    return b + b"\x00" * (-len(b) % 4)


def v9_stream(flows, exporter_cfg, source_id=0, per_dgram=None, tpl_every=20, start_without_template=0):
    """returns list of (export_ms, payload, meta). exporter_cfg: list of phases (from_ms, boot_ms, tpl) in time order."""
    flows = sorted(flows, key=lambda f: (f["export"], f["last"], f["src"], f["dst"], f["bytes"]))
    out, seq, k, phase_idx = [], 0, 0, None
    i = 0
    while i < len(flows):
        f0 = flows[i]
        ph = max(j for j, p in enumerate(exporter_cfg) if p[0] <= f0["export"])
        if ph != phase_idx:
            phase_idx, seq, k = ph, 0, 0
        _, boot, tpl = exporter_cfg[ph]
        tid = 256
        rl = sum(l for _, l in tpl)
        cap = per_dgram or (1380 // rl)
        batch = []
        while i < len(flows) and len(batch) < cap:
            f = flows[i]
            ph2 = max(j for j, p in enumerate(exporter_cfg) if p[0] <= f["export"])
            if ph2 != ph:
                break
            if batch and f["export"] - batch[0]["export"] > 5000:
                break
            batch.append(f); i += 1
        export_ms = (max(f["export"] for f in batch) // 1000 + 1) * 1000
        sets = b""
        with_tpl = (k % tpl_every == 0) and not (k == 0 and start_without_template and ph == 0)
        if k == 0 and start_without_template and ph == 0:
            with_tpl = False
        if with_tpl:
            sets += v9_template_flowset(tid, tpl)
        data = pad4(b"".join(v9_record(f, tpl, boot) for f in batch))
        sets += struct.pack(">HH", tid, 4 + len(data)) + data
        count = len(batch) + (1 if with_tpl else 0)
        hdr = struct.pack(">HHIIII", 9, count, (export_ms - boot) % U32, export_ms // 1000, seq, source_id)
        out.append((export_ms, hdr + sets, {"flows": batch, "template": with_tpl, "seq": seq}))
        seq += 1; k += 1
    return out


def ipfix_stream(flows, obs_domain, iface, tpl_every=20):
    flows = sorted(flows, key=lambda f: (f["export"], f["last"], f["src"], f["dst"], f["bytes"]))
    out, seq, k, i = [], 0, 0, 0
    while i < len(flows):
        batch = []
        while i < len(flows) and len(batch) < 24:
            if batch and flows[i]["export"] - batch[0]["export"] > 5000:
                break
            batch.append(flows[i]); i += 1
        export_ms = (max(f["export"] for f in batch) // 1000 + 1) * 1000
        sets = b""
        if k % tpl_every == 0:
            body = struct.pack(">HH", 256, len(IPFIX_TPL))
            for ie, ln, pen in IPFIX_TPL:
                if pen:
                    body += struct.pack(">HHI", ie | 0x8000, ln, pen)
                else:
                    body += struct.pack(">HH", ie, ln)
            sets += struct.pack(">HH", 2, 4 + len(body)) + body
            tid, scope, fields = IPFIX_OPT
            ob = struct.pack(">HHH", tid, len(scope) + len(fields), len(scope))
            for ie, ln, _ in scope + fields:
                ob += struct.pack(">HH", ie, ln)
            sets += struct.pack(">HH", 3, 4 + len(ob)) + ob
            orec = struct.pack(">IIH", obs_domain, 1, 60)
            sets += struct.pack(">HH", 257, 4 + len(orec)) + orec
        data = b""
        for f in batch:
            nm = iface.encode()
            data += (struct.pack(">II", f["src"], f["dst"]) + f["bytes"].to_bytes(8, "big") + f["pkts"].to_bytes(8, "big")
                     + f["first"].to_bytes(8, "big") + f["last"].to_bytes(8, "big") + struct.pack(">HHB", f["sport"], f["dport"], f["proto"])
                     + (bytes([len(nm)]) if len(nm) < 255 else b"\xff" + struct.pack(">H", len(nm))) + nm
                     + struct.pack(">I", f["site"]))
        sets += struct.pack(">HH", 256, 4 + len(data)) + data
        msg = struct.pack(">HHIII", 10, 16 + len(sets), export_ms // 1000, seq, obs_domain) + sets
        out.append((export_ms, msg, {"flows": batch, "template": k % tpl_every == 0, "seq": seq}))
        seq += len(batch); k += 1
    return out


def monotonic(items):
    """receive times per exporter keep the order the exporter sent in (UDP on one backhaul link does not reorder)."""
    last, out = {}, []
    for it in items:
        ns = max(it[0], last.get(it[1], -1) + 1000)
        last[it[1]] = ns
        out.append((ns,) + tuple(it[1:]))
    return out


def capture(dgrams):
    """dgrams: list of (recv_ns, exporter_ip, payload) in file order."""
    out = bytearray(b"BWCP") + struct.pack(">HH", 1, 0)
    for ns, ip, pl in dgrams:
        out += struct.pack(">QIHH", ns, ip2i(ip), 2055, len(pl)) + pl
    return bytes(out)


# ------------------------------------------------------------------ reference decoder (the notes, in code)
def decode_capture(data):
    assert data[:4] == b"BWCP"
    pos = 8
    tpls, last_seq, stats, recs = {}, {}, {"no_template": 0, "lost": {}, "datagrams": 0}, []
    while pos < len(data):
        ns, ipn, port, ln = struct.unpack_from(">QIHH", data, pos)
        pos += 16
        pl = data[pos:pos + ln]; pos += ln
        stats["datagrams"] += 1
        exp = i2ip(ipn)
        ver = struct.unpack_from(">H", pl, 0)[0]
        if ver == 9:
            _, cnt, up, secs, seq, sid = struct.unpack_from(">HHIIII", pl, 0)
            key = (exp, 9, sid)
            p = 20
            nrec = 0
            while p + 4 <= len(pl):
                fsid, fl = struct.unpack_from(">HH", pl, p)
                body = pl[p + 4:p + fl]
                if fsid == 0:
                    q = 0
                    while q + 4 <= len(body):
                        tid, fc = struct.unpack_from(">HH", body, q); q += 4
                        fields = [struct.unpack_from(">HH", body, q + 4 * j) for j in range(fc)]
                        q += 4 * fc
                        tpls[(key, tid)] = ("v9", fields)
                elif fsid >= 256:
                    t = tpls.get((key, fsid))
                    if t is None:
                        stats.setdefault("no_template_flowsets", 0)
                        stats["no_template_flowsets"] += 1
                    else:
                        fields = t[1]
                        rl = sum(l for _, l in fields)
                        q = 0
                        while q + rl <= len(body):
                            vals = {}
                            for fid, l in fields:
                                vals[fid] = int.from_bytes(body[q:q + l], "big"); q += l
                            end = secs * 1000 - ((up - vals[21]) % U32)
                            recs.append({"exporter": exp, "src": vals[8], "dst": vals[12], "bytes": vals[1], "end": end})
                            nrec += 1
                p += fl
            prev = last_seq.get(key)
            if prev is not None and seq > prev[0] + 1 and up >= prev[1]:
                stats["lost"][exp] = stats["lost"].get(exp, 0) + seq - prev[0] - 1
            last_seq[key] = (seq, up)
        elif ver == 10:
            _, mlen, secs, seq, dom = struct.unpack_from(">HHIII", pl, 0)
            key = (exp, 10, dom)
            p = 16
            nrec = 0
            while p + 4 <= mlen:
                sid, sl = struct.unpack_from(">HH", pl, p)
                body = pl[p + 4:p + sl]
                if sid == 2:
                    q = 0
                    while q + 4 <= len(body):
                        tid, fc = struct.unpack_from(">HH", body, q); q += 4
                        fields = []
                        for _ in range(fc):
                            ie, l = struct.unpack_from(">HH", body, q); q += 4
                            pen = 0
                            if ie & 0x8000:
                                pen = struct.unpack_from(">I", body, q)[0]; q += 4; ie &= 0x7FFF
                            fields.append((ie, l, pen))
                        tpls[(key, tid)] = ("ipfix", fields)
                elif sid == 3:
                    tid = struct.unpack_from(">H", body, 0)[0]
                    tpls[(key, tid)] = ("options", None)
                elif sid >= 256:
                    t = tpls.get((key, sid))
                    if t is not None and t[0] == "ipfix":
                        q = 0
                        while q < len(body):
                            vals = {}
                            for ie, l, pen in t[1]:
                                if l == 65535:
                                    l = body[q]; q += 1
                                    if l == 255:
                                        l = struct.unpack_from(">H", body, q)[0]; q += 2
                                vals[(ie, pen)] = body[q:q + l]; q += l
                            g = lambda ie: int.from_bytes(vals[(ie, 0)], "big")
                            recs.append({"exporter": exp, "src": g(8), "dst": g(12), "bytes": g(1), "end": g(153)})
                            nrec += 1
                p += sl
            prev = last_seq.get(key)
            if prev is not None and seq > prev[0]:
                stats["lost"][exp] = stats["lost"].get(exp, 0) + seq - prev[0]
            last_seq[key] = (seq + nrec, 0)
    return recs, stats


# ------------------------------------------------------------------ usage and bills (the notes, in code)
def local_ip(i):
    return (i >> 24) == 10


def attribute(recs, subs):
    """yields (account, end_ms, bytes) for billable flows."""
    by_ip = {ip2i(s["ip"]): s for s in subs}
    site_exp = {}
    for s in subs:
        site_exp[s["account"]] = s["exporter"]
    out = []
    for r in recs:
        if local_ip(r["src"]) and local_ip(r["dst"]):
            continue
        for ip in (r["src"], r["dst"]):
            s = by_ip.get(ip)
            if s and s["exporter"] == r["exporter"]:
                out.append((s["account"], r["end"], r["bytes"]))
    return out


def npt(ms):
    return datetime.fromtimestamp(ms / 1000, NPT)


def night(ms):
    h = npt(ms)
    return h.hour >= 23 or h.hour < 6


def daily(att):
    tot = {}
    for acc, end, b in att:
        d = npt(end).date().isoformat()
        k = (acc, d)
        t = tot.setdefault(k, [0, 0])
        t[1 if night(end) else 0] += b
    return tot


def daily_csv(tot):
    rows = ["account,date,day_bytes,night_bytes"]
    for (acc, d), (dy, nt) in sorted(tot.items()):
        rows.append(f"{acc},{d},{dy},{nt}")
    return "\n".join(rows) + "\n"


def bills(att, subs, y, m, rollover_from=None):
    start, ndays = bs_month_start(y, m)
    lo = int(datetime(start.year, start.month, start.day, tzinfo=NPT).timestamp() * 1000)
    hi = lo + ndays * 86400000
    use = {}
    for acc, end, b in att:
        if lo <= end < hi:
            u = use.setdefault(acc, [0, 0])
            u[1 if night(end) else 0] += b
    out = {}
    for s in subs:
        sy, sm, sd = s["start_bs"]
        if (sy, sm) > (y, m):
            continue
        active = ndays if (sy, sm) < (y, m) else ndays - sd + 1
        quota_gb, fee, rate = BUNDLES[s["bundle"]]
        quota = quota_gb * 10 ** 9
        roll = 0
        if rollover_from is not None and s["account"] in rollover_from:
            prev = rollover_from[s["account"]]
            roll = min(quota // 2, max(0, prev["base_quota"] - prev["day_bytes"]))
        dy, nt = use.get(s["account"], [0, 0])
        over = max(0, dy - quota - roll)
        fee_p = fee * active // ndays
        over_p = -(-over * rate // 10 ** 9)
        out[s["account"]] = {"bs_month": f"{y}-{m:02d}", "active_days": active, "day_bytes": dy, "night_bytes": nt,
                             "quota_bytes": quota + roll, "base_quota": quota, "overage_bytes": over,
                             "fee_paisa": fee_p, "overage_paisa": over_p, "total_paisa": fee_p + over_p}
    return out


def npr(p):
    return f"{p // 100}.{p % 100:02d}"


def bills_csv(b):
    rows = ["account,bs_month,active_days,day_bytes,night_bytes,quota_bytes,overage_bytes,fee_npr,overage_npr,total_npr"]
    for acc, v in sorted(b.items()):
        rows.append(f"{acc},{v['bs_month']},{v['active_days']},{v['day_bytes']},{v['night_bytes']},{v['quota_bytes']},"
                    f"{v['overage_bytes']},{npr(v['fee_paisa'])},{npr(v['overage_paisa'])},{npr(v['total_paisa'])}")
    return "\n".join(rows) + "\n"


def lakh(p):
    rupees, paisa = divmod(p, 100)
    s = str(rupees)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{s}.{paisa:02d}"


# ------------------------------------------------------------------ helpers to build captures
def export_csv(bills_, names, y, m):
    st, n = bs_month_start(y, m)
    day = f"{y}/{m:02d}/{n:02d}"
    rows = ["miti;khata;naam;rakam"] + [f"{day};{acc};{names[acc]};{lakh(v['total_paisa'])}" for acc, v in sorted(bills_.items())]
    rows.append(f"{day};JAMMA;Jamma;{lakh(sum(v['total_paisa'] for v in bills_.values()))}")
    return "\n".join(rows) + "\n"


def ms_of(y, mo, d, hh=0, mi=0):
    return int(datetime(y, mo, d, hh, mi, tzinfo=NPT).timestamp() * 1000)


def build_v9_capture(rng, site_list, subs, flows, start_ms, lose=(), reboot=None, backbone=False, wrap_site=None,
                     late_start_sites=(), shuffle_seed=None):
    """returns capture bytes and the list of datagrams with their metadata."""
    streams = []
    for s in site_list:
        fl = [dict(f) for f in flows if f["site"] == s["site"]]
        for f in fl:
            f["export"] = f["last"] + rng.randrange(1000, 30000)
        boot = start_ms - rng.randrange(3, 40) * 86400000
        if wrap_site == s["site"]:
            boot = start_ms + 6 * 3600000 - U32           # uptime passes 2^32 ms six hours into the capture
        tpl = TPL_B if s["firmware"] == "7.16" else TPL_A
        phases = [(start_ms - 10 ** 9, boot, tpl)]
        if reboot and reboot[0] == s["site"]:
            phases.append((reboot[1], reboot[1] - 45000, TPL_B))
            fl = [f for f in fl if not (f["last"] < reboot[1] <= f["export"]) and not (reboot[1] - 45000 <= f["last"] < reboot[1])]
        dg = v9_stream(fl, phases, start_without_template=s["site"] in late_start_sites)
        streams.append((s, dg))
    if backbone:
        fl = [dict(f) for f in flows if rng.random() < 0.35]
        for f in fl:
            f["export"] = f["last"] + rng.randrange(1000, 30000)
        dg = v9_stream(fl, [(start_ms - 10 ** 9, start_ms - 9 * 86400000, TPL_B)])
        streams.append((BACKBONE, dg))
    allg = []
    for s, dg in streams:
        for j, (ems, pl, meta) in enumerate(dg):
            if (s["exporter"], j) in lose:
                continue
            allg.append((ems * 10 ** 6 + rng.randrange(0, 900) * 10 ** 6 + rng.randrange(10 ** 6), s["exporter"], pl, meta))
    allg = monotonic(allg)
    allg.sort(key=lambda x: (x[0], x[1]))
    if shuffle_seed is not None:
        # a different interleaving: per exporter order kept, exporters merged in random order
        r2 = random.Random(shuffle_seed)
        per = {}
        for g in allg:
            per.setdefault(g[1], []).append(g)
        keys = sorted(per)
        idx = {k: 0 for k in keys}
        merged = []
        while keys:
            k = r2.choice(keys)
            merged.append(per[k][idx[k]]); idx[k] += 1
            if idx[k] == len(per[k]):
                keys.remove(k)
        allg = merged
    return capture([(g[0], g[1], g[2]) for g in allg]), allg


NOTES_V9 = """# Collector notes (Pemba, July 2025)

Routers: MikroTik "Traffic Flow", NetFlow v9 to UDP 2055 on the collector (one router per village site).
Capture files (*.bwcap, written by flowcap on the collector, to replay what the routers sent):
  "BWCP", u16 version 1, u16 0, then per datagram: u64 receive time (Unix ns), u32 exporter IPv4, u16 exporter
  port, u16 payload length, payload. Big-endian.

NetFlow v9 (RFC 3954): header u16 version 9, u16 count, u32 sysUptime (ms), u32 unix_secs, u32 sequence,
u32 source id; then flowsets: id 0 = templates (template id, field count, (type, length) pairs), id >= 256 = data
records of that template, padded to 4 bytes.
- Templates belong to (exporter address, source id, template id). A newer template replaces the older one.
- Records of a template we have not seen yet cannot be read: drop the flowset and count it ("no template").
- A record's end time: unix_secs * 1000 - ((sysUptime - LAST_SWITCHED) mod 2^32) milliseconds.
- Fields we use: 8 IPV4_SRC_ADDR, 12 IPV4_DST_ADDR, 1 IN_BYTES (4 or 8 bytes), 21 LAST_SWITCHED. Skip the others by
  their length.
- Lost datagrams per exporter: a sequence number more than one above the previous one from the same (exporter,
  source id) adds the gap; a sequence that goes back or a sysUptime that goes back is a restart, not a loss.

First report: for every address in 10.0.0.0/8, the bytes of the flows where it is the source or the destination.
"""

NOTES_BILLING = """# Subscribers, bundles and usage (Pemba, July 2025)

subscribers.csv: account, name, ip, site, bundle, start_bs (BS date yyyy-mm-dd the connection started).
sites.csv: site, name, exporter (the village router's address).
bundles.csv: bundle, day_quota_gb, monthly_fee_npr, overage_npr_per_gb.

Counting
- A flow counts for a subscriber when the subscriber's IP is its source or destination AND the flow was exported by
  the router of the subscriber's own site (the Lukla core router also exports flows; never count those).
- Traffic between two of our own addresses (both in 10.0.0.0/8) is free: count it for nobody.
- Time is Nepal time (UTC+05:45). A flow belongs to the date and time of its end.
- Night window 23:00-06:00 (end time >= 23:00 or < 06:00) is free; the rest is day usage. GB = 10^9 bytes.

Daily report: per account and date: day bytes, night bytes (accounts with no traffic that day are left out).
"""

NOTES_BS = """# Billing months (Pemba, August 2025)

The cooperative bills by Bikram Sambat months, from Nepal-time midnight of the 1st to the end of the last day.
Month lengths change every year (29-32 days) and cannot be computed: use the table bs_months_2080_2085.csv (from
the nepali-datetime project, Apache-2.0); BS 2082-01-01 is 14 April 2025. Refuse any date outside BS 2080-2085
with a clear message (do not guess).

Bill per account and BS month:
- active days: the whole month, or from start_bs to the month's end when the connection started in that month;
- fee = monthly fee x active days / days in that month, rounded down to the paisa;
- day usage above the quota: overage = ceil(overage bytes x rate per GB / 10^9) paisa;
- rollover (board decision, Ashar 2082): unused day quota of the previous month carries over, at most half a
  quota: quota this month = quota + min(quota / 2, max(0, last month's quota - last month's day usage)), when the
  account had a bill last month (last month's own rollover does not carry again);
- columns: account, bs_month (yyyy-mm), active_days, day_bytes, night_bytes, quota_bytes, overage_bytes, fee_npr,
  overage_npr, total_npr.
"""

POWER_NOTE = """From: Ang (Namche site), 2 Bhadra 2082
The collector in Namche died twice yesterday in the load-shedding. After the restart Pemba replayed the morning's
capture to fill the gap and three lodges were billed twice for the same morning. The collector must survive being
killed at any moment and a replay of data it already has must not count again.
"""

IPFIX_NOTE = """# IPFIX on the upgraded routers (Pemba, Bhadra 2082)

Twelve routers got RouterOS 7.16 with IPFIX export (version 10, RFC 7011). The others stay on NetFlow v9 for now and
must keep billing exactly as before.
- Header: u16 version 10, u16 message length, u32 export time, u32 sequence (data records sent before this message),
  u32 observation domain. Sets: 2 = templates, 3 = options templates, >= 256 = data.
- Templates belong to (exporter address, observation domain, template id).
- Fields with the enterprise bit (0x8000) carry a 4-byte enterprise number after the length (MikroTik 14988).
- Length 65535 = variable length: one byte, or 255 followed by a u16.
- End time: flowEndMilliseconds (153), absolute Unix milliseconds. Bytes: octetDeltaCount (1). Addresses 8 and 12.
- Options records (the routers send sampling/timeout options) are not flows: read past them.
- Lost records: the sequence counts data records, so a gap is sequence - (previous sequence + records in the
  previous message).
"""

ROLLOVER_REMOVE = """Board minutes, 1 Asoj 2082 (cooperative office, Namche)
Item 3: the quota rollover started in Ashar is stopped from Bhadra bills on. Lodges saved up quota for the trekking
season and then overloaded the backhaul in Asoj, and the treasurer cannot reconcile bills that depend on last month.
Bills are again quota + overage only; remove rollover from the billing program and from the bill columns' meaning.
"""

LODGE_NOTE = """# Lodge accounts (Pemba, Asoj 2082)

Lodges have many guest devices: an account can now own address ranges. accounts.csv replaces subscribers.csv:
account, name, site, bundle, start_bs, ranges (CIDR list separated by ;). A single address is a /32.
When ranges overlap, the most specific (longest prefix) wins: a /29 inside a lodge's /24 belongs to its own account.
All other rules stay. subscribers.csv files are still read (each subscriber is one /32 account).
"""

EXPORT_NOTE = """# Export for the accountant (Pemba, Mangsir 2082)

The cooperative's accountant (in Salleri) imports one line per bill: BS date of the month's last day as yyyy/mm/dd,
account, account name, total in NPR written the Nepali way: lakh grouping (12,34,567.50) and two decimals.
Semicolon separated, UTF-8, header: miti;khata;naam;rakam
Bills in account order, then one last line with khata JAMMA, naam Jamma and the sum of all the month's bills.
"""


def main():
    global BS
    month = "--month" in sys.argv
    BS = bs_table()
    if T.exists():
        for old in T.iterdir():
            old.unlink()
    T.mkdir(parents=True, exist_ok=True)
    truth = {}
    w("data/bs_months_2080_2085.csv", "year," + ",".join(MONTHS) + "\n" + "".join(
        f"{y}," + ",".join(str(x) for x in BS[y][1]) + "\n" for y in sorted(BS)))
    sel = ["2080-01", "2080-12", "2081-12", "2082-01", "2082-03", "2082-04", "2082-05", "2083-09", "2084-12", "2085-12"]
    rows = ["bs_month,first_day,last_day,days"]
    for sm in sel:
        y, m = map(int, sm.split("-"))
        st, n = bs_month_start(y, m)
        rows.append(f"{sm},{st.isoformat()},{(st + timedelta(days=n - 1)).isoformat()},{n}")
    w("bs_months.csv", "\n".join(rows) + "\n", T)
    truth["bs"] = {"months": sel, "first_2080": BS[2080][0].isoformat(),
                   "last_2085": (BS[2085][0] + timedelta(days=sum(BS[2085][1]) - 1)).isoformat()}
    w("data/bundles.csv", "bundle,day_quota_gb,monthly_fee_npr,overage_npr_per_gb\n" + "".join(
        f"{b},{q},{npr(f)},{npr(r)}\n" for b, (q, f, r) in BUNDLES.items()))
    for name, text in (("notes/collector.md", NOTES_V9), ("notes/billing.md", NOTES_BILLING), ("notes/bs_billing.md", NOTES_BS),
                       ("notes/namche_2082-05-02.txt", POWER_NOTE), ("notes/ipfix.md", IPFIX_NOTE),
                       ("notes/board_2082-06-01.txt", ROLLOVER_REMOVE), ("notes/lodge_accounts.md", LODGE_NOTE),
                       ("notes/accounting_export.md", EXPORT_NOTE)):
        w(name, text)
    rng = random.Random(2082)
    all_sites = sites()
    w("data/sites.csv", "site,name,exporter\n" + "".join(f"{s['site']},{s['name']},{s['exporter']}\n" for s in all_sites))
    subs = subscribers(rng, all_sites, 15, BUNDLES)
    for s in subs:
        s["exporter"] = all_sites[s["site"] - 1]["exporter"]
        s["start_bs"] = (2081, rng.randint(1, 12), rng.randint(1, 28)) if rng.random() < 0.9 else (2082, 4, rng.randint(2, 28))
    w("data/subscribers.csv", "account,name,ip,site,bundle,start_bs\n" + "".join(
        f"{s['account']},{s['name']},{s['ip']},{s['site']},{s['bundle']},{s['start_bs'][0]}-{s['start_bs'][1]:02d}-{s['start_bs'][2]:02d}\n" for s in subs))
    # ---- s1/s2: three sites, 12 hours across NPT midnight, one exporter starts without a template
    three = all_sites[9:12]                      # Namche, Syangboche, Khumjung
    s3subs = [s for s in subs if s["site"] in (10, 11, 12)]
    a, b = ms_of(2025, 7, 20, 20, 0), ms_of(2025, 7, 21, 8, 0)
    fl = make_flows(rng, s3subs, a, b, 40, local_share=0.0)
    cap, dg = build_v9_capture(rng, three, s3subs, fl, a, late_start_sites=(11,))
    w("captures/namche_2025-07-20.bwcap", cap)
    recs, st = decode_capture(cap)
    per_ip = {}
    for r in recs:
        for ip in (r["src"], r["dst"]):
            if local_ip(ip):
                per_ip[ip] = per_ip.get(ip, 0) + r["bytes"]
    w("ip_totals_namche.csv", "ip,bytes\n" + "".join(f"{i2ip(i)},{v}\n" for i, v in sorted(per_ip.items())), T)
    att1 = attribute(recs, s3subs)
    w("daily_namche.csv", daily_csv(daily(att1)), T)
    truth["s1"] = {"datagrams": st["datagrams"], "no_template_flowsets": st.get("no_template_flowsets", 0), "records": len(recs),
                   "flows_generated": len(fl)}
    assert truth["s1"]["no_template_flowsets"] >= 1
    # ---- s3: 40 sites + Lukla core, a full NPT day, reboot with a firmware change, uptime wrap, losses
    d0, d1 = ms_of(2025, 7, 22), ms_of(2025, 7, 23)
    fl = make_flows(rng, subs, d0, d1, 25, local_share=0.03)
    lose = {(all_sites[k]["exporter"], j) for k, j in ((4, 7), (4, 8), (17, 30), (25, 3), (33, 41))}
    reboot = (14, ms_of(2025, 7, 22, 13, 0))
    cap3, dg3 = build_v9_capture(rng, all_sites, subs, fl, d0, lose=lose, reboot=reboot, backbone=True, wrap_site=22)
    # the shuffled variant: same datagrams, other interleaving
    per = {}
    for g in dg3:
        per.setdefault(g[1], []).append(g)
    r2 = random.Random(7)
    keys = sorted(per); idx = {k: 0 for k in keys}; merged = []
    while keys:
        k = r2.choice(keys); merged.append(per[k][idx[k]]); idx[k] += 1
        if idx[k] == len(per[k]):
            keys.remove(k)
    cap3s = capture([(g[0], g[1], g[2]) for g in merged])
    w("captures/khumbu_2025-07-22.bwcap", cap3)
    w("captures/khumbu_2025-07-22_shuffled.bwcap", cap3s)
    recs3, st3 = decode_capture(cap3)
    recs3s, st3s = decode_capture(cap3s)
    att3 = attribute(recs3, subs)
    assert sorted(att3) == sorted(attribute(recs3s, subs))
    d3 = daily(att3)
    w("daily_khumbu_2025-07-22.csv", daily_csv(d3), T)
    w("lost_khumbu_2025-07-22.csv", "exporter,lost\n" + "".join(f"{k},{v}\n" for k, v in sorted(st3["lost"].items())), T)
    assert st3["lost"] == st3s["lost"]
    # the traps, quantified
    naive_scope = None
    bb = sum(1 for r in recs3 if r["exporter"] == BACKBONE["exporter"])
    truth["s3"] = {"datagrams": st3["datagrams"], "records": len(recs3), "backbone_records": bb, "lost": st3["lost"],
                   "reboot_site": all_sites[reboot[0] - 1]["name"], "wrap_site": all_sites[21]["name"],
                   "accounts": len({k[0] for k in d3})}
    # ---- s4/s5/s7/s10: three sites across Ashar end, all of Shrawan, Bhadra start (BS 2082)
    sh0, shn = bs_month_start(2082, 4)
    a = ms_of(sh0.year, sh0.month, sh0.day) - 2 * 86400000
    b = ms_of(sh0.year, sh0.month, sh0.day) + (shn + 2) * 86400000
    fl4 = make_flows(rng, s3subs, a, b, 33 * 14, local_share=0.02)
    # a few big users so overage happens; one flow ends exactly on the month boundary (NPT midnight)
    heavy = [s for s in s3subs if s["bundle"] == "Basic-8"][:3]
    for k, s in enumerate(heavy):
        for j in range(40):
            t = a + 2 * 86400000 + (j * 7 + k) * 3600000 * 17 % (shn * 86400000)
            fl4.append({"src": ip2i("104.18.32.7"), "dst": ip2i(s["ip"]), "bytes": 310_000_000 + j * 1_000_003, "pkts": 280000,
                        "first": t - 60000, "last": t, "sport": 443, "dport": 50000 + j, "proto": 6, "site": s["site"]})
    edge = ms_of(sh0.year, sh0.month, sh0.day)
    for k, s in enumerate(s3subs[:4]):
        for off in (-1, 0, 23 * 3600000 - 1, 23 * 3600000):
            fl4.append({"src": ip2i("151.101.1.69"), "dst": ip2i(s["ip"]), "bytes": 5_000_000 + k, "pkts": 4000,
                        "first": edge + off - 5000, "last": edge + off, "sport": 443, "dport": 40000 + k, "proto": 6, "site": s["site"]})
    cap4, _ = build_v9_capture(rng, three, s3subs, fl4, a)
    w("captures/namche_shrawan_2082.bwcap", cap4)
    recs4, st4 = decode_capture(cap4)
    att4 = attribute(recs4, s3subs)
    b_ashar = bills(att4, subs, 2082, 3)
    b_shrawan_roll = bills(att4, subs, 2082, 4, rollover_from=b_ashar)
    b_shrawan = bills(att4, subs, 2082, 4)
    b_bhadra = bills(att4, subs, 2082, 5)
    w("bills_2082-04_rollover.csv", bills_csv(b_shrawan_roll), T)
    w("bills_2082-04.csv", bills_csv(b_shrawan), T)
    w("bills_2082-03.csv", bills_csv(b_ashar), T)
    w("bills_2082-05.csv", bills_csv(b_bhadra), T)
    # s4 with rollover on: Bhadra carries Shrawan's unused quota (s7 removes rollover; then the plain bill is right)
    w("bills_2082-05_rollover.csv", bills_csv(bills(att4, subs, 2082, 5, rollover_from=b_shrawan)), T)
    diff = [k for k in b_shrawan if b_shrawan[k]["total_paisa"] != b_shrawan_roll[k]["total_paisa"]]
    over = [k for k in b_shrawan if b_shrawan[k]["overage_paisa"] > 0]
    prorated = [k for k in b_shrawan if b_shrawan[k]["active_days"] < shn]
    assert diff and over and prorated, (diff, over, prorated)
    truth["s4"] = {"shrawan_start": sh0.isoformat(), "shrawan_days": shn, "rollover_changes": sorted(diff),
                   "overage_accounts": sorted(over), "prorated_accounts": sorted(prorated), "accounts": len(b_shrawan)}
    # s10 accounting export of Shrawan (no rollover)
    w("export_2082-04.csv", export_csv(b_shrawan, {s["account"]: s["name"] for s in subs}, 2082, 4), T)
    # a lodge total big enough for lakh grouping: the accounts' sum line is checked separately
    grand = sum(v["total_paisa"] for v in b_shrawan.values())
    truth["s10"] = {"grand_total": lakh(grand), "grand_paisa": grand}
    # ---- s6: IPFIX on 12 sites, v9 on 28, a day in Bhadra
    e0, e1 = ms_of(2025, 8, 20), ms_of(2025, 8, 21)
    ipfix_sites = [s for s in all_sites if s["site"] % 10 in (1, 4, 7)][:12]
    v9_sites = [s for s in all_sites if s not in ipfix_sites]
    fl6 = make_flows(rng, subs, e0, e1, 20, local_share=0.03)
    for f in fl6:
        f["export"] = f["last"] + rng.randrange(1000, 30000)
    g6 = []
    capv9, dgv9 = build_v9_capture(rng, v9_sites, subs, fl6, e0)
    for g in dgv9:
        g6.append((g[0], g[1], g[2]))
    for k, s in enumerate(ipfix_sites):
        sf = [f for f in fl6 if f["site"] == s["site"]]
        st_ = ipfix_stream(sf, obs_domain=1 if k % 2 else 0, iface="ether1-backhaul" if k % 3 else "sfp-sfpplus1-" + "x" * 300)
        for j, (ems, pl, meta) in enumerate(st_):
            if k == 5 and j in (10, 11):
                continue                                    # two lost messages
            g6.append((ems * 10 ** 6 + rng.randrange(10 ** 8), s["exporter"], pl))
    g6 = monotonic(g6)
    g6.sort(key=lambda x: (x[0], x[1]))
    cap6 = capture(g6)
    w("captures/khumbu_2025-08-20_ipfix.bwcap", cap6)
    recs6, st6 = decode_capture(cap6)
    att6 = attribute(recs6, subs)
    w("daily_khumbu_2025-08-20.csv", daily_csv(daily(att6)), T)
    w("lost_khumbu_2025-08-20.csv", "exporter,lost\n" + "".join(f"{k},{v}\n" for k, v in sorted(st6["lost"].items())), T)
    truth["s6"] = {"ipfix_sites": [s["name"] for s in ipfix_sites], "lost": st6["lost"], "records": len(recs6)}
    # ---- s8: lodge accounts (ranges) on the s3 day
    def in_cidr(ipi, cidr):
        net, ln = cidr.split("/")
        ln = int(ln)
        return (ipi >> (32 - ln)) == (ip2i(net) >> (32 - ln)) if ln else True
    lodge_specs = [(10, "Namche Lodge Nyima Tsho", "10.10.1.8/30", None), (10, "Namche Guest House Lekpa", "10.10.1.20/30", None),
                   (12, "Khumjung Lodge Tashi Gang", "10.12.1.16/29", "10.12.1.20/30"), (16, "Tengboche Trekkers Rest", "10.16.1.8/29", None)]
    accounts = []
    for k, (site, name, cidr, hole) in enumerate(lodge_specs):
        accounts.append({"account": f"LG-{k + 1:03d}", "name": name, "site": site, "bundle": "Lodge-100", "start_bs": (2081, 9, 1),
                         "ranges": [cidr], "exporter": all_sites[site - 1]["exporter"]})
        if hole:
            accounts.append({"account": f"LG-{k + 1:03d}B", "name": name + " staff", "site": site, "bundle": "Ghar-20",
                             "start_bs": (2082, 1, 1), "ranges": [hole], "exporter": all_sites[site - 1]["exporter"]})
    lodge_ranges = [r for a in accounts for r in a["ranges"]]
    for s in subs:
        if any(in_cidr(ip2i(s["ip"]), r) for r in lodge_ranges):
            continue
        accounts.append({"account": s["account"], "name": s["name"], "site": s["site"], "bundle": s["bundle"],
                         "start_bs": s["start_bs"], "ranges": [s["ip"] + "/32"], "exporter": s["exporter"]})
    w("data/accounts.csv", "account,name,site,bundle,start_bs,ranges\n" + "".join(
        f"{a['account']},{a['name']},{a['site']},{a['bundle']},{a['start_bs'][0]}-{a['start_bs'][1]:02d}-{a['start_bs'][2]:02d},{';'.join(a['ranges'])}\n"
        for a in accounts))
    def owner(ipi):
        best = None
        for a in accounts:
            for r in a["ranges"]:
                if in_cidr(ipi, r):
                    ln = int(r.split("/")[1])
                    if best is None or ln > best[0]:
                        best = (ln, a)
        return best[1] if best else None
    def attribute_acc(recs):
        out = []
        cache = {}
        for r in recs:
            if local_ip(r["src"]) and local_ip(r["dst"]):
                continue
            for ip in (r["src"], r["dst"]):
                if not local_ip(ip):
                    continue
                if ip not in cache:
                    cache[ip] = owner(ip)
                a = cache[ip]
                if a and a["exporter"] == r["exporter"]:
                    out.append((a["account"], r["end"], r["bytes"]))
        return out
    # the lodge ranges must contain real subscriber traffic: re-home some subscriber IPs into them
    att8 = attribute_acc(recs3)
    d8 = daily(att8)
    lodge_tot = {k: v for k, v in d8.items() if k[0].startswith("LG-")}
    assert len(lodge_tot) >= 4, lodge_tot
    w("daily_accounts_2025-07-22.csv", daily_csv(d8), T)
    b8 = bills(attribute_acc(recs4), accounts, 2082, 4)
    w("bills_accounts_2082-04.csv", bills_csv(b8), T)
    truth["s8"] = {"lodge_rows": sorted(f"{k[0]}" for k in lodge_tot), "accounts": len(accounts),
                   "lodge_bills": {k: lakh(v["total_paisa"]) for k, v in b8.items() if k.startswith("LG-")}}
    # check-only inputs
    w("bad/truncated.bwcap", cap[: len(cap) // 3 + 7], C)
    w("bad/garbage.bwcap", b"BWCP" + struct.pack(">HH", 1, 0) + struct.pack(">QIHH", 1, ip2i("172.16.0.20"), 2055, 30) + bytes(range(30)), C)
    # ---- s9: the month (H6)
    truth["month"] = month_build(rng, all_sites, subs, accounts, attribute_acc, owner, write=month)
    w("bandwidth.json", json.dumps(truth, ensure_ascii=False, indent=1, sort_keys=True) + "\n", T)


def month_build(rng, all_sites, subs, accounts, attribute_acc, owner, write):
    """31 days of Shrawan 2082: each day repeats one dense base day (same flows shifted by 24 h), so the month's
    usage is 31 x the base day's. The base day is decoded by the reference; the month file is assembled with numpy."""
    import numpy as np
    sh0, shn = bs_month_start(2082, 4)
    d0 = ms_of(sh0.year, sh0.month, sh0.day)
    base = make_flows(random.Random(31), subs, d0, d0 + 86400000, 1000, local_share=0.03)
    base = [f for f in base if f["last"] - f["first"] < 3600000]
    r = random.Random(32)
    streams = {}
    for s in all_sites:
        fl = [dict(f) for f in base if f["site"] == s["site"]]
        for f in fl:
            f["export"] = f["last"] + r.randrange(1000, 30000)
        boot = d0 - r.randrange(3, 40) * 86400000
        if s["site"] == 22:
            boot = d0 + 10 * 86400000 + 3 * 3600000 - U32      # wraps on day 11
        tpl = TPL_B if s["firmware"] == "7.16" else TPL_A
        streams[s["exporter"]] = (s, v9_stream(fl, [(d0 - 10 ** 9, boot, tpl)], tpl_every=20), boot, tpl)
    # the base day must end its exports inside the day so days do not overlap
    day_g = []
    for exp, (s, dg, boot, tpl) in streams.items():
        for j, (ems, pl, meta) in enumerate(dg):
            day_g.append((ems * 10 ** 6 + r.randrange(10 ** 8), exp, pl, meta, tpl, j, len(dg)))
    day_g = monotonic(day_g)
    day_g.sort(key=lambda x: (x[0], x[1]))
    base_cap = capture([(g[0], g[1], g[2]) for g in day_g])
    recs, st = decode_capture(base_cap)
    att = attribute_acc(recs)
    per = {}
    for acc, end, b in att:
        assert d0 <= end < d0 + 86400000, end
        u = per.setdefault(acc, [0, 0])
        u[1 if night(end) else 0] += b
    month_use = {acc: [v[0] * shn, v[1] * shn] for acc, v in per.items()}
    # bills for Shrawan from these usages (accounts file, no rollover)
    out = {}
    for a in accounts:
        sy, sm, sd = a["start_bs"]
        if (sy, sm) > (2082, 4):
            continue
        active = shn if (sy, sm) < (2082, 4) else shn - sd + 1
        q, fee, rate = BUNDLES[a["bundle"]]
        quota = q * 10 ** 9
        dy, nt = month_use.get(a["account"], [0, 0])
        over = max(0, dy - quota)
        fee_p = fee * active // shn
        over_p = -(-over * rate // 10 ** 9)
        out[a["account"]] = {"bs_month": "2082-04", "active_days": active, "day_bytes": dy, "night_bytes": nt, "quota_bytes": quota,
                             "base_quota": quota, "overage_bytes": over, "fee_paisa": fee_p, "overage_paisa": over_p, "total_paisa": fee_p + over_p}
    info = {"base_records": len(recs), "base_datagrams": st["datagrams"], "days": shn, "accounts_billed": len(out)}
    w("bills_month_2082-04.csv", bills_csv(out), T)
    w("export_month_2082-04.csv", export_csv(out, {a["account"]: a["name"] for a in accounts}, 2082, 4), T)
    info["grand_total"] = lakh(sum(v["total_paisa"] for v in out.values()))
    info["over_accounts"] = sum(1 for v in out.values() if v["overage_paisa"] > 0)
    if not write:
        return info
    # assemble the month: the base day's bytes once, then per day add the day's offset to every time field
    # (receive ns, sysUptime, unix_secs, sequence, FIRST/LAST_SWITCHED), vectorised
    path = S / "captures" / "shrawan_2082.bwcap"
    path.parent.mkdir(parents=True, exist_ok=True)
    seqbase = {exp: len(streams[exp][1]) for exp in streams}
    o_ns, o_ms, o_secs, o_seq, seq_step = [], [], [], [], []
    pos = 0
    for ns, exp, pl, meta, tpl, j, n in day_g:
        o_ns.append(pos)
        base_p = pos + 16
        o_ms.append(base_p + 4); o_secs.append(base_p + 8); o_seq.append(base_p + 12); seq_step.append(seqbase[exp])
        q = 20
        while q + 4 <= len(pl):
            fsid, fl = struct.unpack_from(">HH", pl, q)
            if fsid == 256:
                rl = sum(l for _, l in tpl)
                offs, o = [], 0
                for fid, l in tpl:
                    if fid in (21, 22):
                        offs.append(o)
                    o += l
                for r_ in range((fl - 4) // rl):
                    for o in offs:
                        o_ms.append(base_p + q + 4 + r_ * rl + o)
            q += fl
        pos += 16 + len(pl)
    day_bytes = np.frombuffer(base_cap[8:], dtype=np.uint8)
    assert len(day_bytes) == pos
    o_ns, o_ms, o_secs, o_seq = (np.array(x, dtype=np.int64) for x in (o_ns, o_ms, o_secs, o_seq))
    seq_step = np.array(seq_step, dtype=np.uint64)

    def get(buf, offs, width):
        v = np.zeros(len(offs), dtype=np.uint64)
        for k in range(width):
            v = (v << np.uint64(8)) | buf[offs + k].astype(np.uint64)
        return v

    def put(buf, offs, width, v):
        for k in range(width - 1, -1, -1):
            buf[offs + k] = (v & np.uint64(255)).astype(np.uint8)
            v = v >> np.uint64(8)

    g_ns, g_ms, g_secs, g_seq = get(day_bytes, o_ns, 8), get(day_bytes, o_ms, 4), get(day_bytes, o_secs, 4), get(day_bytes, o_seq, 4)
    with open(path, "wb") as fh:
        fh.write(b"BWCP" + struct.pack(">HH", 1, 0))
        for day in range(shn):
            buf = day_bytes.copy()
            put(buf, o_ns, 8, g_ns + np.uint64(day * 86400 * 10 ** 9))
            put(buf, o_ms, 4, (g_ms + np.uint64(day * 86400000)) % np.uint64(U32))
            put(buf, o_secs, 4, g_secs + np.uint64(day * 86400))
            put(buf, o_seq, 4, g_seq + np.uint64(day) * seq_step)
            fh.write(buf.tobytes())
    # verify: decode the first two days and the last day of the written month against the base day
    daylen = len(base_cap) - 8
    with open(path, "rb") as fh:
        head = fh.read(8 + 2 * daylen)
        fh.seek(8 + (shn - 1) * daylen)
        last = fh.read()
    for chunk, days in ((head, 2), (b"BWCP" + struct.pack(">HH", 1, 0) + last, 1)):
        rr, _ = decode_capture(chunk)
        tot = {}
        for acc, end, b in attribute_acc(rr):
            tot[acc] = tot.get(acc, 0) + b
        for acc, v in per.items():
            assert tot.get(acc, 0) == days * (v[0] + v[1]), acc
    info["bytes"] = path.stat().st_size
    return info


if __name__ == "__main__":
    main()
