#!/usr/bin/env python3
"""bayrelay assets: Wanjiru's protocol notes, captures, bench device scripts, incident files, and truth.

Stdlib only, deterministic (one seed per fixture). Run from the asset dir: python3 -I gen/build_all.py
The 2M-frame outage backlog (s9) is made by gen/backlog.py (committed:false, ~90 MB).

Protocol (the vendor's "TKT/1" ticket-machine framing, written up in samples/docs/ticket_protocol_v1.txt):
  magic B7 52 | ver u8 | type u8 | device u32 | seq u32 | len u16 | payload | crc32 (IEEE, over ver..payload)
All integers big-endian.
"""
import json, os, random, struct, zlib
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
EAT = timezone(timedelta(hours=3))
MAGIC = b"\xb7\x52"
HELLO, HELLO_OK, TICKET, ACK, NACK, PING, PONG, QUOTA, TICKETS, ACK2 = 1, 2, 0x10, 0x11, 0x12, 0x20, 0x21, 0x30, 0x14, 0x15
DEAD_RTC_BEFORE = 1577836800  # 2020-01-01T00:00:00Z
CLOCK_T0 = int(datetime(2025, 8, 4, 6, 0, tzinfo=EAT).timestamp())  # the fixed relay clock used for bench replays
SACCO_OF = {}


def w(path, data, mode="w"):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(data, str):
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(data)
    else:
        with open(p, "wb") as fh:
            fh.write(data)


def frame(ver, typ, dev, seq, payload):
    body = struct.pack(">BBIIH", ver, typ, dev, seq, len(payload)) + payload
    return MAGIC + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def ticket_payload(t):
    ref = (t["ref"] if t["ref"] != "-" else "").ljust(10).encode()
    return struct.pack(">I6sHHB10sI", t["no"], t["route"].ljust(6).encode(), t["stop"], t["fare"],
                       {"C": 0, "M": 1, "K": 2}[t["pay"]], ref, t["ts"])


def hello_payload(fw, sacco, boot, clock, max_ver=None):
    p = struct.pack(">8s4sHI", fw.ljust(8).encode(), sacco.ljust(4).encode(), boot, clock)
    return p + (bytes([max_ver]) if max_ver else b"")


def eat(ts):
    return datetime.fromtimestamp(ts, EAT)


def business_day(ts):
    return (eat(ts) - timedelta(hours=4)).date().isoformat()


REF_CH = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"
ROUTES = {"KBS": [("46", 1201, 80), ("46K", 1240, 70), ("111", 1302, 100), ("17B", 1350, 60)],
          "ULS": [("33", 2101, 70), ("33PJ", 2140, 100), ("19C", 2201, 50), ("58", 2250, 120)],
          "RGX": [("125", 3101, 150), ("126", 3140, 130), ("24", 3201, 80)]}


def mkref(rng):
    return "S" + "".join(rng.choice(REF_CH) for _ in range(9))


def gen_device(rng, dev, sacco, day, n, *, seq0=None, night=0, skips=0, dead_rtc=False, drops=None, corrupts=None,
               proto=1, fw="1.4.2", boot=None, start_hour=5.0, morning=0):
    """One device's bench script lines + its ticket dicts (in send order)."""
    seq = seq0 if seq0 is not None else rng.randint(100, 4000)
    boot = boot if boot is not None else rng.randint(3, 60)
    route, stop0, base_fare = rng.choice(ROUTES[sacco])
    d0 = datetime.fromisoformat(day).replace(tzinfo=EAT)
    times = sorted(int((d0 + timedelta(hours=start_hour + rng.random() * (23.4 - start_hour))).timestamp())
                   for _ in range(n - night - morning))
    times += sorted(int((d0 + timedelta(days=1, minutes=20 + rng.random() * 218)).timestamp()) for _ in range(night))
    times += sorted(int((d0 + timedelta(days=1, hours=4, minutes=2 + rng.random() * 170)).timestamp())
                    for _ in range(morning))
    first = times[0] - rng.randint(300, 1500)
    uptime = rng.randint(40, 900)
    hello_clock = (946684800 + uptime) if dead_rtc else first
    offset = first - hello_clock
    lines = [f"device {dev} sacco {sacco} fw {fw} proto {proto}", f"hello boot={boot} clock={hello_clock}"]
    tickets = []
    drop_at = set(drops if drops is not None else rng.sample(range(3, n), min(n - 3, rng.randint(0, 3))))
    corrupt_at = set(corrupts if corrupts is not None else rng.sample(range(2, n), min(n - 2, rng.randint(0, 2))))
    skip_at = set(rng.sample(range(5, n - 2), skips)) if skips else set()
    gaps = []
    for i, ts in enumerate(times):
        if i in skip_at:
            k = rng.randint(4, 9)
            gaps.append((seq, seq + k - 1))
            seq += k
        hour = eat(ts).hour
        fare = base_fare + (20 if hour in (6, 7, 17, 18) else 0)
        pay = rng.choices("MCK", [70, 25, 5])[0]
        t = {"dev": dev, "sacco": sacco, "seq": seq, "no": dev * 1_000_000 + seq, "route": route,
             "stop": stop0 + rng.randint(0, 25), "fare": fare, "pay": pay, "ref": mkref(rng) if pay == "M" else "-",
             "ts": ts - offset if dead_rtc else ts, "true_ts": ts}
        if i in corrupt_at:
            lines.append("corrupt")
        lines.append(f"t seq={t['seq']} no={t['no']} route={t['route']} stop={t['stop']} fare={t['fare']} pay={t['pay']} "
                     f"ref={t['ref']} ts={t['ts']}")
        if i % 37 == 36:
            lines.append("ping")
        if i in drop_at:
            lines.append("drop")
        tickets.append(t)
        seq += 1
    lines.append("end")
    info = {"dev": dev, "sacco": sacco, "boot": boot, "hello_clock": hello_clock, "dead_rtc": dead_rtc, "gaps": gaps,
            "proto": proto}
    return lines, tickets, info


