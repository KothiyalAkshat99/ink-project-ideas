#!/usr/bin/env python3
"""Generate every shoreline asset (stdlib only, deterministic). Hand-written 2026-12-14 (next50 carding pass, w3).

Writes samples/ (voyage files, link profiles, loss traces, shore captures, Hernan's notes), check_inputs/ and
truth/shoreline.json. Everything is fictional: the foundation, the ships, the crew and the satellite service.
Usage: python3 -I gen/build_all.py
"""
import hashlib, json, os, random, struct, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"


def put(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    return p


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rbytes(tag, n):
    return hashlib.shake_256(tag.encode()).digest(n)


# ----------------------------------------------------------------------------------------------- notes (Hernán)
LINK_NOTE = """Simulated satellite link -- what I want the simulator to do (H. Aravena, Valparaíso)

I have no root on the ship's laptop and I want runs I can repeat to the byte, so: no tc/netem, no real sockets in the
tests. The simulator owns a virtual clock in seconds (start at 0.000 for every run unless I give a start time) and
both ends of the transfer run against it in the same process.

Link profile file (links/*.link), one setting per line, '#' starts a comment:
  up_kbps <n>       ship -> shore rate, kbit/s (1 kbit = 1000 bit)
  down_kbps <n>     shore -> ship rate
  delay_ms <n>      one-way propagation delay, both directions
  queue_bytes <n>   bytes the modem can hold waiting to be sent, per direction
  outage <a> <b>    no datagram gets through between virtual seconds a and b (both directions); may repeat
Every datagram costs its own length plus 28 bytes (IP + UDP) on the link.

Per direction, a datagram handed to the link at virtual time t:
  1. if the bytes already waiting in the queue (accepted but not yet started on the link) plus this datagram's
     wire size are more than queue_bytes, it is dropped (queue drop);
  2. otherwise it is accepted and numbered n = 0, 1, 2, ... (separate counter per direction, accepted datagrams
     only); it starts going out at max(t, end of the previous datagram on that direction), takes
     wire_size * 8 / rate seconds, and arrives delay_ms after it finishes;
  3. if the loss trace has a 1 at position n (modulo the trace length) for that direction, it never arrives
     (link drop); if it starts or would arrive inside an outage window it never arrives (outage drop).

Loss trace file (links/*.trace): sections '[up]' and '[down]', each a string of 0/1 characters (whitespace and
'#' comments ignored). A 1 means the n-th accepted datagram in that direction is lost. If a run sends more datagrams
than the trace has, it wraps around. A link run without a trace loses nothing.

At the end of every simulated run print one line I can grep, key=value separated by spaces:
  virtual_s=<seconds, 3 decimals> data_bytes_sent=<DATA payload bytes, retransmissions included>
  retransmitted_bytes=<DATA payload bytes sent more than once> parity_bytes=<parity payload bytes>
  link_bytes_up=<wire bytes accepted, ship->shore> link_bytes_down=<same, shore->ship>
  link_drops=<n> queue_drops=<n> outage_drops=<n>
"""

LINKS = {
    "vsat.link": "# Ku-band VSAT plan of the Cormorán (measured off Valparaíso, Sept 2025)\nup_kbps 2048\ndown_kbps 4096\ndelay_ms 300\nqueue_bytes 98304\n",
    "fjords.link": "# Canal Messier, Sept 2025: the satellite sits low in the north and the mountains cut it off\n"
                   "up_kbps 2048\ndown_kbps 4096\ndelay_ms 300\nqueue_bytes 98304\noutage 8.0 70.0\n",
    "rainfade.link": "# squall line off Chiloé, 14 Sept 2025: two full fades on top of the bursts in rainfade.trace\n"
                     "up_kbps 2048\ndown_kbps 4096\ndelay_ms 300\nqueue_bytes 98304\noutage 6.0 10.0\noutage 14.0 18.5\n",
}


def trace_iid(p, n, seed):
    r = random.Random(seed)
    return "".join("1" if r.random() < p else "0" for _ in range(n))


def trace_ge(n, seed, pg=0.005, pb=0.5, g2b=0.002, b2g=0.03):
    r = random.Random(seed)
    bad, out = False, []
    for _ in range(n):
        bad = (r.random() < g2b) if not bad else (r.random() >= b2g)
        out.append("1" if r.random() < (pb if bad else pg) else "0")
    return "".join(out)


def trace_text(title, up, down):
    def wrap(s):
        return "\n".join(s[i:i + 64] for i in range(0, len(s), 64))
    return f"# {title}\n[up]\n{wrap(up)}\n[down]\n{wrap(down)}\n"


# ----------------------------------------------------------------------------------------------- wire format v1
WIRE_V1 = """Cormorán file link, wire format v1 (H. Aravena). All integers big-endian.

Every datagram starts with a 12-byte header:
  0  2  magic "SH" (0x53 0x48)
  2  1  version = 1
  3  1  type
  4  4  transfer id (chosen by the sender, random)
  8  4  seq (meaning depends on type)

type 1 HELLO     sender -> receiver, seq 0. Payload: size u32, chunk u16, flags u8 (bit 0 = parity on),
                 group u8 (parity group size k), name_len u8, name (UTF-8, NFC), sha256 of the file (32 bytes)
type 2 HELLO_ACK receiver -> sender, seq 0. Payload: status u8 (0 = new, 1 = resuming, 2 = version not supported),
                 have u32 (chunks the receiver already holds)
type 3 DATA      seq = chunk index; payload = the chunk (chunk bytes, the last one may be shorter)
type 4 PARITY    seq = group index g; payload = XOR of chunks g*k .. g*k+k-1, each zero-padded to chunk bytes
type 5 ACK       seq = cumulative: every chunk below seq is held; payload = 8 bytes, bit i (most significant bit of
                 byte 0 first) set if chunk seq+1+i is held
type 6 FIN       sender -> receiver, seq = number of chunks
type 7 FIN_ACK   receiver -> sender, seq = number of chunks, payload status u8 (0 = sha256 matches, 1 = mismatch)

Chunk size is 1024 unless HELLO says otherwise. A receiver that gets a HELLO with a version it does not speak
answers HELLO_ACK status 2 in the version it does speak.
"""

WIRE_V2 = """Wire format v2 (H. Aravena, after the shore PC upgrade discussion). Same header, version = 2.

Changes from v1:
  HELLO payload: size u64 (the voyage video is 6.1 GB), chunk u16, flags u8, group u8, name_len u8, name,
                 sha256 (32 bytes), then TLV fields to the end of the datagram: type u8, len u16, value.
                 TLV 1 = mtime, u64 seconds since 1970 UTC; TLV 2 = class, u8 (0 weather, 1 log, 2 mail).
                 Unknown TLV types must be skipped, not refused -- I want room to grow.
  HELLO_ACK payload: status u8, have u64, then TLVs (none defined yet).
  Everything else as v1 (seq stays u32: 2^32 chunks of 1 KB is plenty).

The shore station PC still runs the v1 program and will for months: the ship has to keep receiving from it and
sending to it. A v1 HELLO gets a v1 answer and the transfer continues in v1.

Capture files (captures/*.slcap), so I can feed recorded traffic into the receiver at the shore or on board:
  first line '# slcap 1'; then one datagram per line: <virtual ms> <S>R or R>S> <hex bytes>
  S>R = sender to receiver, R>S = receiver to sender. Other '#' lines are comments.
"""

SHORE_V1_NOTE = """Recorded on board, 8 Sept 2025, 08:00 UTC: the shore station (still on v1) sending the morning
weather bulletin. The recording is what reached the ship (lost datagrams are simply absent), with the ship's v1
answers as R>S lines. The parity packets were on. File: parte_meteo_2025-09-08.txt.
"""

# --------------------------------------------------------------------------------------- v1/v2 packet builders
def hdr(ver, typ, tid, seq):
    return b"SH" + bytes([ver, typ]) + struct.pack(">II", tid, seq)


def hello_v1(tid, size, chunk, flags, k, name, digest):
    nb = unicodedata.normalize("NFC", name).encode()
    return hdr(1, 1, tid, 0) + struct.pack(">IHBBB", size, chunk, flags, k, len(nb)) + nb + digest


def hello_v2(tid, size, chunk, flags, k, name, digest, tlvs):
    nb = unicodedata.normalize("NFC", name).encode()
    t = b"".join(bytes([ty]) + struct.pack(">H", len(v)) + v for ty, v in tlvs)
    return hdr(2, 1, tid, 0) + struct.pack(">QHBBB", size, chunk, flags, k, len(nb)) + nb + digest + t


def ack(ver, tid, chunks_held, nch):
    cum = 0
    while cum < nch and cum in chunks_held:
        cum += 1
    bits = 0
    for i in range(64):
        if cum + 1 + i in chunks_held:
            bits |= 1 << (63 - i)
    return hdr(ver, 5, tid, cum) + struct.pack(">Q", bits)


def capture(ver, data, name, tid, seed, loss, k=8, chunk=1024, tlvs=None, parity=True):
    """A plausible recording at the receiver: first pass with losses, parity, acks, a duplicate, a reorder,
    then retransmissions until everything is held, FIN, FIN_ACK."""
    r = random.Random(seed)
    nch = (len(data) + chunk - 1) // chunk
    chunks = [data[i * chunk:(i + 1) * chunk] for i in range(nch)]
    digest = hashlib.sha256(data).digest()
    flags = 1 if parity else 0
    lines, t = [], 0.0
    hello = hello_v1(tid, len(data), chunk, flags, k, name, digest) if ver == 1 else \
        hello_v2(tid, len(data), chunk, flags, k, name, digest, tlvs or [])
    lines.append((t, "S>R", hello))
    t += 600
    lines.append((t, "R>S", hdr(ver, 2, tid, 0) + (struct.pack(">BI", 0, 0) if ver == 1 else struct.pack(">BQ", 0, 0))))
    held, sent = set(), []
    step = (chunk + 40) * 8 / 4096.0  # ms per datagram at 4096 kbit/s
    t += 300
    order = list(range(nch))
    for i in range(0, nch - 3, 97):  # a few swapped neighbours (reordering on the shore LAN)
        order[i], order[i + 1] = order[i + 1], order[i]
    for idx in order:
        t += step
        if r.random() >= loss:
            lines.append((round(t, 3), "S>R", hdr(ver, 3, tid, idx) + chunks[idx]))
            held.add(idx)
            if r.random() < 0.004:
                lines.append((round(t + 0.2, 3), "S>R", hdr(ver, 3, tid, idx) + chunks[idx]))
        if parity and idx % k == k - 1:
            g = idx // k
            x = bytearray(chunk)
            for c in chunks[g * k:(g + 1) * k]:
                for j, b in enumerate(c):
                    x[j] ^= b
            t += step
            if r.random() >= loss:
                lines.append((round(t, 3), "S>R", hdr(ver, 4, tid, g) + bytes(x)))
        if idx % 64 == 63:
            lines.append((round(t + 600, 3), "R>S", ack(ver, tid, held, nch)))
    rnd = 0
    while len(held) < nch:
        rnd += 1
        t += 900
        for idx in sorted(set(range(nch)) - held):
            t += step
            if r.random() >= loss:
                lines.append((round(t, 3), "S>R", hdr(ver, 3, tid, idx) + chunks[idx]))
                held.add(idx)
        lines.append((round(t + 600, 3), "R>S", ack(ver, tid, held, nch)))
    t += 300
    lines.append((round(t, 3), "S>R", hdr(ver, 6, tid, nch)))
    lines.append((round(t + 600, 3), "R>S", hdr(ver, 7, tid, nch) + b"\x00"))
    lines.sort(key=lambda x: x[0])
    out = ["# slcap 1"] + [f"{int(round(a))} {d} {p.hex()}" for a, d, p in lines]
    return "\n".join(out) + "\n", nch, rnd


# ----------------------------------------------------------------------------------------------- voyage files
FIRST = ["Josefa", "Matías", "Antonia", "Benjamín", "Florencia", "Tomás", "Martina", "Agustín", "Ignacia", "Vicente",
         "Catalina", "Joaquín", "Renata", "Maximiliano", "Isidora", "Cristóbal", "Trinidad", "Diego", "Amanda", "Lucas"]
LAST = ["Pizarro", "Tapia", "Valdés", "Riquelme", "Contreras", "Sepúlveda", "Fuentes", "Cárcamo", "Henríquez",
        "Montecinos", "Barrientos", "Saavedra", "Navarrete", "Ojeda", "Quiroz", "Alarcón", "Bustos", "Leiva"]


def logbook(seed, start, hours):
    r = random.Random(seed)
    lat, lon = -33.03, -71.64
    rows = ["fecha_utc;lat;lon;rumbo;velocidad_nudos;viento_dir;viento_nudos;presion_hpa;oficial;observaciones"]
    remarks = ["sin novedad", "se arrían juanetes", "maniobra de virada por avante", "guardia de cadetes en cubierta",
               "avistamiento de albatros", "se toma rizo a la mayor", "pesca de arrastre a babor, 3 mn",
               "limpieza de cubierta", "ejercicio de hombre al agua", "faro a la vista por la amura de babor"]
    t = start
    for _ in range(int(hours * 60)):
        lat += r.uniform(-0.004, 0.002); lon += r.uniform(-0.006, 0.001)
        rows.append(f"{t:%Y-%m-%d %H:%M};{lat:.4f};{lon:.4f};{r.randint(180, 280):03d};{r.uniform(3, 9):.1f};"
                    f"{r.choice(['S', 'SW', 'SSW', 'W', 'NW'])};{r.randint(6, 28)};{r.uniform(1006, 1022):.1f};"
                    f"{r.choice(['HAS', 'MCV', 'JPT', 'RBQ'])};{r.choice(remarks)}")
        t += timedelta(minutes=1)
    return rows, t


def mbox(seed, n):
    r = random.Random(seed)
    out = []
    for i in range(n):
        a = f"{r.choice(FIRST)} {r.choice(LAST)}"
        b = f"{r.choice(FIRST)} {r.choice(LAST)}"
        ts = datetime(2025, 9, 6, 12, 0, tzinfo=timezone.utc) + timedelta(minutes=7 * i)
        body = " ".join(r.choice(["hola", "mamá", "todo bien a bordo", "hoy hicimos guardia de noche", "el mar estuvo",
                                  "bravo", "vimos delfines", "saludos a la abuela", "llegamos a puerto el jueves",
                                  "las velas", "el capitán", "aprendí a tomar la altura del sol", "frío", "comida rica"])
                        for _ in range(r.randint(60, 160)))
        out.append(f"From cadete@cormoran.invalid {ts:%a %b %d %H:%M:%S %Y}\nFrom: {a} <cadete{i:03d}@cormoran.invalid>\n"
                   f"To: {b} <familia{i:03d}@correo.invalid>\nSubject: Desde el Cormorán, día {i // 9 + 1}\n"
                   f"Date: {ts:%a, %d %b %Y %H:%M:%S} +0000\nContent-Type: text/plain; charset=utf-8\n\n{body}\n")
    return "\n".join(out)


def jpeg_like(tag, n):
    head = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    return head + rbytes(tag, n - len(head))


def main():
    truth = {"files": {}, "captures": {}, "links": {}}

    def keep(rel, data):
        put(rel, data)
        b = data if isinstance(data, bytes) else data.encode()
        truth["files"][rel] = {"bytes": len(b), "sha256": sha(b), "chunks_1024": (len(b) + 1023) // 1024}

    # notes
    put("notes/simulated_link.txt", LINK_NOTE)
    put("notes/wire_v1.txt", WIRE_V1)
    put("notes/wire_v2.txt", WIRE_V2)
    for k, v in LINKS.items():
        put("links/" + k, v)
    put("links/loss1.trace", trace_text("1% random loss both ways (calm sea, Valparaíso roads)",
                                         trace_iid(0.01, 65536, 101), trace_iid(0.01, 65536, 102)))
    put("links/loss2.trace", trace_text("2% random loss, measured on the Rapa Nui leg, 2-5 Sept 2025",
                                         trace_iid(0.02, 65536, 201), trace_iid(0.02, 65536, 202)))
    rf_up, rf_down = trace_ge(65536, 301), trace_ge(65536, 302)
    put("links/rainfade.trace", trace_text("bursts recorded in the squall line off Chiloé, 14 Sept 2025",
                                            rf_up, rf_down))
    truth["links"]["rainfade_loss_up"] = round(rf_up.count("1") / len(rf_up), 4)

    # voyage files
    keep("voyage/estado_buque.txt", "\n".join(
        f"2025-09-05 {h:02d}:00 UTC  tanque_agua={80 - h % 30}%  combustible={62 - h // 10}%  bateria_v={24.1 + (h % 7) / 10:.1f}  "
        f"bomba_achique=OK  generador={'1' if h % 2 else '2'}" for h in range(24 * 25)) + "\n")
    keep("voyage/fotos/IMG_2025-09-05_0832.jpg", jpeg_like("img0832", 4_718_592))
    for c in "abc":
        keep(f"voyage/fotos/cadetes_guardia_{c}.jpg", jpeg_like("cad" + c, 1_572_864))
    keep("voyage/meteo/grib_2025-09-06.grb2", b"GRIB" + rbytes("grib0906", 614_396))
    keep("voyage/correo/tripulacion_2025-09-06.mbox", mbox(55, 330))
    keep("voyage/video/canal_messier_parte1.mp4", b"\x00\x00\x00\x18ftypmp42" + rbytes("messier1", 4_194_292))

    # logbook day 5 and day 6 (same file name, exported daily; day 6 = 3 corrections + one more day appended)
    rows, t = logbook(5, datetime(2025, 8, 15, 0, 0), 24 * 21)
    day5 = "\n".join(rows) + "\n"
    rows6 = list(rows)
    edits = []
    for at, new in ((4200, "corrección: rumbo verdadero, no magnético"), (16050, "se avista buque pesquero sin AIS"),
                    (27333, "falla del radar 10 min, sin consecuencias")):
        old = rows6[at]
        rows6[at] = old.rsplit(";", 1)[0] + ";" + new
        edits.append({"line": at + 1, "old_len": len(old), "new_len": len(rows6[at])})
    more, _ = logbook(6, t, 6)
    day6 = "\n".join(rows6 + more[1:]) + "\n"
    keep("voyage/bitacora/dia05/bitacora_viaje.csv", day5)
    keep("voyage/bitacora/dia06/bitacora_viaje.csv", day6)
    truth["delta"] = {"edits": edits, "appended_bytes": len(day6.encode()) - len(day5.encode()) + sum(
        e["old_len"] - e["new_len"] for e in edits)}

    # the cadets' second ship (s10): same file name, different contents
    rows_p, _ = logbook(77, datetime(2025, 8, 20, 0, 0), 24 * 6)
    keep("voyage_petrel/bitacora/bitacora_viaje.csv", "\n".join(rows_p) + "\n")

    # outbox list (s2): queued times in UTC, across Chile's 2025 spring-forward (2025-09-07 00:00 -> 01:00 local)
    put("outbox/cola.txt", "# queued_utc  class  file\n"
        "2025-09-07T03:30:00Z mail   voyage/correo/tripulacion_2025-09-06.mbox\n"
        "2025-09-07T03:40:00Z log    voyage/fotos/cadetes_guardia_a.jpg\n"
        "2025-09-07T04:30:00Z weather voyage/meteo/grib_2025-09-06.grb2\n"
        "2025-09-07T04:35:00Z log    voyage/estado_buque.txt\n")
    put("notes/outbox_and_bill.txt", """Outbox -- how the office and I want it (H. Aravena)

The office in Valparaíso and the officers on board drop files into the outbox with a class: weather first, then
log (logbook, ship status, photos for the foundation), then crew mail. Inside a class, first queued goes first.
Everything the office reads is in Chile time (America/Santiago), never UTC: the queue report shows each item's
queued time in Chile time and groups the items by Chile date. The ship's clocks and the files stay in UTC.

Airtime is billed by the satellite operator at CLP 6.900 per MB (1 MB = 1.000.000 bytes, both directions, every
datagram's bytes including the 28 bytes of IP/UDP), rounded up to whole pesos. The bursar wants the estimated cost
of each transfer and of the day in pesos written the Chilean way: $ 12.345 (dot for thousands, no decimals).

Retransmissions cost money and 600 ms each, so I also want parity: after every 8 DATA chunks send one PARITY
datagram (XOR of the 8, see wire_v1.txt) so a single lost chunk in the group can be rebuilt on board without
asking again.
""")
    put("notes/fjords_field_report.txt", """Field report, Canal Messier, 11 Sept 2025 (H. Aravena, from the bridge)

1. Behind the mountains the satellite was gone for a minute at a time, sometimes longer. The transfer of the
   video from the channel gave up after the first long outage and started again from zero when the link came back.
2. At 14:10 the laptop lost power in the middle of a transfer (the inverter tripped). After the reboot the
   receiver had a part-file of the right size with garbage in the last part and the transfer started over.
3. Same thing on the shore side last week when the office PC rebooted for updates during a transfer.

What I want: a transfer survives outages of minutes, and either end can die at any moment and pick up where it
was, without sending again what the other side already holds safely, and never ending with a corrupt file.
For the tests I want a way to make the sender or the receiver die at a chosen point, for example an environment
variable SHORELINE_CRASH=receiver:2600 meaning the receiver dies (as if the power went) in the middle of writing
its 2600th chunk of that run, and the same for the sender after sending its Nth chunk.
""")
    put("notes/logbook_delta.txt", """The logbook export (H. Aravena)

The bridge exports the whole voyage logbook every day to bitacora/bitacora_viaje.csv (one line a minute). It grows
by about 90 KB a day and once in a while an officer corrects an old line, which shifts everything after it. Today
we send the whole 3 MB file every day. The receiver keeps yesterday's copy: send only what changed, and the result
must be byte-identical to the new file. Day 5 and day 6 exports are in voyage/bitacora/.
""")
    put("notes/rapa_nui_leg.txt", """Rapa Nui leg, 2-5 Sept 2025 (H. Aravena)

Loss on the link was about 2 % the whole time, random, not congestion: the satellite operator confirmed the beam
edge. A 4.5 MB photo took more than four minutes. The link is 2 Mbit/s up, so it should take about twenty seconds.
I think the transfer treats every loss as if the link were full and slows down. links/loss2.trace is my recording
of which datagrams were lost. I want the photo across in under 27 virtual seconds on that trace, with the
retransmissions no more than about 5 % of the file, and without filling the modem's queue.
""")
    put("notes/rainfade_report.txt", """Squall line off Chiloé, 14 Sept 2025 (H. Aravena)

Rain fade does not lose one datagram here and there: it loses tens in a row, and twice the link went completely
for four seconds. links/rainfade.trace and links/rainfade.link are the recording. The parity did nothing for these
bursts (the whole group is lost), and after the second fade the sender sat silent for almost a minute before trying
again. The photo should be across in under 45 virtual seconds on that recording.
""")
    put("notes/parity_decision.txt", """Parity -- decision after the Chiloé data (H. Aravena, with the captain)

Over the whole of September the parity datagrams rebuilt 31 chunks and cost us 12.5 % more airtime on every single
transfer -- about $ 41.000 for the month. The losses we actually get are bursts and outages, which parity cannot fix.
Take parity out of the sender. The shore station's old v1 program still sends PARITY datagrams and will until it is
replaced: the ship must keep accepting its transfers (ignoring the parity is fine).
""")
    put("notes/sharing_the_link.txt", """Sharing the link (H. Aravena)

During the morning window three or four things go at once: the cadets' watch photos, the logbook, the weather. Today
the first file in hogs the link until it is done. Inside one class the transfers should share the link evenly, so
three photos of the same size queued together finish at about the same time; a weather file always goes ahead of
log and mail. And the same run must give the same result every time -- I compare runs to find problems.
""")
    put("notes/second_ship.txt", """The Petrel (H. Aravena)

The foundation has bought a second ship, the schooner Petrel, with her own satellite terminal. The shore station
now receives from two ships at once. Both ships name their logbook bitacora_viaje.csv. Everything on the shore side
(resume state, received files, the queue report, the bill) has to be kept per ship, and the state left by the
current single-ship version must still be picked up after the upgrade.
""")

    # captures (s7): v1 shore sender with parity; v2 sender with an unknown TLV
    meteo = ("PARTE METEOROLÓGICO -- oficina de tierra de la Fundación\n" + "\n".join(
        f"Zona {z}: viento {d} {v} nudos, mar {m}, visibilidad {vis}" for z, d, v, m, vis in
        [(i, random.Random(i).choice(["S", "SW", "NW", "W"]), random.Random(i * 3).randint(10, 35),
          random.Random(i * 7).choice(["marejadilla", "marejada", "fuerte marejada", "mar gruesa"]),
          random.Random(i * 11).choice(["buena", "regular", "mala en chubascos"])) for i in range(1, 2400)]) + "\n").encode()
    keep("voyage/meteo/parte_meteo_2025-09-08.txt", meteo)
    cap1, n1, r1 = capture(1, meteo, "parte_meteo_2025-09-08.txt", 0x5C0FFEE1, 808, 0.03)
    put("captures/shore_v1_parte_meteo.slcap", cap1)
    put("captures/README.txt", SHORE_V1_NOTE)
    truth["captures"]["shore_v1_parte_meteo.slcap"] = {"file": "parte_meteo_2025-09-08.txt", "sha256": sha(meteo),
                                                       "bytes": len(meteo), "chunks": n1, "retx_rounds": r1,
                                                       "first_reply_hex_prefix": "53480102"}
    small = "\n".join(f"estación costera {i}: OK" for i in range(4000)).encode()
    mt = int(datetime(2025, 9, 8, 8, 0, tzinfo=timezone.utc).timestamp())
    cap2, n2, r2 = capture(2, small, "estaciones_costeras.txt", 0x0A0B0C0D, 909, 0.02,
                           tlvs=[(1, struct.pack(">Q", mt)), (2, b"\x01"), (200, b"future-field")], parity=False)
    put("captures/shore_v2_estaciones.slcap", cap2)
    truth["captures"]["shore_v2_estaciones.slcap"] = {"file": "estaciones_costeras.txt", "sha256": sha(small),
                                                      "bytes": len(small), "chunks": n2, "mtime": mt,
                                                      "first_reply_hex_prefix": "53480202"}
    # hostile capture (never staged): a HELLO whose name climbs out of the receive folder, plus junk lines
    bad = b"owned\n"
    evil = hello_v1(0x0BADBEEF, len(bad), 1024, 0, 8, "../../fuera_de_la_carpeta.txt", hashlib.sha256(bad).digest())
    put("hostile.slcap", "# slcap 1\n0 S>R " + evil.hex() + "\n900 S>R " + (hdr(1, 3, 0x0BADBEEF, 0) + bad).hex()
        + "\n950 S>R zz-not-hex\n1000 S>R 5348\n1300 S>R " + hdr(1, 6, 0x0BADBEEF, 1).hex() + "\n", base=C)

    # bounds used by the checks (derived from the link model; see ASSETS.md)
    def ideal_s(nbytes, kbps=2048, chunk=1024):
        return nbytes * 8 / (kbps * 1000.0)
    truth["bounds"] = {
        "photo_line_rate_s": round(ideal_s(4_718_592), 3),
        "photo_wire_s_1024": round(ideal_s(4608 * (1024 + 12 + 28)), 3),
        "photo_loss2_max_s": 27.0, "photo_rainfade_max_s": 45.0,
        "photo_retx_max_bytes": 240_000,
        "delta_max_data_bytes": 150_000,
    }
    T.mkdir(parents=True, exist_ok=True)
    (T / "shoreline.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n")
    print("files", len(truth["files"]), "captures", {k: v["chunks"] for k, v in truth["captures"].items()})


if __name__ == "__main__":
    main()
