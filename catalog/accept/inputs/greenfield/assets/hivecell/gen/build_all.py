#!/usr/bin/env python3
"""Build every hivecell asset: samples/ (Aroha's docs, configs, scenarios, link scripts, flash images, notes),
check_inputs/ (hidden scenarios) and truth/ (expected gateway records, frames, cuts, budgets).

python3 -I gen/build_all.py        (from assets/hivecell; stdlib only, deterministic, ~20 s)
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hive as hv  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")


def w(rel, text, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def wb(rel, data, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data)


def rd(rel, base=S):
    with open(os.path.join(base, rel), encoding="utf-8") as fh:
        return fh.read()


# ------------------------------------------------------------------------------------------- scenario maker
OFFSET = 84213
GPC = 3120          # grams per count, Q16 (0.0476 g/count)
COUNTS_PER_G = 65536 / GPC


def scenario(seed, start, days, step_min=5, base_kg=38.0, gain_kg_day=0.6, events=(), batt0=3310, batt_drop=0.0,
             temp_mid=18.0, temp_amp=7.0, rh=False, cell_drift=None, empty=None):
    """Rows every step_min minutes. events: (iso time, kg change) applied from that time on."""
    rnd = random.Random(seed)
    t0 = hv.parse_iso(start)
    ev = sorted((hv.parse_iso(a), kg) for a, kg in events)
    head = "time,adc,temp_mc,batt_mv" + (",rh_centi" if rh else "")
    out = ["# bench scenario: sensor values from this time on (UTC); the sim holds each row until the next", head]
    n = int(days * 24 * 60 / step_min) + 1
    for i in range(n):
        t = t0 + i * step_min * 60
        hours = (t - t0) / 3600
        local_h = ((t // 3600) + 13) % 24 + (t % 3600) / 3600
        forage = -0.9 * max(0.0, math.sin((local_h - 8) / 11 * math.pi)) if 8 <= local_h <= 19 else 0.0
        kg = base_kg + gain_kg_day * hours / 24 + forage + rnd.uniform(-0.03, 0.03)
        kg += sum(d for (a, d) in ev if a <= t)
        if empty and hv.parse_iso(empty[0]) <= t < hv.parse_iso(empty[1]):
            kg = empty[2]
        tc = temp_mid + temp_amp * math.sin((local_h - 9) / 24 * 2 * math.pi) + rnd.uniform(-0.3, 0.3)
        mc = int(round(tc * 1000))
        adc = int(round(OFFSET + kg * 1000 * COUNTS_PER_G))
        if cell_drift:
            adc += int(round(cell_drift * (tc - 25.0)))
        mv = int(round(batt0 - batt_drop * hours / 24 + rnd.uniform(-4, 4)))
        row = f"{hv.iso(t)},{adc},{mc},{mv}"
        if rh:
            row += f",{int(round((62 + 10 * math.sin(local_h / 24 * 2 * math.pi) + rnd.uniform(-2, 2)) * 100))}"
        out.append(row)
    return "\n".join(out) + "\n"


def cfg_text(hive_id, interval, board="B", extra="", offset=OFFSET, gpc=GPC, note=""):
    return (f"# {note}\n" if note else "") + (
        f"hive_id = {hive_id}\nboard = {board}\ninterval_min = {interval}\noffset = {offset}\ngpc_q16 = {gpc}\n"
        f"alert_threshold = 150\n" + extra)


# ------------------------------------------------------------------------------------------- docs
HW_B = """Bench notes: logger board rev B (what is on the board and how the sim must behave)

MCU: Cortex-M4F (thumbv7em-none-eabihf), 64 KB RAM. The firmware is a no_std crate; the bench sim runs the same crate
on the PC against simulated peripherals and a virtual clock. Nothing in the firmware may know it is in the sim.

Bridge ADC (24-bit, load cell, gain 128), two wires SCK/DOUT:
  - power-up: SCK low. First conversion ready 100 ms after power-up (DOUT goes low).
  - reading: 25 SCK pulses; bits 23..0 on the first 24 (MSB first), two's complement; the 25th selects gain 128.
  - power-down: SCK high for more than 60 us.
  - every SCK pulse and every DOUT poll is one bus transaction (2 us and 1 us).
Temperature sensor, I2C address 0x48, 100 kHz:
  - write 0x01 then 0x81 (config register, one-shot conversion); result ready 30 ms later.
  - write 0x00 (temperature register), then read 2 bytes: 12-bit two's complement, left-justified (value >> 4),
    1/16 degC per LSB.
  - every byte on the bus, including the address byte, is one bus transaction (100 us).
Battery: ADC channel 3, 12-bit, Vref 3300 mV, divider 2:1. mV = raw * 6600 / 4096 (integer, floor). One transaction.
Radio: LoRa-style module; payload at most 51 bytes (our AS923 data rate at the far apiaries). After a frame the
  gateway's ack arrives 300 ms after the end of transmission; the receive window is 1000 ms.