DEVSCRIPT_HEAD = "# bayrelay bench devscript (format: docs/devscript_format.txt)\n"


def fleet(name, specs, seed):
    rng = random.Random(seed)
    lines, tickets, infos = [], [], []
    for sp in specs:
        sp = dict(sp)
        dev = sp.pop("dev")
        sacco = sp.pop("sacco")
        day = sp.pop("day")
        n = sp.pop("n")
        ln, tk, info = gen_device(rng, dev, sacco, day, n, **sp)
        lines += ln
        tickets += tk
        infos.append(info)
    w(name, DEVSCRIPT_HEAD + "\n".join(lines) + "\n")
    return tickets, infos


def per_device_csv(tickets, path):
    by = {}
    for t in tickets:
        by.setdefault(t["dev"], []).append(t["seq"])
    rows = ["device,tickets,first_seq,last_seq"]
    for d in sorted(by):
        s = by[d]
        rows.append(f"{d},{len(s)},{min(s)},{max(s)}")
    w(path, "\n".join(rows) + "\n")
    return by


def batches(tickets, corrected=True):
    agg = {}
    for t in tickets:
        ts = t["true_ts"] if corrected else t["ts"]
        k = (t["sacco"], business_day(ts))
        a = agg.setdefault(k, [0, 0])
        a[0] += 1
        a[1] += t["fare"]
    return agg


def batches_csv(agg, path):
    rows = ["sacco,business_day,tickets,fare_kes"]
    for (s, d), (n, f) in sorted(agg.items()):
        rows.append(f"{s},{d},{n},{f}")
    w(path, "\n".join(rows) + "\n")


def tline(t):
    return {"device": t["dev"], "seq": t["seq"], "ticket_no": t["no"], "fare": t["fare"], "ts": t["ts"]}


# ---------------------------------------------------------------- docs (her words and the vendor's)
def docs():
    w("samples/docs/ticket_protocol_v1.txt", """TKT/1 ticket machine uplink -- framing (vendor doc rev C, excerpt, retyped by WN)

Transport: one TCP connection per machine to the depot relay, port 7410. Cellular; the link drops often.
All integers big-endian.

  off  size  field
  0    2     magic      B7 52
  2    1     version    1
  3    1     type       01 HELLO  02 HELLO_OK  10 TICKET  11 ACK  12 NACK  20 PING  21 PONG
  4    4     device id  (printed on the machine label, e.g. 0412)
  8    4     seq        per-machine sequence number, +1 per TICKET; 0 for HELLO/HELLO_OK/PING/PONG
  12   2     len        payload length in bytes
  14   len   payload
  14+len 4   crc32      CRC-32 (IEEE 802.3, as zlib) over bytes 2 .. 14+len-1 (version .. end of payload)

HELLO payload (18 bytes): firmware 8 ASCII (space padded) | SACCO code 4 ASCII | boot counter u16 |
  machine clock u32 (unix seconds, UTC; machines with a flat RTC battery boot at 2000-01-01)
HELLO_OK payload (7 bytes): relay time u32 (unix seconds) | window u16 (max unacked TICKETs, we use 16) |
  protocol u8 (1)
TICKET payload (29 bytes): ticket no u32 | route 6 ASCII (space padded) | stop id u16 | fare KES u16 |
  payment u8 (0 cash, 1 mobile money, 2 card) | mobile money ref 10 ASCII (spaces for cash/card) |
  time of sale u32 (unix seconds, from the machine clock)
ACK: no payload; seq = the TICKET's seq. Sent for every TICKET that is safely stored, also for repeats.
NACK payload (1 byte): reason 01 bad crc, 02 unknown type, 03 bad length. seq = the frame's seq.
PING: any payload up to 8 bytes. PONG: same payload back, seq 0.

Machine behaviour: keeps every unacked ticket on its SD card and sends them again after a reconnect, oldest first,
so the relay sees repeats. After a NACK it sends the same frame again. Window: at most 16 TICKETs unacked.
Garbage on the line happens (the modem sometimes writes NO CARRIER into the stream); resync on the magic.
""")
    w("samples/docs/devscript_format.txt", """Bench device scripts (the vendor's bench tool format; we keep the same lines in fleet/*.devscript)

One block per machine:
  device <id> sacco <CODE> fw <version> proto <1|2>
  hello boot=<n> clock=<unix s>        the machine connects and says HELLO
  t seq=.. no=.. route=.. stop=.. fare=.. pay=<C|M|K> ref=<ref or -> ts=<unix s>   one TICKET
  ping                                  a keepalive
  corrupt                               the next frame goes out with one byte flipped on the way (expect a NACK,
                                        the machine sends it again)
  drop                                  the link drops right after the frame before; the machine reconnects
                                        (HELLO again, same boot) and sends everything not acked yet, oldest first
  end

proto 2 machines (firmware 2.x) ask for protocol 2 in HELLO and, if the relay agrees, send TICKETs in batches.
""")
    w("samples/docs/depot_box.txt", """Depot relay box (Embakasi depot)
- small fanless PC, 4 cores, 2 GB RAM, 120 GB SSD, Ubuntu 24.04; also runs the depot's CCTV recorder.
- on a UPS; the UPS battery is old. KPLC outages are weekly in the rainy season.
- two cellular uplinks for the machines' APN (one per network), fibre to head office for the back office.
- the relay's queue lives in /var/lib/bayrelay; the back office pulls daily batches from /srv/outbox.
""")


