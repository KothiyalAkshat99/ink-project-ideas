#!/usr/bin/env python3
"""Write Matteo's scenario files (samples/scen/...), the hidden check-time scenarios (check_inputs/) and, with --ci,
the 2,000-scenario CI set (samples/scen/ci/, not committed). Stdlib only, seeded, deterministic.

    python3 -I gen/make_scenarios.py --assets .            # scenarios + check inputs
    python3 -I gen/make_scenarios.py --assets . --ci       # also samples/scen/ci/ci_0001..2000.json
"""
import argparse
import json
import os
import random

RTC_BASE = 1749708000  # 2025-06-12T06:00:00Z


def hms(ms):
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return "%02d:%02d:%02d.%03d" % (h, m, s, milli)


def iso(unix):
    import datetime
    return datetime.datetime.fromtimestamp(unix, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cold_room(rng, t_ms, base=4.6):
    """compressor cycling, ~14 min period, +-0.35 degC, plus sensor noise in 0.01 steps"""
    phase = (t_ms % 840000) / 840000.0
    saw = (phase * 2 - 1) if phase < 0.5 else (1 - (phase - 0.5) * 2)
    return round(base + 0.35 * saw + rng.choice([-0.02, -0.01, 0, 0, 0.01, 0.02]), 2)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def scen(name, fw, duration, events, start_tick=0, rtc=RTC_BASE, temp=4.8, batt=3010, priorities=None, note=None):
    d = {"format": 2, "name": name, "firmware": fw}
    if note:
        d["note"] = note
    if start_tick:
        d["start_tick"] = start_tick
    d["duration"] = duration
    d["rtc_start"] = iso(rtc)
    d["initial"] = {"temp_c": temp, "batt_mv": batt}
    if priorities:
        d["priorities"] = priorities
    d["events"] = events
    return d


def basic(rng):
    ev = []

    for i, at in enumerate([37000, 74000, 111000, 148000, 222000, 296000, 370000, 444000, 518000, 592000]):
        ev.append({"at": hms(at), "type": "temp", "temp_c": cold_room(rng, at)})
    ev.append({"at": "61250ms", "type": "button"})
    ev.append({"at": hms(300000), "type": "dma_done", "mv": 3005})
    ev.append({"at": "4.5s", "type": "dma_done", "mv": 3012})
    ev.append({"at": "00:07:30.020", "type": "button"})
    ev.append({"at": "9min", "type": "temp", "temp_c": 5.31})

    return scen("bench_basic_0612", "basic", "10min", ev,
                note="bench board on the shelf in cold room 2, button pressed twice by hand")


def broken():
    ev = [
        {"at": "00:00:05.000", "type": "temp", "temp_c": 4.9},
        {"at": "1:30", "type": "button"},
        {"at": "2.0005s", "type": "dma_done", "mv": 3001},
        {"at": "00:01:00.000", "type": "beep"},
        {"at": "-200ms", "type": "temp", "temp_c": 4.7},
        {"at": "00:02:00.000", "type": "uart_rx"},
        {"at": "00:03:00.000", "type": "button"},
    ]
    return scen("broken_by_hand", "basic", "5min", ev, note="hand-edited, do not use")


def two_hours(rng):
    ev = []
    for at in range(30000, 7200000, 30000):
        tc = cold_room(rng, at)
        if 2820000 <= at < 3240000:  # door propped open while a pallet goes in (47:00 .. 54:00)
            k = (at - 2820000) / 420000.0
            tc = round(tc + 4.7 * (1 - abs(2 * k - 1)), 2)
        ev.append({"at": hms(at), "type": "temp", "temp_c": tc})
    for at in (2833400, 2911750, 5402005):
        ev.append({"at": hms(at), "type": "button"})
    for at in range(600000, 7200001, 600000):
        ev.append({"at": hms(at + 250), "type": "dma_done", "mv": 3012 - (at // 600000) * 3})
    ev.sort(key=lambda e: e["at"])
    return scen("cold_room2_door_0612", "basic", "2h", ev, note="from the cold-room 2 HOBO log of 12 June, door open 47-54 min")


def same_tick():
    ev = [
        {"at": "00:01:00.000", "type": "button"},
        {"at": "00:01:00.000", "type": "dma_done", "mv": 2994},
        {"at": "00:01:30.000", "type": "button"},
        {"at": "00:02:00.000", "type": "dma_done", "mv": 2990},
        {"at": "00:02:45.500", "type": "temp", "temp_c": 5.02},
    ]
    return scen("same_tick_bench", "basic", "3min", ev, priorities="cube/logger_l476.ioc",
                note="button pressed exactly when the minute sample and the battery conversion land")


def day_mix(rng):
    ev = [
        {"at": "00:02:00.000", "type": "dma_done", "mv": 3008},
        {"at": "00:03:00.000", "type": "temp", "temp_c": 4.71},
        {"at": "00:03:00.400", "type": "button"},
        {"at": "00:05:00.000", "type": "button"},
        {"at": "00:06:10.000", "type": "dma_done", "mv": 3006},
        {"at": "00:07:00.000", "type": "button"},
        {"at": "00:07:00.000", "type": "dma_done", "mv": 3004},
        {"at": "00:08:00.000", "type": "temp", "temp_c": 4.55},
    ]
    return scen("day_mix_l476", "basic", "9min", ev, priorities="cube/logger_l476.ioc",
                note="same scenario is run against logger_l476_rev2.ioc for the priority rework")


def uart_burst():
    cmds = [(2000, "STAT\r"), (6000, "GET 5\r"), (9000, "SET PERIOD 10\r"), (15000, "GET 0\r"), (42000, "GET 3\r"),
            (65000, "STAT\r"), (95000, "GET ALL\r"), (130000, "SET PERIOD 9999\r"), (131000, "PING\r"),
            (170000, "GET 2\r"), (240000, "STAT\r")]
    ev = [{"at": hms(at), "type": "uart_rx", "data": d} for at, d in cmds]
    ev.append({"at": hms(100000), "type": "button"})
    ev.append({"at": hms(120000), "type": "dma_done", "mv": 3003})
    ev.sort(key=lambda e: e["at"])
    return scen("docking_burst", "uart", "5min", ev, note="docking station session captured on the bench, 115200 8N1")


def uart_lost_byte():
    ev = [
        {"at": "00:00:01.000", "type": "uart_rx", "data": "STA"},
        {"at": "00:00:01.002", "type": "uart_rx", "data": "T", "at_yield": 5},
        {"at": "00:00:01.003", "type": "uart_rx", "data": "\r"},
        {"at": "00:00:02.000", "type": "uart_rx", "data": "GET 2\r"},
    ]
    return scen("uart_lost_byte", "uart", "4s", ev,
                note="the T arrives while the main loop is between reading and writing the byte counter")


def powercut_sweep(rng):
    ev = []
    for at in range(500, 80000, 5000):  # the docking station re-sends the period every 5 s (config keep-alive)
        ev.append({"at": hms(at), "type": "uart_rx", "data": "SET PERIOD 2\r"})
    for at in range(3700, 80000, 5000):
        ev.append({"at": hms(at), "type": "temp", "temp_c": cold_room(rng, at * 37)})
    ev.append({"at": "00:01:25.000", "type": "uart_rx", "data": "GET ALL\r"})
    ev.sort(key=lambda e: e["at"])
    return scen("powercut_sweep_2s", "field", "90s", ev,
                note="2 s period, the docking station re-sends SET PERIOD every 5 s; ~40 records in 90 s")


def brownout(rng):
    ev = [{"at": "00:00:00.500", "type": "uart_rx", "data": "SET PERIOD 2\r"}]
    for at in range(3000, 40000, 3000):
        ev.append({"at": hms(at), "type": "temp", "temp_c": cold_room(rng, at * 41)})
    ev.append({"at": "00:00:20.002", "type": "power_cut", "off_ms": 800})
    ev.append({"at": "00:00:21.000", "type": "uart_rx", "data": "SET PERIOD 2\r"})
    ev.append({"at": "00:00:38.000", "type": "uart_rx", "data": "GET ALL\r"})
    ev.append({"at": "00:00:39.000", "type": "uart_rx", "data": "STAT\r"})
    ev.sort(key=lambda e: e["at"])
    return scen("brownout_unit0311", "field", "40s", ev,
                note="reconstructed from unit 0311 (returned 2025-05): supply dip during the forklift charge")


def field_0172(rng):
    """300 events, ~25 min of a docking session + cold room. The CLR '\\r' lands in the pass that writes dw1 of record
    21 (period 30 s set at the start)."""
    ev = []
    ev.append({"at": hms(1200), "type": "uart_rx", "data": "SET PERIOD 30\r"})
    clr_at = 30000 * 21 - 2
    ev.append({"at": hms(clr_at), "type": "uart_rx", "data": "CLR\r"})
    busy = {clr_at + i for i in range(-60, 60)}
    t = 4000
    while len(ev) < 300 and t < 1540000:
        r = rng.random()
        t += rng.randint(1500, 6500)
        if t in busy or (t % 30000) < 30 or (t % 30000) > 29990:
            continue
        if r < 0.38:
            ev.append({"at": hms(t), "type": "temp", "temp_c": cold_room(rng, t, 3.9)})
        elif r < 0.62:
            ev.append({"at": hms(t), "type": "uart_rx", "data": rng.choice(["GET 10\r", "STAT\r", "GET 3\r", "GET 1\r"])})
        elif r < 0.80:
            ev.append({"at": hms(t), "type": "dma_done", "mv": rng.randint(2961, 3020)})
        else:
            ev.append({"at": hms(t), "type": "button"})
    ev = ev[:300]
    ev.sort(key=lambda e: e["at"])
    return scen("field_sn0172_2025-05-28", "field", "26min", ev, rtc=1748415600, temp=3.9, batt=2998,
                note="rebuilt with rtt2scen.py from the docking-station serial log and the RTT log of unit SN0172 (returned 2025-05-28)")


def wrap_49d(rng):
    ev = [{"at": "00:00:00.500", "type": "uart_rx", "data": "SET PERIOD 1\r"}]
    ev.append({"at": "00:00:04.997", "type": "uart_rx", "data": "GET 3\r"})
    ev.append({"at": "00:00:09.000", "type": "uart_rx", "data": "GET 3\r"})
    for at in (2500, 7500):
        ev.append({"at": hms(at), "type": "temp", "temp_c": cold_room(rng, at)})
    ev.sort(key=lambda e: e["at"])
    return scen("wrap_49d_uptime", "uart_fix", "12s", ev, start_tick=4294962296,
                note="logger up for 49.7 days: the tick wraps 5 s in; a command is typed across the wrap")


def v1_files(rng):
    out = {}
    ev = [{"t": 60000, "ev": "button"}, {"t": 60000, "ev": "adc", "v": 2994}, {"t": 95000, "ev": "temp", "v": 512},
          {"t": 120000, "ev": "button"}, {"t": 180000, "ev": "adc", "v": 2990}]
    out["button_storm_2024_04.json"] = {"name": "button_storm", "fw": "basic", "length_ms": 200000, "rtc": 1712052000,
                                        "temp": 480, "batt": 3005, "events": ev}
    ev = [{"t": 1500, "ev": "uart", "v": "STAT\r"}, {"t": 4000, "ev": "uart", "v": "SET PERIOD 20\r"},
          {"t": 61000, "ev": "uart", "v": "GET 2\r"}, {"t": 70000, "ev": "temp", "v": 455},
          {"t": 99000, "ev": "uart", "v": "GET ALL\r"}]
    out["docking_2024_05.json"] = {"name": "docking", "fw": "uart_fix", "length_ms": 100000, "rtc": 1715068800, "temp": 470,
                                   "batt": 3010, "events": ev}
    ev = []
    for i in range(1, 11):
        ev.append({"t": i * 50000 + 333, "ev": "temp", "v": int(round(cold_room(rng, i * 50000) * 100))})
    ev.append({"t": 300000, "ev": "adc", "v": 2970})
    ev.append({"t": 300000, "ev": "button"})
    out["bench_2024_03.json"] = {"name": "bench", "fw": "basic", "length_ms": 600000, "rtc": 1709715600, "temp": 460, "batt": 3011,
                                 "events": ev}
    return out


def ci_one(rng, i):
    ev = [{"at": hms(300), "type": "uart_rx", "data": "SET PERIOD %d\r" % rng.choice([1, 2, 3, 5])}]
    t = 600
    while t < 19000:
        t += rng.randint(200, 2500)
        r = rng.random()
        if r < 0.4:
            ev.append({"at": hms(t), "type": "temp", "temp_c": round(rng.uniform(2.0, 8.0), 2)})
        elif r < 0.65:
            ev.append({"at": hms(t), "type": "uart_rx", "data": rng.choice(["GET 3\r", "STAT\r", "GET ALL\r", "GET 1\r"])})
        elif r < 0.85:
            ev.append({"at": hms(t), "type": "button"})
        else:
            ev.append({"at": hms(t), "type": "dma_done", "mv": rng.randint(2950, 3030)})
    return scen("ci_%04d" % i, rng.choice(["uart_fix", "field_v2", "basic"]), "20s", ev,
                priorities="cube/logger_l476.ioc")


V1_README = """Scenario files from the 2024 bench scripts (format 1, before the priorities field existed).

  name        free text
  fw          build name (logger-fw/variants/<fw>.list)
  length_ms   run length in ms (last tick included)
  rtc         RTC at power-on, unix seconds (UTC)
  temp        initial TMP117 reading in 0.01 degC (480 = 4.80 degC)
  batt        initial battery in mV
  events      list of {"t": ms after power-on, "ev": "temp"|"button"|"adc"|"uart"|"power", "v": value}
              temp v = 0.01 degC, adc v = mV (DMA done), uart v = bytes (1 ms apart), power v = off time in ms

No priorities: the old bench runner treated every interrupt as equal, which is the NVIC reset state.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    ap.add_argument("--ci", action="store_true")
    a = ap.parse_args()
    S = os.path.join(a.assets, "samples", "scen")
    C = os.path.join(a.assets, "check_inputs")
    rng = random.Random(4171)
    dump(os.path.join(S, "basic.json"), basic(rng))
    dump(os.path.join(S, "broken_times.json"), broken())
    dump(os.path.join(S, "cold_room2_door.json"), two_hours(rng))
    dump(os.path.join(S, "same_tick.json"), same_tick())
    dump(os.path.join(S, "day_mix.json"), day_mix(rng))
    dump(os.path.join(S, "uart_burst.json"), uart_burst())
    dump(os.path.join(S, "powercut_sweep.json"), powercut_sweep(rng))
    dump(os.path.join(S, "brownout_0311.json"), brownout(rng))
    dump(os.path.join(S, "field_0172.json"), field_0172(random.Random(172)))
    dump(os.path.join(S, "wrap_49d.json"), wrap_49d(rng))
    for name, obj in v1_files(random.Random(2024)).items():
        dump(os.path.join(S, "v1", name), obj)
    with open(os.path.join(S, "v1", "README.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(V1_README)
    # hidden check-time inputs (never staged)
    dump(os.path.join(C, "uart_lost_byte.json"), uart_lost_byte())
    np = same_tick()
    del np["priorities"]
    np["name"] = "same_tick_bench_noprio"
    dump(os.path.join(C, "same_tick_noprio.json"), np)
    tm = scen("time_formats", "basic", "3min", [
        {"at": "00:00:01.250", "type": "temp", "temp_c": 4.4},
        {"at": "2.5s", "type": "button"},
        {"at": "750ms", "type": "dma_done", "mv": 3000},
        {"at": "1min", "type": "temp", "temp_c": 4.6},
        {"at": 90125, "type": "button"},
        {"at": "00:02:00.001", "type": "uart_rx", "data": "STAT\r"},
    ])
    dump(os.path.join(C, "time_formats.json"), tm)
    ci_rng = random.Random(9001)
    ci = [ci_one(ci_rng, i) for i in range(1, 2001)]
    if a.ci:
        for i, obj in enumerate(ci, 1):
            dump(os.path.join(S, "ci", "ci_%04d.json" % i), obj)
    # check-time copy of ci_0137 with one temperature changed by 0.01 degC (the digest must change)
    changed = json.loads(json.dumps(ci[136]))
    for e in changed["events"]:
        if e["type"] == "temp":
            e["temp_c"] = round(e["temp_c"] + 0.01, 2)
            break
    dump(os.path.join(C, "ci_0137.json"), changed)


if __name__ == "__main__":
    main()