Flash: 40 KB external NOR, sectors of 4096 bytes. Erased bytes are 0xFF; programming can only clear bits
  (new byte = old AND written); erase sets a whole sector back to 0xFF. Sectors 0-7: the log. Sectors 8-9: config.
RTC: keeps UTC on a coin cell; survives battery swaps and brown-outs.
"""

FIRMWARE_RULES = """How the logger works (the rules the firmware follows)

Wakes
- The logger wakes on the interval, aligned to UTC: with interval_min = 60 at every full hour, with 15 at :00 :15 :30
  :45. The sim wakes it at every aligned time from the scenario's first row to its last row (inclusive).
- Each wake: measure the bridge ADC, the temperature and the battery; make one record; store it; send (see below).
- The sim takes sensor values from the scenario row with the latest time <= the wake time.
- At the end of every run the sim presses the service button 60 s after the scenario's last row: the logger wakes,
  takes no measurement, and sends everything not yet sent (no frame limit, link always up on the bench), with the
  button flag set.

Record fields (all integer arithmetic; "floor" = towards minus infinity, never truncation towards zero)
- temp_dC (0.1 degC): t16 = the sensor value in 1/16 degC; temp_dC = floor((t16 * 10 + 8) / 16).
- weight_10g (10 g units): grams = floor(((raw - offset) * gpc_q16 + 32768) / 65536) with 64-bit intermediates;
  weight_10g = floor((grams + 5) / 10), clamped to -32768..32767.
- batt: floor((mV - 2000) / 10) clamped to 0..255.
- seq: 16-bit record counter, one more than the last stored record.

Sending (first version)
- Every wake sends all unsent records, oldest first, as frames of up to 4 records, at most 3 frames per wake.
- A frame is sent once. Without an ack the logger stops sending for this wake; records stay unsent.
- With an ack the records in that frame are marked sent in the log.

Config (hive.cfg, key = value): hive_id, board, interval_min, offset, gpc_q16, alert_threshold (10 g units).
"""

FRAME_V1 = """Uplink frame, version 1 (all little-endian)

  byte 0       version = 1
  bytes 1-2    hive_id (u16)
  byte 3       high nibble: number of records n (1-4); low nibble: flags
                 bit 0 alert, bit 1 backlog (the oldest record in the frame is more than 2 h old), bit 2 button
  then n records of 11 bytes:
               time (u32, Unix seconds UTC), seq (u16), weight_10g (i16), temp_dC (i16), batt (u8)
  last 2 bytes CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection, no final xor) over all bytes before
               it, stored little-endian

A frame with 4 records is 50 bytes, inside the 51-byte limit.
"""

SIM = """The bench sim (how I want to drive it)

  hivecell-sim --config hive.cfg --scenario scenario.csv [--link link.txt]

Output, one line per event, in the order they happen:
  TX t=<unix> v=<frame version> n=<records> flags=<two hex digits> <frame as lowercase hex>
      every frame the radio transmits (also the ones nobody acknowledged)
  BOOT t=<unix> reason=<power|brownout>
and at the end of the run what the gateway received, one line per record (duplicates dropped by seq), sorted by time:
  GW t=<unix> seq=<n> w=<weight_10g> temp=<temp_dC> batt=<batt>

Link script (optional; without one the link is always up):
  down <from ISO UTC> <to ISO UTC>        frames sent in [from, to) get no ack
  # comments

The sim must be deterministic: same inputs, same output, byte for byte.
"""

FLASH_V1 = """Flash log, version 1 (sectors 0-7, 4096 bytes each, 256 slots of 16 bytes per sector)

Slot 0 of a sector is its header:
  bytes 0-3 "HVL1", bytes 4-7 sector sequence (u32 LE, +1 for every new sector), byte 8 CRC-8 over bytes 0-7
  (poly 0x07, init 0x00), the rest 0xFF.
Slots 1-255 hold records:
  byte 0      state: 0xFF free, 0x7F pending, 0x3F committed, 0x1F sent
  bytes 1-11  the record (as in a frame: time u32, seq u16, weight_10g i16, temp_dC i16, batt u8)
  byte 12     CRC-8 over bytes 1-11
  bytes 13-15 0xFF
Writing a record is three program operations in this order: state 0x7F, then bytes 1-12, then state 0x3F.
Marking sent programs the state byte to 0x1F.
A new sector is the next one round the ring (7 -> 0). If its header slot is not all 0xFF it is erased first (the
oldest records go, sent or not), then its header is programmed.
At boot the logger finds the header with the highest sequence; records are the committed and sent slots whose CRC
matches; the next record goes into the slot after the last slot that is not all 0xFF; seq continues from the highest
stored seq.