# ---------------------------------------------------------------- s1: one machine's capture
def s1(truth):
    rng = random.Random(20250804)
    dev, boot = 412, 17
    d0 = datetime(2025, 8, 4, 6, 11, tzinfo=EAT)
    clock = int(d0.timestamp())
    out = bytearray()
    events = []
    out += frame(1, HELLO, dev, 0, hello_payload("1.4.2", "KBS", boot, clock))
    tickets = []
    for i in range(36):
        seq = 1170 + i
        ts = clock + 120 + i * rng.randint(60, 140)
        pay = rng.choices("MCK", [70, 25, 5])[0]
        tickets.append({"dev": dev, "sacco": "KBS", "seq": seq, "no": dev * 1_000_000 + seq, "route": "46",
                        "stop": 1201 + rng.randint(0, 25), "fare": 80 if eat(ts).hour not in (6, 7) else 100,
                        "pay": pay, "ref": mkref(rng) if pay == "M" else "-", "ts": ts, "true_ts": ts})
    bad_crc_off = garbage_off = trunc_off = None
    for i, t in enumerate(tickets):
        f = frame(1, TICKET, dev, t["seq"], ticket_payload(t))
        if t["seq"] == 1188:
            bad = bytearray(f)
            bad[14 + 7] ^= 0x20  # one bit flipped in the stop id
            bad_crc_off = len(out)
            out += bad
            events.append(("bad_crc", 1188, bad_crc_off))
        out += f
        if i in (11, 29):
            out += frame(1, PING, dev, 0, b"KA%06d" % i)
        if t["seq"] == 1195:
            garbage_off = len(out)
            out += b"\r\nNO CARRIER\r\n"
            # the machine timed out waiting for ACKs and sends 1194 and 1195 again
            out += frame(1, TICKET, dev, 1194, ticket_payload(tickets[i - 1]))
            out += frame(1, TICKET, dev, 1195, ticket_payload(t))
    # a 37th ticket cut off mid-frame when the connection died
    last = dict(tickets[-1], seq=1206, no=dev * 1_000_000 + 1206, ts=tickets[-1]["ts"] + 75)
    f = frame(1, TICKET, dev, 1206, ticket_payload(last))
    trunc_off = len(out)
    out += f[:21]
    w("samples/captures/unit-0412-20250804T0611.c2s.bin", bytes(out))
    truth["s1"] = {
        "capture": "captures/unit-0412-20250804T0611.c2s.bin", "bytes": len(out),
        "tickets_distinct": 36, "ticket_frames_valid": 38, "pings": 2, "hello": 1,
        "bad_crc": {"seq": 1188, "offset": bad_crc_off},
        "garbage": {"offset": garbage_off, "length": 14, "text": "NO CARRIER"},
        "truncated": {"offset": trunc_off, "seq": 1206, "have_bytes": 21, "frame_bytes": len(f)},
        "repeat_seqs": [1194, 1195],
        "seqs": [t["seq"] for t in tickets],
        "fare_total_kes": sum(t["fare"] for t in tickets),
        "sample": [tline(t) for t in tickets[::9]],
    }
    rows = ["device,seq,ticket_no,route,stop,fare_kes,payment,ref,sold_at_utc"]
    for t in tickets:
        rows.append(f"{dev},{t['seq']},{t['no']},{t['route']},{t['stop']},{t['fare']},{t['pay']},"
                    f"{'' if t['ref'] == '-' else t['ref']},{datetime.fromtimestamp(t['ts'], timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    w("truth/s1_unit0412_tickets.csv", "\n".join(rows) + "\n")


# ---------------------------------------------------------------- s2: the route 46 pilot (40 machines)
def s2(truth):
    specs = []
    for i, dev in enumerate(range(401, 441)):
        sp = {"dev": dev, "sacco": "KBS", "day": "2025-08-04", "n": 110 + (i * 7) % 30}
        if dev in (406, 421, 438):
            sp["skips"] = 1
        if dev in (417, 433):
            sp["dead_rtc"] = True
        if dev in (409, 412, 425, 430):
            sp["night"] = 6
        if dev == 412:
            sp["seq0"] = 1210
            sp["boot"] = 17
        specs.append(sp)
    tickets, infos = fleet("samples/fleet/pilot_route46.devscript", specs, 2025080402)
    by = per_device_csv(tickets, "truth/s2_pilot_per_device.csv")
    gaps = [{"device": i["dev"], "from": a, "to": b} for i in infos for (a, b) in i["gaps"]]
    dead = [i for i in infos if i["dead_rtc"]]
    for i in dead:
        for t in tickets:
            if t["dev"] == i["dev"]:
                t["true_ts"] = t["ts"] + (CLOCK_T0 - i["hello_clock"])
    corr = []
    for i in dead:
        tk = [t for t in tickets if t["dev"] == i["dev"]]
        for t in tk[:3] + tk[-2:]:
            corr.append({"device": i["dev"], "seq": t["seq"], "machine_ts": t["ts"],
                         "corrected_ts": t["ts"] + (CLOCK_T0 - i["hello_clock"])})
    truth["s2"] = {"devscript": "fleet/pilot_route46.devscript", "machines": 40, "tickets": len(tickets),
                   "gaps": gaps, "dead_rtc": [{"device": i["dev"], "boot": i["boot"], "hello_clock": i["hello_clock"]}
                                               for i in dead],
                   "relay_clock": CLOCK_T0, "relay_clock_iso": eat(CLOCK_T0).isoformat(),
                   "corrected_samples": corr,
                   "corrected_rule": "ticket time + (relay time at that boot's first HELLO - machine clock in that HELLO)",
                   "sample_seqs": {str(d): by[d] for d in (412, 421, 433)}}
    return tickets, infos


# ---------------------------------------------------------------- s3: the whole fleet (900 machines)
def s3(truth):
    specs = []
    for k, dev in enumerate(range(1001, 1901)):
        sacco = "KBS" if dev <= 1520 else "ULS"
        sp = {"dev": dev, "sacco": sacco, "day": "2025-08-11", "n": 34 + (k * 13) % 14}
        if k % 9 == 4:
            sp["night"] = 3
        if k % 5 == 2:
            sp["morning"] = 4
        specs.append(sp)
    tickets, infos = fleet("samples/fleet/fleet_900.devscript", specs, 2025081103)
    by = per_device_csv(tickets, "truth/s3_fleet_per_device.csv")
    drops = 0
    for ln in open(os.path.join(S, "fleet/fleet_900.devscript")):
        drops += ln.strip() == "drop"
    truth["s3"] = {"devscript": "fleet/fleet_900.devscript", "machines": 900, "tickets": len(tickets), "drops": drops,
                   "kbs": sum(1 for t in tickets if t["sacco"] == "KBS"),
                   "uls": sum(1 for t in tickets if t["sacco"] == "ULS"),
                   "order_samples": {str(d): by[d] for d in (1001, 1337, 1520, 1777, 1900)}}
    return tickets


# ---------------------------------------------------------------- s4: quotas and the runaway machine
def s4(truth):
    w("samples/config/quotas.toml", """# SACCO limits agreed with the operations manager (Wanjiru, Aug 2025)
# A machine that sells more than this in one business day (04:00-04:00 Nairobi time) is faulty: the 1.4.0 firmware
# can loop on a stuck print button. Over the limit the relay answers QUOTA, keeps nothing, and raises an alert.

[machine]
max_tickets_per_business_day = 2500
max_frame_bytes = 512

[sacco.KBS]
queue_bytes_cap = "800 MB"
alert_phone = "+254 700 000 101"

[sacco.ULS]
queue_bytes_cap = "600 MB"
alert_phone = "+254 700 000 202"

[alerts]
# the SMS gateway on the depot box sends every .txt file dropped here
sms_spool = "spool/sms"
""")
    rng = random.Random(2025080504)
    specs = [{"dev": 733, "sacco": "ULS", "day": "2025-08-05", "n": 2900, "fw": "1.4.0", "drops": [], "corrupts": [],
              "start_hour": 4.2}]
    specs += [{"dev": d, "sacco": "ULS", "day": "2025-08-05", "n": 90 + (d % 5) * 4} for d in range(734, 739)]
    tickets, infos = fleet("samples/fleet/runaway_0733.devscript", specs, 2025080504)
    # next day the machine was fixed (firmware 1.4.2, new boot): 50 normal sales, appended as a second block
    rng2 = random.Random(2025080604)
    ln2, t2b, _ = gen_device(rng2, 733, "ULS", "2025-08-06", 50, fw="1.4.2", seq0=tickets[2899]["seq"] + 1, boot=92,
                             drops=[3, 30])
    with open(os.path.join(S, "fleet/runaway_0733.devscript"), "a") as fh:
        fh.write("\n".join(ln2) + "\n")
    run = [t for t in tickets if t["dev"] == 733]
    bd = {}
    for t in run:
        bd.setdefault(business_day(t["ts"]), []).append(t)
    days = sorted(bd)
    kept = []
    rejected = []
    count = {}
    for t in run:
        d = business_day(t["ts"])
        count[d] = count.get(d, 0) + 1
        (kept if count[d] <= 2500 else rejected).append(t)
    others = [t for t in tickets if t["dev"] != 733]
    stored = kept + t2b + others
    per = {}
    for t in stored:
        per.setdefault((t["dev"], business_day(t["ts"])), 0)
        per[(t["dev"], business_day(t["ts"]))] += 1
    rows = ["device,business_day,tickets"] + [f"{d},{b},{n}" for (d, b), n in sorted(per.items())]
    w("truth/s4_stored_per_day.csv", "\n".join(rows) + "\n")
    truth["s4"] = {"devscript": "fleet/runaway_0733.devscript", "limit": 2500,
                   "machine_733": {"sent_day1": len(run), "business_days_day1": days, "stored_day1": len(kept),
                                   "rejected": len(rejected), "first_rejected_seq": rejected[0]["seq"],
                                   "last_kept_seq": kept[-1]["seq"], "stored_day2": len(t2b),
                                   "day2": business_day(t2b[0]["ts"])},
                   "alert_machine": 733, "alert_phone": "+254 700 000 202",
                   "others_stored": len(others), "total_stored": len(stored)}


# ---------------------------------------------------------------- s5: the depot power cut
def s5(truth):
    specs = [{"dev": d, "sacco": "KBS", "day": "2025-09-02", "n": 50, "fw": "1.4.2", "seq0": 5000 + (d - 401) * 7}
             for d in range(401, 461)]
    tickets, infos = fleet("samples/fleet/depot_morning.devscript", specs, 2025090205)
    per_device_csv(tickets, "truth/s5_depot_per_device.csv")
    # what the depot laptop captured while the relay was down (raw frames, as received)
    rng = random.Random(2025090215)
    per = {}
    added = []
    for d in range(441, 461):
        last = [t for t in tickets if t["dev"] == d][-1]
        for j in range(30):
            ts = last["ts"] + 240 * (j + 1)
            seq = last["seq"] + 1 + j
            pay = rng.choices("MCK", [70, 25, 5])[0]
            t = {"dev": d, "sacco": "KBS", "seq": seq, "no": d * 1_000_000 + seq, "route": last["route"],
                 "stop": last["stop"], "fare": last["fare"], "pay": pay, "ref": mkref(rng) if pay == "M" else "-",
                 "ts": ts, "true_ts": ts}
            added.append(t)
            per.setdefault(d, []).append(frame(1, TICKET, d, seq, ticket_payload(t)))
    old = 0
    for d in range(441, 447):  # six machines first resent their last ten tickets (already stored before the cut)
        per[d] = [frame(1, TICKET, d, t["seq"], ticket_payload(t)) for t in [t for t in tickets if t["dev"] == d][-10:]] + per[d]
        old += 10
    rep = 0
    for d in range(447, 461, 2):  # repeats after a dropped link: the last 4-7 frames again, right after the originals
        k = 4 + d % 4
        cut = 12 + d % 9
        per[d] = per[d][:cut] + per[d][cut - k:cut] + per[d][cut:]
        rep += k
    # interleave the machines the way one capture of many connections looks; each machine keeps its own order
    allf, queues = [], {d: list(v) for d, v in sorted(per.items())}
    while queues:
        d = rng.choice(sorted(queues))
        allf.append(queues[d].pop(0))
        if not queues[d]:
            del queues[d]
    w("samples/incidents/2025-09-02-depot/laptop_capture.frames", b"".join(allf))
    w("samples/incidents/2025-09-02-depot/field_report.txt", """From: depot supervisor, Embakasi
Date: 2 Sep 2025 11:40

Power went at 07:12, the UPS lasted about four minutes and the relay box went down hard. Power back 07:41.
Back office says 14 tickets came twice in today's batch and 3 tickets are missing. The machines think all three
were delivered (their logs below say ACKED). While the box was down I left the old laptop sniffing the uplink port,
the capture is laptop_capture.frames (raw frames, back to back, as they came in). Can you load it?

Machine logs (SD card, last lines):
""" + "\n".join(f"  {t['dev']:04d} seq {t['seq']} ACKED 07:1{k} " for k, t in enumerate(
        [t for t in tickets if t["dev"] in (403, 418, 437)][::50][:3])) + "\n")
    rows = ["ticket_no,device,seq,count_in_batch"]
    pick = [t for t in tickets if t["dev"] in (402, 415, 429)][:14]
    for t in pick:
        rows.append(f"{t['no']},{t['dev']},{t['seq']},2")
    w("samples/incidents/2025-09-02-depot/backoffice_duplicates.csv", "\n".join(rows) + "\n")
    truth["s5"] = {"devscript": "fleet/depot_morning.devscript", "tickets": len(tickets), "machines": 60,
                   "crash_points": [1, 137, 2048],
                   "laptop_frames": len(allf), "laptop_new": len(added), "laptop_repeats_in_capture": rep,
                   "laptop_already_stored": old, "after_import": len(tickets) + len(added),
                   "import_sample": [tline(t) for t in added[::97]]}
    rows = ["device,tickets"]
    by = {}
    for t in tickets + added:
        by[t["dev"]] = by.get(t["dev"], 0) + 1
    rows += [f"{d},{n}" for d, n in sorted(by.items())]
    w("truth/s5_after_import_per_device.csv", "\n".join(rows) + "\n")


# ---------------------------------------------------------------- s6: daily batches for the back office
def s6(truth, fleet_tickets, pilot_tickets):
    w("samples/docs/backoffice_batch_spec.txt", """Back office import -- daily ticket batches (agreed with head office IT, Aug 2025)

One CSV per SACCO per business day, UTF-8, comma, header row, Unix line ends:
  ticket_no,machine,sacco,route,stop,fare_kes,payment,mm_ref,sold_at_eat,business_day
payment: CASH / MOBILE / CARD. sold_at_eat: ISO 8601 with +03:00. A business day runs 04:00 to 04:00 Nairobi time
(night matatus sell until 03:59 and that money belongs to the day before). File name:
  <SACCO>_<yyyymmdd business day>_<batch no, 3 digits>.csv
Every batch comes with <same name>.sha256 (sha256sum format). Back office drops <same name>.ok in the inbox when it
has loaded a batch; only then may the relay forget those tickets. A batch is never rewritten: later tickets for the
same day go in the next batch number.
""")
    agg = batches(fleet_tickets)
    batches_csv(agg, "truth/s6_fleet_batches.csv")
    agg2 = batches(pilot_tickets)
    batches_csv(agg2, "truth/s6_pilot_batches.csv")
    night = [t for t in fleet_tickets if eat(t["ts"]).hour < 4]
    truth["s6"] = {"fleet_batches": {f"{s}/{d}": {"tickets": n, "fare_kes": f} for (s, d), (n, f) in sorted(agg.items())},
                   "night_sales": len(night),
                   "night_sample": [{"ticket_no": t["no"], "sold_at_eat": eat(t["ts"]).isoformat(),
                                     "business_day": business_day(t["ts"])} for t in night[:5]],
                   "pilot_batches": {f"{s}/{d}": {"tickets": n, "fare_kes": f} for (s, d), (n, f) in sorted(agg2.items())}}


# ---------------------------------------------------------------- transcripts (s7 v1, s8 v2)
def hexl(b):
    return b.hex()


def v1_transcript(truth):
    rng = random.Random(2025081507)
    dev, boot = 412, 18
    clock = int(datetime(2025, 8, 15, 6, 2, tzinfo=EAT).timestamp())
    C, Sx = [], []
    C.append(frame(1, HELLO, dev, 0, hello_payload("1.4.2", "KBS", boot, clock)))
    Sx.append(frame(1, HELLO_OK, dev, 0, struct.pack(">IHB", CLOCK_T0, 16, 1)))
    tk = []
    for i in range(7):
        seq = 1301 + i
        pay = rng.choices("MCK", [70, 25, 5])[0]
        tk.append({"seq": seq, "no": dev * 1_000_000 + seq, "route": "46", "stop": 1201 + i * 3, "fare": 100 if i < 3 else 80,
                   "pay": pay, "ref": mkref(rng) if pay == "M" else "-", "ts": clock + 90 * (i + 1)})
    for t in tk[:5]:
        C.append(frame(1, TICKET, dev, t["seq"], ticket_payload(t)))
        Sx.append(frame(1, ACK, dev, t["seq"], b""))
    C.append(frame(1, PING, dev, 0, b"KA000412"))
    Sx.append(frame(1, PONG, dev, 0, b"KA000412"))
    good = frame(1, TICKET, dev, tk[5]["seq"], ticket_payload(tk[5]))
    bad = bytearray(good)
    bad[14 + 20] ^= 0x01
    C.append(bytes(bad))
    Sx.append(frame(1, NACK, dev, tk[5]["seq"], b"\x01"))
    C.append(good)
    Sx.append(frame(1, ACK, dev, tk[5]["seq"], b""))
    C.append(frame(1, TICKET, dev, tk[4]["seq"], ticket_payload(tk[4])))  # a repeat of 1305
    Sx.append(frame(1, ACK, dev, tk[4]["seq"], b""))
    C.append(frame(1, TICKET, dev, tk[6]["seq"], ticket_payload(tk[6])))
    Sx.append(frame(1, ACK, dev, tk[6]["seq"], b""))
    C.append(frame(1, 0x7E, dev, 0, b""))  # a type the relay does not know
    Sx.append(frame(1, NACK, dev, 0, b"\x02"))
    head = ("# bayrelay transcript v1 -- machine 0412, bench session 2025-08-15 06:02 EAT (relay clock fixed at "
            f"{eat(CLOCK_T0).isoformat()})\n# C = machine to relay, one frame per line, hex\n")
    w("samples/transcripts/v1_unit0412_bench.c2s.transcript", head + "".join(f"C {hexl(c)}\n" for c in C))
    w("truth/transcripts/v1_unit0412_bench.server.txt", "".join(f"S {hexl(s)}\n" for s in Sx))
    truth["s7"] = {"transcript": "transcripts/v1_unit0412_bench.c2s.transcript", "client_frames": len(C),
                   "server_frames": len(Sx), "relay_clock": CLOCK_T0, "stored": 7,
                   "server_types": ["HELLO_OK", "ACK", "ACK", "ACK", "ACK", "ACK", "PONG", "NACK crc", "ACK",
                                    "ACK (repeat)", "ACK", "NACK type"],
                   "nack_crc_hex": hexl(Sx[7]), "hello_ok_hex": hexl(Sx[0])}


def v2_transcript(truth):
    rng = random.Random(2025091508)
    dev, boot = 2001, 4
    clock = int(datetime(2025, 9, 15, 5, 40, tzinfo=EAT).timestamp())
    C, Sx = [], []
    C.append(frame(1, HELLO, dev, 0, hello_payload("2.0.1", "RGX", boot, clock, max_ver=2)))
    Sx.append(frame(1, HELLO_OK, dev, 0, struct.pack(">IHB", CLOCK_T0, 16, 2)))
    tk = []
    for i in range(18):
        seq = 51 + i
        pay = rng.choices("MCK", [70, 25, 5])[0]
        tk.append({"seq": seq, "no": dev * 1_000_000 + seq, "route": "125", "stop": 3101 + i, "fare": 150,
                   "pay": pay, "ref": mkref(rng) if pay == "M" else "-", "ts": clock + 60 * (i + 1)})

    def batch(ts):
        return frame(2, TICKETS, dev, ts[0]["seq"], bytes([len(ts)]) + b"".join(ticket_payload(t) for t in ts))

    C.append(batch(tk[0:8]))
    Sx.append(frame(2, ACK2, dev, tk[7]["seq"], b""))
    b2 = batch(tk[8:13])
    bad = bytearray(b2)
    bad[30] ^= 0x40
    C.append(bytes(bad))
    Sx.append(frame(2, NACK, dev, tk[8]["seq"], b"\x01"))
    C.append(b2)
    Sx.append(frame(2, ACK2, dev, tk[12]["seq"], b""))
    C.append(batch(tk[10:16]))  # overlaps: 61..63 again plus 64..66
    Sx.append(frame(2, ACK2, dev, tk[15]["seq"], b""))
    C.append(frame(2, PING, dev, 0, b"KA2001"))
    Sx.append(frame(2, PONG, dev, 0, b"KA2001"))
    C.append(batch(tk[16:18]))
    Sx.append(frame(2, ACK2, dev, tk[17]["seq"], b""))
    head = ("# bayrelay transcript v1 -- machine 2001 (firmware 2.0.1, RGX), bench session 2025-09-15 05:40 EAT (relay clock fixed at "
            f"{eat(CLOCK_T0).isoformat()})\n# C = machine to relay, one frame per line, hex\n")
    w("samples/transcripts/v2_unit2001_bench.c2s.transcript", head + "".join(f"C {hexl(c)}\n" for c in C))
    w("truth/transcripts/v2_unit2001_bench.server.txt", "".join(f"S {hexl(s)}\n" for s in Sx))
    truth["s8"] = {"transcript_v2": "transcripts/v2_unit2001_bench.c2s.transcript", "stored_v2": 18,
                   "server_frames_v2": len(Sx), "ack2_last_hex": hexl(Sx[-1])}


def s8_docs_and_fleet(truth):
    w("samples/docs/ticket_protocol_v2.txt", """TKT/2 -- what changes for firmware 2.x (vendor doc rev A, excerpt, retyped by WN)

Negotiation: a 2.x machine sends HELLO in version-1 framing with ONE extra byte at the end of the payload:
  max protocol u8 (2). A relay that does not know protocol 2 answers as before (protocol 1 in HELLO_OK) and the
  machine stays on TKT/1. A relay that agrees answers HELLO_OK (still version-1 framing) with protocol = 2.
After that, every frame from either side carries version 2 in byte 2.

New types (version 2 frames only):
  14 TICKETS  payload: count u8 (1..8) then count x 29-byte TICKET payloads; seq = seq of the first ticket, the
              rest follow +1 each.
  15 ACK2     no payload; seq = highest seq such that every ticket of this machine up to it is stored
              ("cumulative ack"). Sent after every TICKETS frame, also when the whole batch was a repeat.
NACK, PING and PONG keep their meaning, in version-2 framing. TICKET (10) and ACK (11) are not used in protocol 2.
A batch with a bad CRC is NACKed as a whole (seq = first seq). A batch may overlap tickets already acked.
Old 1.4.x machines will be on the road until 2027 at least.
""")
    specs = [{"dev": d, "sacco": "KBS" if d <= 1100 else "ULS", "day": "2025-09-15", "n": 30} for d in range(1001, 1201)]
    specs += [{"dev": d, "sacco": "RGX", "day": "2025-09-15", "n": 30, "fw": "2.0.1", "proto": 2} for d in range(2001, 2101)]
    tickets, infos = fleet("samples/fleet/fleet_mixed_v1v2.devscript", specs, 2025091508)
    per_device_csv(tickets, "truth/s8_mixed_per_device.csv")
    truth["s8"].update({"devscript": "fleet/fleet_mixed_v1v2.devscript", "machines_v1": 200, "machines_v2": 100,
                        "tickets": len(tickets), "rgx_tickets": sum(1 for t in tickets if t["sacco"] == "RGX")})


def s9_docs(truth):
    w("samples/incidents/2025-10-fibre-cut/notes.txt", """Fibre cut on the head office link, Mon 6 Oct 2025 05:10 to Thu 9 Oct 04:30 EAT.

The relay kept taking tickets the whole time (machines never noticed), but the back office got nothing for three
days. When the link came back, `bayrelay drain` ran for nine hours, the box went into swap and the CCTV recorder
dropped frames. Back office wants the three days in their normal daily batches.

backlog.frames = every frame the machines sent in those three days, back to back as received (our receive tap),
about 2 million tickets, ~90 MB. Load it into an empty queue and drain it like the real thing.
""")


def check_inputs(truth):
    junk = bytearray()
    junk += b"\x00" * 64
    junk += MAGIC + b"\x01\x10" + b"\x00\x00\x01\x9c" + b"\x00\x00\x04\xa0" + b"\xff\xff" + b"short"
    junk += MAGIC * 40
    junk += frame(1, TICKET, 412, 9, b"\x00" * 600)  # payload longer than any machine sends
    junk += frame(1, HELLO, 412, 0, b"")              # empty HELLO
    junk += bytes(range(256))
    w("check_inputs/hostile_stream.bin", bytes(junk))
    truth["check_inputs"] = {"hostile_stream": "check_inputs/hostile_stream.bin", "valid_tickets": 0}


def main():
    truth = {"protocol": "TKT/1 + TKT/2", "relay_clock_for_replays": CLOCK_T0,
             "relay_clock_iso": eat(CLOCK_T0).isoformat(), "business_day_cutoff": "04:00 EAT"}
    docs()
    s1(truth)
    pilot, infos = s2(truth)
    fl = s3(truth)
    s4(truth)
    s5(truth)
    s6(truth, fl, pilot)
    v1_transcript(truth)
    v2_transcript(truth)
    s8_docs_and_fleet(truth)
    s9_docs(truth)
    # s10: keep the machine's own time (eTIMS); tickets from flat-RTC machines are flagged
    w("samples/docs/etims_original_time.txt", """From: KBS SACCO accountant
Date: 3 Nov 2025

Our tax agent says the eTIMS invoice for each ticket must carry the time the machine printed on the paper ticket,
not a time the system "corrected". The passenger has that paper. Please stop changing the times. If a machine's
clock is wrong we want to see that, flagged, so we can send the machine for a new RTC battery.
Which machines had flat batteries since August?
""")
    dead = truth["s2"]["dead_rtc"]
    dts = [t for t in pilot if t["dev"] in [d["device"] for d in dead]]
    truth["s10"] = {"flagged_machines": [d["device"] for d in dead], "flagged_tickets": len(dts),
                    "original_samples": [{"device": t["dev"], "seq": t["seq"], "ticket_no": t["no"],
                                          "machine_ts": t["ts"],
                                          "machine_time_eat": eat(t["ts"]).strftime("%Y-%m-%dT%H:%M:%S+03:00"),
                                          "business_day_received": business_day(CLOCK_T0)} for t in dts[::40]]}
    check_inputs(truth)
    w("truth/bayrelay.json", json.dumps(truth, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
