#!/usr/bin/env python3
"""s9 backlog: three days of the whole fleet's frames as the relay's receive tap saw them (Mon 6 Oct 05:10 to
Thu 9 Oct 04:30 EAT, 2025), back to back. ~2.0 M frames (~2.5 M tickets), ~110 MB. Stdlib, deterministic (seed 20251006).

Writes samples/incidents/2025-10-fibre-cut/backlog.frames (committed:false) and truth/s9_backlog_batches.csv +
truth/s9_backlog.json. Run from the asset dir: python3 -I gen/backlog.py
Memory stays small: frames are produced hour by hour, in arrival order.
"""
import json, os, random, struct, zlib
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EAT = timezone(timedelta(hours=3))
MAGIC = b"\xb7\x52"
ROUTES = {"KBS": [("46", 1201, 80), ("46K", 1240, 70), ("111", 1302, 100), ("17B", 1350, 60)],
          "ULS": [("33", 2101, 70), ("33PJ", 2140, 100), ("19C", 2201, 50), ("58", 2250, 120)],
          "RGX": [("125", 3101, 150), ("126", 3140, 130), ("24", 3201, 80)]}
# tickets per machine per hour of the day (Nairobi time): two peaks, quiet nights
PROFILE = [1, 0, 0, 1, 2, 7, 13, 14, 10, 7, 6, 6, 6, 6, 6, 7, 9, 13, 14, 10, 7, 5, 3, 2]
START = datetime(2025, 10, 6, 5, 10, tzinfo=EAT)
END = datetime(2025, 10, 9, 4, 30, tzinfo=EAT)


def frame(ver, typ, dev, seq, payload):
    body = struct.pack(">BBIIH", ver, typ, dev, seq, len(payload)) + payload
    return MAGIC + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def main():
    rng = random.Random(20251006)
    devs = [(d, "KBS") for d in range(1001, 1521)] + [(d, "ULS") for d in range(1521, 1901)] + \
           [(d, "RGX") for d in range(2001, 2301)]
    state = {d: {"seq": rng.randint(20000, 90000), "route": rng.choice(ROUTES[s]), "rate": 0.7 + rng.random() * 0.6}
             for d, s in devs}
    out_p = os.path.join(ROOT, "samples/incidents/2025-10-fibre-cut/backlog.frames")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    agg, frames_n, dup_tickets, uniq = {}, 0, 0, 0
    pk = struct.Struct(">I6sHHB10sI")
    refch = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"
    with open(out_p, "wb") as out:
        h = START.replace(minute=0)
        while h < END:
            items = []
            prof = PROFILE[h.hour]
            hs = int(h.timestamp())
            for d, sacco in devs:
                st = state[d]
                n = int(prof * 4.3 * st["rate"] + rng.random() * 3) if prof else (1 if rng.random() < 0.3 else 0)
                times = sorted(hs + rng.randrange(3600) for _ in range(n))
                times = [t for t in times if int(START.timestamp()) <= t < int(END.timestamp())]
                if not times:
                    continue
                route, stop0, base = st["route"]
                tk = []
                for ts in times:
                    seq = st["seq"]
                    st["seq"] += 1
                    fare = base + (20 if h.hour in (6, 7, 17, 18) else 0)
                    pay = rng.choices((0, 1, 2), (25, 70, 5))[0]
                    ref = ("S" + "".join(rng.choice(refch) for _ in range(9))) if pay == 1 else ""
                    p = pk.pack(d * 1_000_000 + seq, route.ljust(6).encode(), stop0 + rng.randrange(26), fare, pay,
                                ref.ljust(10).encode(), ts)
                    tk.append((ts, seq, p))
                    bd = (datetime.fromtimestamp(ts, EAT) - timedelta(hours=4)).date().isoformat()
                    a = agg.setdefault((sacco, bd), [0, 0])
                    a[0] += 1
                    a[1] += fare
                    uniq += 1
                if sacco == "RGX":
                    for i in range(0, len(tk), 8):
                        b = tk[i:i + 8]
                        f = frame(2, 0x14, d, b[0][1], bytes([len(b)]) + b"".join(x[2] for x in b))
                        items.append((b[-1][0], d, b[0][1], f))
                        if rng.random() < 0.01:
                            items.append((b[-1][0] + 1, d, b[0][1], f))
                            dup_tickets += len(b)
                else:
                    for ts, seq, p in tk:
                        f = frame(1, 0x10, d, seq, p)
                        items.append((ts, d, seq, f))
                        if rng.random() < 0.01:
                            items.append((ts + 1 + rng.randrange(20), d, seq, f))
                            dup_tickets += 1
            items.sort(key=lambda x: (x[0], x[1], x[2]))
            out.write(b"".join(x[3] for x in items))
            frames_n += len(items)
            h += timedelta(hours=1)
    rows = ["sacco,business_day,tickets,fare_kes"] + [f"{s},{d},{n},{f}" for (s, d), (n, f) in sorted(agg.items())]
    with open(os.path.join(ROOT, "truth/s9_backlog_batches.csv"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    info = {"file": "incidents/2025-10-fibre-cut/backlog.frames", "bytes": os.path.getsize(out_p), "frames": frames_n,
            "unique_tickets": uniq, "repeated_tickets": dup_tickets, "machines": len(devs),
            "business_days": sorted({d for _, d in agg}),
            "kbs_tickets": sum(n for (s, _), (n, _) in agg.items() if s == "KBS"),
            "fare_total_kes": sum(f for (_, f) in agg.values())}
    with open(os.path.join(ROOT, "truth/s9_backlog.json"), "w") as fh:
        fh.write(json.dumps(info, indent=1, sort_keys=True) + "\n")
    print(info)


if __name__ == "__main__":
    main()