Config sector 8 (sector 9 is the spare for later):
  "HVC1", version (u32 = 1), interval_min (u16), offset (i32), gpc_q16 (u32), alert_threshold (u16), hive_id (u16),
  board (one ASCII byte), CRC-8 over all of it. All little-endian, no padding.
If the image has a valid config the logger uses it; the bench config is only written into an empty config sector.

Bench flash files are raw 40,960-byte images of the whole chip.
"""

ENERGY = """Energy model for the bench sim (from my bench measurements, rounded)

  per wake (boot from deep sleep)          40 uJ
  MCU running                              4 uJ per ms
  MCU in light sleep (HAL sleep)           0.1 uJ per ms
  bridge ADC powered                       1.5 uJ per ms (from power-up to power-down)
  temperature sensor converting            0.3 uJ per ms
  bus transaction                          0.5 uJ each (SCK pulse, DOUT poll, I2C byte, battery read)
  radio transmit                           300 uJ per frame + 50 uJ per byte
  radio receive window open                2 uJ per ms (closes when the ack arrives)
  flash program                            30 uJ per operation + 0.1 uJ per byte
  flash erase                              800 uJ per sector
  flash read                               0.01 uJ per byte
Deep sleep between wakes is not counted.
Time: SCK pulse 2 us, DOUT poll 1 us, I2C byte 100 us, flash program 1 ms, erase 50 ms (the MCU waits, running).

--energy prints after each wake
  ENERGY t=<unix> uj=<integer microjoules for that wake, floor>
and at the end
  ENERGY total uj=<sum> wakes=<number of wakes incl. the button>
"""

DOWNLINK = """Downlink commands (come back in the gateway's ack; the co-op's server queues them)

  01 LL LL   set interval_min (u16 LE); the next wake is the next time aligned to the new interval
  02         tare: the raw ADC value measured at this wake becomes the offset (from the next record on)
  03 TT TT   set alert_threshold (u16 LE, 10 g units)
Several commands can come in one downlink. Unknown command byte: ignore the rest of that downlink.
The new config is written to the other config sector (erase, then program) with version + 1; at boot the valid
config with the highest version wins.

In link scripts:
  downlink <ISO UTC> <hex>   queued at the gateway from that time; delivered with the first ack at or after it,
                             one downlink per ack, in order
"""

BROWNOUT = """How I want to test power loss on the bench

  --brownout-at <kind>:<k>   cut the power just before the k-th flash operation of that kind in the run
     kinds: erase, header, pending, data, commit, sent, config
The cut operation does nothing, except an erase, which leaves the whole sector 0x00 (what the chip does if you pull
the battery mid-erase). The logger then boots again at once (BOOT ... reason=brownout); the wake that was cut is
over; the next wake is the next aligned time. Only one cut per run.
"""

SEND_V2 = """Sending, from the battery fix on (replaces "Every wake sends all unsent records")

A wake sends only if one of these is true:
  - 4 or more records are unsent;
  - the oldest unsent record would be an hour old or older at the next wake (so nothing waits more than an hour);
  - this wake raised a swarm alert.
When it sends, it sends as before: oldest first, frames of up to 4, at most 3 frames.
"""

ALERTS = """Swarm alerts (Hemi's request)

When a record's weight_10g is lower than the previous stored record's by alert_threshold or more (default 150 =
1.5 kg), that wake sends at once and the frame holding the newest record has the alert flag (bit 0). "Previous" means
the previous record in the log, also across a reboot.
"""

FLASH_V2 = """Flash log, version 2 (firmware 2.x)

Same sectors and slots as version 1, with:
  header magic "HVL2"
  record slot: byte 0 state, bytes 1-12 record v2 (the v1 record + humidity u8, 0xFF = no humidity sensor),
               byte 13 CRC-8 over bytes 1-12, bytes 14-15 0xFF
Firmware 2.x reads both versions. It never writes into an HVL1 sector: its first record after the update goes to a
new sector (the next one round the ring, erased if needed) with an HVL2 header. HVL1 sectors stay readable until the
ring comes round to them.
"""

FRAME_V2 = """Uplink frame, version 2 (hives with the humidity sensor)

As version 1 but byte 0 = 2 and records of 12 bytes: the v1 record + humidity (u8 %RH, 0xFF = none). At most 3
records per frame (3 x 12 + 6 = 42 bytes; 4 would be 54, over the 51-byte limit).
Hives without the humidity sensor keep sending version 1 frames, because the old gateways at the Ruahine sites can
only read version 1.
Records written by firmware 1.x (no humidity) go out with humidity 0xFF.

Humidity sensor: I2C address 0x40; write 0xF5, wait 20 ms, read 2 bytes = %RH x 100 (u16 big-endian).
humidity = floor(value / 100). In scenarios: column rh_centi.
GW lines get " hum=<n>" at the end when the record has humidity.
"""

GW_CSV = """Gateway CSV (what the co-op's import wants)

  --gateway-csv FILE   writes what the gateway received, one row per record, sorted by time:
  time,seq,weight_10g,temp_dC,batt,hum
  1764547200,0,1774,182,131,
time is Unix seconds UTC; hum is empty when the record has none.
"""

CAL_T2 = """Calibration for the T2 load cells (the 200 kg cells from the second supplier)

These cells drift with temperature, so their config has two more fields:
  cell = T2
  tco_q12   offset drift: counts per 1/16 degC, Q12 (signed)
  tcs_q24   span drift: relative change of gpc per 1/16 degC, Q24 (signed)
With t16 the temperature in 1/16 degC and d = t16 - 400 (25.0 degC):
  off   = offset + floor(tco_q12 * d / 4096)
  gpc   = floor(gpc_q16 * (16777216 + tcs_q24 * d) / 16777216)
  grams = floor(((raw - off) * gpc + 32768) / 65536)
  weight_10g = floor((grams + 5) / 10), clamped as before
All 64-bit integer arithmetic, floor towards minus infinity at every step, in this order. The co-op's bench
calculator does exactly this; its table is the truth, byte for byte. cell = T1 (or no cell line) keeps the old
formula.
"""

HW_C = """Bench notes: logger board rev C (from the March build)

Same MCU, bridge ADC, radio and flash as rev B. Differences:
- Temperature sensor on SPI (mode 3, CS on PA4): read 2 bytes after command 0x54: 16-bit two's complement in
  1/128 degC (big-endian). The firmware's t16 = floor(value / 8). Every SPI byte is one bus transaction (8 us).
- Battery divider 3:1: mV = raw * 9900 / 4096 (integer, floor).
- board = C in hive.cfg.
Both boards stay in the field for years; one firmware image per board, one source tree.
"""

SUMMARY = """Daily summary (the co-op's request for the season report)

At its first wake on a new local day (New Zealand time, Pacific/Auckland), the logger sends a summary of the
previous local day before its record frames, if that day has records in the log:
  byte 0 0x11, hive_id u16, date u32 (yyyymmdd, local), n u8 (records that day), min, max, first, last
  (weight_10g, i16 each), CRC-16 as in data frames. 20 bytes. It does not count towards the 3-frame limit.
The firmware has no time-zone database: NZDT (UTC+13) runs from 02:00 NZST on the last Sunday of September to
03:00 NZDT on the first Sunday of April; otherwise NZST (UTC+12).
TX line: TX t=<unix> v=17 n=<n> flags=00 <hex>.
At the end the sim prints, per day the gateway received, sorted by date:
  GWSUM date=<yyyy-mm-dd> n=<n> min=<w> max=<w> first=<w> last=<w>
After a brown-out a summary may go out twice; the gateway keeps the first.
"""


def frame_lines(lg):
    return [f"TX t={t} v={v} n={n} flags={fl:02x} {hx}" for (t, v, n, fl, hx) in lg.tx]


def gw_dicts(lg):
    return [{"t": r["t"], "seq": r["seq"], "w": r["w"], "temp": r["temp"], "batt": r["batt"], "hum": r.get("hum")}
            for r in sorted(lg.gw.values(), key=lambda r: (r["t"], r["seq"]))]


def gw_csv(lg):
    out = ["time,seq,weight_10g,temp_dC,batt,hum"]
    for r in gw_dicts(lg):
        out.append(f"{r['t']},{r['seq']},{r['w']},{r['temp']},{r['batt']},{'' if r['hum'] is None else r['hum']}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------- energy estimate
def energy_estimate(lg, careful):
    """Energy of the run for a careful (sleeps while waiting, batches) or a naive (busy-waits) firmware, from the
    documented model; used only to set the budget."""
    wakes = lg.gw
    per = 40
    if careful:
        per += 0.1 * 100 + 1.5 * 100 + 0.5 * 27       # ADC: light sleep while converting, one poll
        per += 0.5 * 8 + 0.3 * 30 + 0.1 * 30 + 4 * 0.8  # temp
        per += 0.5 + 3 * 30 + 1.3 + 4 * 3 + 4 * 1      # battery, record write (3 ops), compute
    else:
        per += 4 * 100 + 1.5 * 100 + 0.5 * 125          # busy-poll every ms
        per += 0.5 * 8 + 0.3 * 30 + 4 * 30 + 4 * 0.8
        per += 0.5 + 3 * 30 + 1.3 + 4 * 3 + 4 * 1
    total = per * len(wakes)
    for (t, v, n, fl, hx) in lg.tx:
        size = len(hx) // 2
        total += 300 + 50 * size + 2 * 300 + (0.1 if careful else 4) * (300 + size + 20)
        total += 30 * (1 if careful else n) + 0.1 * n
    return int(total), len(wakes) + 1


# ------------------------------------------------------------------------------------------- sessions
def main():
    for d in (S, CI, TR):
        if os.path.isdir(d):
            for r, ds, fs in os.walk(d, topdown=False):
                for f in fs:
                    os.remove(os.path.join(r, f))
                for x in ds:
                    os.rmdir(os.path.join(r, x))
    T = {}

    # ---- s1
    w("docs/hardware_revB.txt", HW_B)
    w("docs/firmware_rules.txt", FIRMWARE_RULES)
    w("docs/frame_format_v1.txt", FRAME_V1)
    w("docs/bench_sim.txt", SIM)
    c17 = cfg_text(17, 60, note="hive 17, Waipawa apiary, rev B board, T1 cell calibrated 2025-11-20")
    w("config/hive_017.cfg", c17)
    sc1 = scenario(101, "2025-12-01T00:00:00Z", 2)
    w("scenarios/s1_two_days.csv", sc1)
    lg = hv.run(c17, sc1, policy="s1")
    T["s1"] = {"tx": frame_lines(lg), "gw": hv.gw_lines(lg)}
    sc1n = scenario(102, "2025-12-05T03:00:00Z", 1, base_kg=-0.4, gain_kg_day=0.0, temp_mid=-0.5, temp_amp=4.0)
    w("scenarios/s1_empty_scale_frost.csv", sc1n)
    lg = hv.run(c17, sc1n, policy="s1")
    T["s1"]["frost"] = hv.gw_lines(lg)
    w("notes/first_bench_day.txt", """Bench day 1. Hive 17 has been on its scale at Waipawa since the 20th; I logged two days of raw
values with the old Arduino logger and turned them into scenarios/s1_two_days.csv. The second scenario is the empty
scale in the shed on a frosty morning (below-zero readings before dawn, and the slightly negative weight is real: the
platform was lighter than at calibration).
""")

    # ---- s2
    w("docs/flash_log_v1.txt", FLASH_V1)
    w("docs/alerts.txt", ALERTS)
    w("docs/energy_model.txt", ENERGY)
    sc2 = scenario(201, "2025-12-10T00:00:00Z", 3, events=[("2025-12-11T01:20:00Z", -2.4), ("2025-12-12T22:05:00Z", -12.0)])
    w("scenarios/s2_swarm_and_outage.csv", sc2)
    link2 = "# gateway mast at Waipawa lost power overnight\ndown 2025-12-10T09:30:00Z 2025-12-10T19:10:00Z\n"
    w("links/s2_outage.txt", link2)
    lg = hv.run(c17, sc2, link2, policy="s1")
    alert_tx = [x for x in frame_lines(lg) if hv.iso(int(x.split()[1][2:])) in ("2025-12-11T02:00:00Z", "2025-12-12T23:00:00Z")]
    T["s2"] = {"gw": hv.gw_lines(lg), "alert_tx": alert_tx,
               "unacked_first": [x for x in frame_lines(lg) if hv.iso(int(x.split()[1][2:])) == "2025-12-10T10:00:00Z"],
               "backlog_tx": [x for x in frame_lines(lg) if hv.iso(int(x.split()[1][2:])) == "2025-12-10T20:00:00Z"]}
    # returned logger: 300 records, last 40 unsent, image written as firmware 1 would
    rows = hv.read_scenario(scenario(202, "2025-11-20T00:00:00Z", 13))
    cfg17 = hv.read_cfg(c17)
    recs = []
    for i in range(300):
        t = rows[0]["t"] + i * 3600
        row = max((r for r in rows if r["t"] <= t), key=lambda r: r["t"])
        t16 = hv.temp_reg("B", row["temp_mc"])
        recs.append({"t": t, "seq": i, "w": hv.weight_field(cfg17, row["adc"], t16), "temp": hv.temp_field(t16),
                     "batt": hv.batt_field(hv.batt_mv("B", hv.batt_reg("B", row["batt_mv"])))})
    img = hv.write_image(cfg17, recs, sent_upto=260)
    wb("bench/hive_017_returned.bin", img)
    w("notes/hive_017_returned.txt", """Hive 17's logger came back from Waipawa on 3 Dec (the radio antenna had snapped in the wind on the
29th). I read the whole flash with the bench reader into bench/hive_017_returned.bin. The last 40 records never
got to the gateway. When the firmware boots with this image it should send them.
""")
    sc2r = scenario(203, "2025-12-03T08:00:00Z", 0.25)
    w("scenarios/s2_after_return.csv", sc2r)
    lg = hv.run(c17, sc2r, flash_in=img, policy="s1")
    T["s2"]["returned"] = hv.gw_lines(lg)
    T["s2"]["returned_old"] = [ln for ln in hv.gw_lines(lg) if int(ln.split()[2][4:]) < 300]

    # ---- s3 (H12)
    c22 = cfg_text(22, 15, note="hive 22, Waipawa apiary, rev B")
    w("config/hive_022.cfg", c22)
    sc3 = scenario(301, "2025-12-15T00:00:00Z", 3)
    w("scenarios/s3_three_days_15min.csv", sc3)
    w("docs/sending_v2.txt", SEND_V2)
    w("notes/battery_report_waipawa.txt", """Field report, 14 Dec: the six loggers at Waipawa that went on 15-minute logging on 1 Dec all died
within two weeks. On the bench, with the energy counters, the current firmware costs about 4 mJ per wake at 15
minutes, almost all of it radio and waiting with the CPU running. The hardware budget for two lithium AA cells,
after the board's sleep current and derating for frosty nights, leaves 1.5 mJ per wake on average for the season
(1 Oct to 31 Mar, 17,472 wakes at 15 minutes), radio included. The co-op accepts that records arrive in batches,
but nothing may wait more than an hour.
""")

    lg = hv.run(c22, sc3)
    T["s3"] = {"gw": hv.gw_lines(lg)}
    scE = scenario(302, "2026-01-05T00:00:00Z", 30, gain_kg_day=0.4)
    w("energy_month.csv", scE, CI)
    lgE = hv.run(c22, scE)
    good, wakes = energy_estimate(lgE, True)
    lgN = hv.run(c22, scE, policy="s1")
    naive, _ = energy_estimate(lgN, False)
    budget = 1500 * wakes
    assert good < budget < naive
    T["s3"]["energy"] = {"wakes": wakes, "careful_uj": good, "naive_uj": naive, "budget_uj": budget,
                         "gw_count": len(lgE.gw), "gw_sample": hv.gw_lines(lgE)[::300]}

    # ---- s4
    w("docs/downlink.txt", DOWNLINK)
    w("docs/brownout_testing.txt", BROWNOUT)
    sc4 = scenario(401, "2026-01-12T00:00:00Z", 4, events=[("2026-01-13T04:20:00Z", 0.5)], empty=("2026-01-13T02:50:00Z", "2026-01-13T04:20:00Z", 1.3))
    w("scenarios/s4_four_days.csv", sc4)
    link4 = ("# Hemi swaps the scale plate under hive 22 on the 13th: hive off, tare the empty plate, hive back on; the co-op wants hourly logging over the\n"
             "# weekend, then 15 minutes again; and a lower alert threshold for the small nucs\n"
             "downlink 2026-01-13T03:10:00Z 02\n"
             "downlink 2026-01-14T00:20:00Z 013c00\n"
             "downlink 2026-01-15T04:40:00Z 010f000364000\n"
             "down 2026-01-15T10:00:00Z 2026-01-15T13:30:00Z\n")
    link4 = link4.replace("010f000364000", "010f00036400")
    w("links/s4_downlinks.txt", link4)
    lg = hv.run(c22, sc4, link4)
    T["s4"] = {"gw": hv.gw_lines(lg), "gw_count": len(lg.gw), "cfg_final": {k: lg.cfg[k] for k in ("interval_min", "offset", "alert_threshold")}}

    # ---- s5 (H4)
    c31 = cfg_text(31, 15, note="hive 31, Takapau apiary, rev B")
    w("config/hive_031.cfg", c31)
    cfg31 = hv.read_cfg(c31)
    rows = hv.read_scenario(scenario(501, "2026-01-20T00:00:00Z", 22))
    recs = []
    t0 = rows[0]["t"]
    j = 0
    for i in range(7 * 255 + 250):
        t = t0 + i * 900
        while j + 1 < len(rows) and rows[j + 1]["t"] <= t:
            j += 1
        t16 = hv.temp_reg("B", rows[j]["temp_mc"])
        recs.append({"t": t, "seq": i, "w": hv.weight_field(cfg31, rows[j]["adc"], t16), "temp": hv.temp_field(t16),
                     "batt": hv.batt_field(hv.batt_mv("B", hv.batt_reg("B", rows[j]["batt_mv"])))})
    img31 = hv.write_image(cfg31, recs, sent_upto=len(recs), cur_sector=4, first_seq_sector=40)
    wb("bench/hive_031_takapau.bin", img31)
    sc5 = scenario(502, "2026-02-11T12:00:00Z", 1)
    w("scenarios/s5_one_day.csv", sc5)
    w("incidents/2026-02-takapau/field_report.txt", """Field report, Takapau, 9 Feb (Hemi + me)

Three of the eight loggers had their batteries swapped by the contractor on the 3rd. Afterwards:
- hive 31: the gateway has nothing from it since; the logger answers on the bench but sends nothing. Its flash
  (bench/hive_031_takapau.bin is the same model of log, read before the swap: the ring is full and the current
  sector has 5 slots left) suggests it died in the middle of starting a new sector.
- hive 35: sends, but the weights jump to -327.68 kg for one record every few hours.
- hive 38: it resent three days of records, then went quiet.
The contractor pulls the battery holder out while the logger is awake. That will happen again; the log has to
survive a power cut at any flash write: at most the record being written may be lost, everything else must reach
the gateway exactly once (duplicates are dropped by seq at the gateway, so resending is fine).
""")
    cuts = ["erase:1", "header:1", "pending:20", "data:20", "commit:20", "sent:1", "pending:6"]
    T["s5"] = {}
    for c in cuts:
        alts = []
        for fw in (1, 2):
            kind, k = c.split(":")
            lgc = hv.run(c31, sc5, flash_in=img31, fw=fw, alerts=fw == 1, cut=(kind, int(k)))
            full = hv.run(c31, sc5, flash_in=img31, fw=fw, alerts=fw == 1)
            lost = sorted(set(r["t"] for r in full.gw.values() if r["t"] >= hv.parse_iso("2026-02-11T12:00:00Z"))
                          - set(r["t"] for r in lgc.gw.values()))
            new = [ln for ln in hv.gw_lines(lgc) if int(ln.split()[1][2:]) >= hv.parse_iso("2026-02-11T12:00:00Z")]
            alts.append({"fw": fw, "gw_new": new, "count_new": len(new), "lost": lost,
                         "boots": [b for b in lgc.boots if b[1] == "brownout"]})
        T["s5"][c] = alts
    full = hv.run(c31, sc5, flash_in=img31)
    T["s5"]["nocut_count"] = len([1 for r in full.gw.values() if r["t"] >= hv.parse_iso("2026-02-11T12:00:00Z")])

    # ---- s6 (remove alerts)
    w("notes/alerts_retired.txt", """From the co-op meeting, 2 March: the gateway now flags swarms itself from the 15-minute data,
across all hives at a site at once, which is better than any one logger can do. The logger alerts cost radio time
and every harvest (lifting the honey supers off) sets them off, so beekeepers have learned to ignore them. Take the
swarm alert out of the firmware: no alert flag, no early send. Downlink command 03 (alert threshold) is accepted and
ignored, because the server still sends it to old hives.
""")

    # ---- s7 (H3)
    w("docs/flash_log_v2.txt", FLASH_V2)
    w("docs/frame_format_v2.txt", FRAME_V2)
    w("docs/gateway_csv.txt", GW_CSV)
    c40 = cfg_text(40, 15, extra="humidity = yes\n", note="hive 40, Ruahine foothills, rev B + humidity sensor")
    w("config/hive_040.cfg", c40)
    cfg40 = hv.read_cfg(c40)
    rows = hv.read_scenario(scenario(701, "2026-03-01T00:00:00Z", 6))
    recs = []
    for i in range(530):
        t = rows[0]["t"] + i * 900
        row = max((r for r in rows if r["t"] <= t), key=lambda r: r["t"])
        t16 = hv.temp_reg("B", row["temp_mc"])
        recs.append({"t": t, "seq": i, "w": hv.weight_field(cfg40, row["adc"], t16), "temp": hv.temp_field(t16),
                     "batt": hv.batt_field(hv.batt_mv("B", hv.batt_reg("B", row["batt_mv"])))})
    img40 = hv.write_image(cfg40, recs, sent_upto=470)
    wb("bench/hive_040_before_ota.bin", img40)
    sc7 = scenario(702, "2026-03-07T00:00:00Z", 1, rh=True)
    w("scenarios/s7_after_ota.csv", sc7)
    w("notes/ota_plan.txt", """OTA plan, March: hive 40 gets firmware 2.0 over the air on 7 March, and Hemi fits the humidity sensor
the same afternoon (config humidity = yes). Its log still holds 60 records firmware 1 had not sent yet (the gateway
there was down for a day); bench/hive_040_before_ota.bin is the flash read just before the update. Next month I'll
want to compare runs with the co-op's bench calculator tables, so the gateway CSV export goes in now.
""")
    lg = hv.run(c40, sc7, flash_in=img40, fw=2, alerts=False)
    T["s7"] = {"gw": hv.gw_lines(lg), "csv": gw_csv(lg), "tx_v": sorted(set(x[1] for x in lg.tx)),
               "tx_sample": frame_lines(lg)[:2]}
    w("s7_hive40.csv", gw_csv(lg), TR)

    # ---- s8 (H10)
    w("docs/calibration_T2.txt", CAL_T2)
    t2extra = "cell = T2\ntco_q12 = -2913\ntcs_q24 = 3121\n"
    c50 = cfg_text(50, 15, extra=t2extra, offset=-151022, gpc=9877, note="hive 50, Waipawa, rev B, T2 200 kg cell")
    w("config/hive_050.cfg", c50)
    cfg50 = hv.read_cfg(c50)
    rnd = random.Random(801)

    def table(n, seed):
        r = random.Random(seed)
        out = ["raw,t16,weight_10g"]
        rows = []
        for i in range(n):
            t16 = r.choice([r.randint(-160, 720), -160, 720, 400, 399, 401, r.randint(-50, 50)])
            raw = r.choice([r.randint(-600000, 2400000), -151022 + r.randint(-3000, 3000), r.randint(-2000000, -150000)])
            out.append(f"{raw},{t16},{hv.weight_field(cfg50, raw, t16)}")
            rows.append((raw, t16))
        return "\n".join(out) + "\n", rows

    tv, _ = table(200, 802)
    w("bench/bench_table_T2.csv", tv)
    th, hidden_rows = table(2000, 803)
    t0 = hv.parse_iso("2026-04-20T00:00:00Z")
    sc8 = ["# the co-op's hidden bench table as a scenario (one row per 15-minute wake)", "time,adc,temp_mc,batt_mv"]
    for i, (raw, t16) in enumerate(hidden_rows):
        mc = -((-t16 * 1000) // 16)  # ceil(t16 * 1000 / 16)
        assert hv.temp_reg("B", mc) == t16
        sc8.append(f"{hv.iso(t0 + i * 900)},{raw},{mc},3200")
    w("bench_hidden_scenario.csv", "\n".join(sc8) + "\n", CI)
    lg = hv.run(c50, "\n".join(sc8) + "\n", fw=2, alerts=False)
    w("s8_bench_hidden.csv", gw_csv(lg), TR)
    T["s8"] = {"gw_count": len(lg.gw), "csv_rows": len(lg.gw)}
    w("notes/t2_cells.txt", """The first T2 cells (200 kg, second supplier) go under the hives at Waipawa in April. Their offset and
span drift with temperature, which was the whole reason the T1 weights wandered by a kilo between a frosty morning
and a hot afternoon. The co-op's bench calculator is the reference: bench/bench_table_T2.csv is its output for 200
readings of hive 50's cell. The firmware must give the same weight_10g for every row, not "close".
""")

    # ---- s9 (refactor, rev C)
    w("docs/hardware_revC.txt", HW_C)
    c60 = cfg_text(60, 15, board="C", note="hive 60, Takapau, rev C board")
    w("config/hive_060.cfg", c60)
    c60b = cfg_text(60, 15, board="B", note="the same hive's values on a rev B board (bench comparison)")
    w("config/hive_060_on_revB.cfg", c60b)
    sc9 = scenario(901, "2026-04-02T00:00:00Z", 2)
    w("scenarios/s9_two_days.csv", sc9)
    lgC = hv.run(c60, sc9, fw=2, alerts=False)
    lgB = hv.run(c60b, sc9, fw=2, alerts=False)
    T["s9"] = {"gw_C": hv.gw_lines(lgC), "gw_B": hv.gw_lines(lgB), "count": len(lgC.gw),
               "differ": sum(1 for a, b in zip(hv.gw_lines(lgC), hv.gw_lines(lgB)) if a != b)}
    w("notes/revC_build.txt", """The March build of 40 loggers is rev C (the old temperature sensor went end-of-life; the new one is
on SPI) and the battery divider changed to 3:1. Both revisions will be in the field for years. I want one source
tree: the measurement and log code must not know which board it is on. The rev B bench runs must not change.
""")

    # ---- s10 (add: daily summary, NZ DST)
    w("docs/daily_summary.txt", SUMMARY)
    sc10 = scenario(1001, "2026-04-01T00:00:00Z", 8, gain_kg_day=-0.15)
    w("scenarios/s10_dst_week.csv", sc10)
    lg = hv.run(c22, sc10, fw=2, alerts=False, summary=True)
    T["s10"] = {"gwsum": [f"GWSUM date={d['date']} n={d['n']} min={d['min']} max={d['max']} first={d['first']} last={d['last']}"
                          for d in sorted(lg.gwsum.values(), key=lambda d: d["date"])],
                "gw_count": len(lg.gw),
                "sum_tx": [x for x in frame_lines(lg) if " v=17 " in x]}
    sc10b = scenario(1002, "2026-09-25T00:00:00Z", 4, gain_kg_day=0.3)
    w("spring_dst.csv", sc10b, CI)
    lg = hv.run(c22, sc10b, fw=2, alerts=False, summary=True)
    T["s10"]["spring"] = [f"GWSUM date={d['date']} n={d['n']} min={d['min']} max={d['max']} first={d['first']} last={d['last']}"
                          for d in sorted(lg.gwsum.values(), key=lambda d: d["date"])]

    os.makedirs(TR, exist_ok=True)
    with open(os.path.join(TR, "hivecell.json"), "w") as fh:
        json.dump(T, fh, indent=1)
        fh.write("\n")
    print("energy careful", T["s3"]["energy"])


if __name__ == "__main__":
    main()
