#!/usr/bin/env python3
"""Generator for bendroute (ranked-pitch-bend-channel-allocator): Tobias's takes/ folder + QA truth.

Stdlib only, deterministic (random.Random(SEED) for the stress file and the humanised strums). Usage:
    python3 -I gen/bendgen.py --out samples --truth truth --check-inputs check_inputs
Writes Standard MIDI Files with its own tiny SMF writer (type 1, running status in the riff take like many DAWs),
the bend sidecars exported by the team's guitar-tracking plugin, synth zone / patch configs, and the reference
allocation (the rules stated in the idea file):
  * events in time order; at one tick note-offs first, then note-ons by ascending pitch (then track index);
  * a channel is busy while any note on it sounds, and (from s5) until note-off + release of that note;
  * (s3+) a note joins the lowest-numbered busy member channel whose notes all carry the same bend curve id
    (no curve = "flat"); otherwise the lowest-numbered idle member channel; (s2: always an idle channel);
  * (s4+) no channel -> overflow at that tick; fallback: try again as a flat note (bend dropped, status "flat"),
    else status "dropped";
  * (s8) pinned notes (track "Lead") go to their pin channel, which nobody else uses; a pinned note whose pin
    channel holds a note with another curve is placed by the normal rules and reported "unpinned".
Bend values: 14-bit = 8192 + round_half_away(cents * 8192 / (range * 100)), clamped to 0..16383.
"""
import argparse, json, math, random, struct
from pathlib import Path

SEED = 4417
PPQ = 480


def vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def track_chunk(events, running_status=False):
    """events: list of (tick, bytes) already ordered; returns MTrk chunk."""
    data, last, status = bytearray(), 0, None
    for tick, ev in events:
        data += vlq(tick - last)
        last = tick
        if running_status and ev[0] < 0xF0 and ev[0] == status:
            data += ev[1:]
        else:
            data += ev
            status = ev[0] if ev[0] < 0xF0 else None
    data += b"\x00\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + bytes(data)


def smf(tracks, running=False):
    hdr = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ)
    return hdr + b"".join(track_chunk(t, running) for t in tracks)


def meta_name(name):
    b = name.encode("utf-8")
    return b"\xff\x03" + vlq(len(b)) + b


def meta_tempo(bpm):
    us = round(60_000_000 / bpm)
    return b"\xff\x51\x03" + us.to_bytes(3, "big")


TS44 = b"\xff\x58\x04\x04\x02\x18\x08"


def note_events(notes, ch=0, vel0_ids=()):
    evs = []
    for i, n in enumerate(notes):
        evs.append((n["tick"], 1, bytes([0x90 | ch, n["pitch"], n["vel"]])))
        off = bytes([0x90 | ch, n["pitch"], 0]) if i in vel0_ids else bytes([0x80 | ch, n["pitch"], 64])
        evs.append((n["off"], 0, off))
    evs.sort(key=lambda e: (e[0], e[1]))
    return [(t, b) for t, _, b in evs]


# ------------------------------------------------------------------------------------------------- reference
def bend14(cents, rng):
    x = cents * 8192 / (rng * 100)
    r = math.floor(abs(x) + 0.5) * (1 if x >= 0 else -1)
    return max(0, min(16383, 8192 + r))


def allocate(notes, members=15, share=True, release=None, fallback=False, pins=None, chans=None):
    """notes: list of dict(track, tick, off, pitch, curve or None, release ticks key 'rel').
    Returns rows [(tick, pitch, channel or '', status)] in (tick, pitch, track) order, plus overflow list."""
    chans = chans or list(range(2, 2 + members))   # zone order: the member next to the manager first
    busy = {c: [] for c in chans}            # channel -> list of (free_at, curve, note_index)
    pins = pins or {}
    pin_ch = set(pins.values())
    order = []
    for i, n in enumerate(notes):
        order.append((n["off"], 0, n["pitch"], i, "off"))
        order.append((n["tick"], 1, n["pitch"], i, "on"))
    order.sort(key=lambda e: (e[0], e[1], e[2], notes[e[3]]["track"]))
    where, rows, overflow = {}, {}, []
    for tick, kind, pitch, i, _ in order:
        n = notes[i]
        if kind == 0:   # note-off: the note's busy entry ends at off + release
            if i in where and where[i] is not None:
                c = where[i]
                rel = (release or {}).get(i, 0)
                busy[c] = [(fa if idx != i else tick + rel, cu, idx) for fa, cu, idx in busy[c]]
            continue
        for c in chans:   # expire
            busy[c] = [b for b in busy[c] if b[0] is None or b[0] > tick]
        curve = n["curve"]
        status = "ok"

        def pick(cur, exclude):
            if share:
                for c in chans:
                    if c in exclude or not busy[c]:
                        continue
                    if all(b[1] == cur for b in busy[c]):
                        return c
            for c in chans:
                if c in exclude or busy[c]:
                    continue
                return c
            return None

        ch = None
        pinned = pins.get(n["track"])
        if pinned is not None:
            if all(b[1] == curve for b in busy[pinned]) or not busy[pinned]:
                ch = pinned
            else:
                status = "unpinned"
                ch = pick(curve, pin_ch)
        else:
            ch = pick(curve, pin_ch)
        if ch is None:
            overflow.append(dict(tick=tick, pitch=n["pitch"], track=n["track"]))
            if fallback:
                ch = pick(None, pin_ch)
                status = "flat" if ch is not None else "dropped"
                curve = None
            else:
                status = "dropped"
        where[i] = ch
        if ch is not None:
            busy[ch].append((None, curve, i))
        rows[i] = (n["tick"], n["pitch"], ch if ch is not None else "", status)
    out = [rows[i] for i in sorted(range(len(notes)), key=lambda i: (notes[i]["tick"], notes[i]["pitch"], notes[i]["track"]))]
    return out, overflow


def rows_csv(rows):
    return "tick,pitch,channel,status\n" + "".join(f"{t},{p},{c},{s}\n" for t, p, c, s in rows)


# ------------------------------------------------------------------------------------------------- takes
E2, A2, D3, G3, B3, E4 = 40, 45, 50, 55, 59, 64


def riff():
    """E-minor lead riff, 46 notes, with bends (full, half, pre-bend release, vibrato) and a whammy dip."""
    seq = [  # (beat, len beats, pitch, vel, curve kind)
        (0, .5, 64, 96, None), (.5, .5, 67, 90, None), (1, 1, 69, "b", "full"), (2, .5, 67, 88, None),
        (2.5, .5, 64, 84, None), (3, 1, 62, 92, "half"), (4, .5, 64, 98, None), (4.5, .5, 67, 90, None),
        (5, 2, 71, 104, "vib"), (7, .5, 69, 86, None), (7.5, .5, 67, 82, None),
        (8, .5, 64, 96, None), (8.5, .5, 64, 70, None), (9, 1, 72, 100, "full"), (10, 1, 71, 95, "rel"),
        (11, .5, 69, 90, None), (11.5, .5, 67, 88, None), (12, 2, 64, 100, "vib"), (14, 1, 62, 90, "half"),
        (15, 1, 64, 92, None),
        (16, .25, 76, 96, None), (16.25, .25, 74, 90, None), (16.5, .25, 72, 90, None), (16.75, .25, 71, 88, None),
        (17, 1, 69, 102, "full"), (18, .5, 67, 90, None), (18.5, .5, 69, 90, None), (19, 1, 71, 96, "rel"),
        (20, .5, 64, 96, None), (20.5, .5, 67, 90, None), (21, 1, 69, 100, "full"), (22, .5, 67, 88, None),
        (22.5, .5, 64, 84, None), (23, 1, 62, 92, "half"), (24, 2, 64, 104, "vib"), (26, .5, 59, 90, None),
        (26.5, .5, 62, 90, None), (27, 1, 64, 96, None), (28, .5, 67, 92, None), (28.5, .5, 69, 92, None),
        (29, 1, 71, 100, "full"), (30, .5, 69, 90, None), (30.5, .5, 67, 88, None), (31, .5, 64, 96, None),
        (31.5, .5, 64, 80, None), (32, 4, 52, 110, "dip"),
    ]
    notes, curves = [], {}
    for k, (b, ln, p, v, cv) in enumerate(seq):
        if v == "b":
            v = 100
        t = int(b * PPQ)
        off = int((b + ln) * PPQ) - 10
        n = dict(track=0, tick=t, off=off, pitch=p, vel=v, curve=None)
        if cv:
            cid = f"n{k:02d}-{cv}"
            dur = off - t
            if cv == "full":
                pts = [[t, 0], [t + 60, 80], [t + 120, 170], [t + 180, 200]]
            elif cv == "half":
                pts = [[t, 0], [t + 90, 60], [t + 180, 100]]
            elif cv == "rel":   # pre-bend 200 then release
                pts = [[t, 200], [t + 240, 200], [t + 300, 120], [t + 360, 0]]
            elif cv == "vib":
                pts = [[t + j * 60, [0, 30, 0, -30][j % 4]] for j in range(dur // 60)]
            else:   # whammy dip on the low E
                pts = [[t, 0], [t + 240, -300], [t + 480, -500], [t + 960, -200], [t + 1440, 0]]
            curves[cid] = pts
            n["curve"] = cid
        notes.append(n)
    # retrigger: the 8th-note pair of 64s at beat 8 / 8.5 overlaps (first off after the second on)
    notes[11]["off"] = notes[12]["tick"] + 120
    return notes, curves


def sidecar(notes, curves, take, extra=None, track_names=None):
    js = {"format": "bendlane-export/2", "exported_by": "guitar-to-MIDI tracker, bend lane export",
          "take": take, "ppq": PPQ, "units": "cents", "curves": curves,
          "notes": [{"track": (track_names or {}).get(n["track"], n["track"]), "tick": n["tick"], "pitch": n["pitch"],
                     "curve": n["curve"]} for n in notes if n["curve"]]}
    if extra:
        js["notes"] += extra
    return json.dumps(js, indent=1) + "\n"


def duo():
    """two harmonised voices, each bending its own way, overlapping."""
    notes, curves = [], {}
    pairs = [(0, 64, 67), (2, 62, 66), (4, 64, 67), (6, 59, 62), (8, 60, 64), (10, 62, 66), (12, 64, 67), (14, 52, 59)]
    for k, (b, lo, hi) in enumerate(pairs):
        t = b * PPQ
        for v, (p, cv) in enumerate(((lo, "full" if k % 2 == 0 else None), (hi, "half" if k % 3 != 2 else "full"))):
            st = t + (0 if v == 0 else 30)
            off = t + 2 * PPQ - 20 + (60 if v == 1 else 0)   # upper voice rings over the next pair
            n = dict(track=0, tick=st, off=off, pitch=p, vel=92 - 6 * v, curve=None)
            if cv:
                cid = f"d{k}{'ab'[v]}-{cv}"
                curves[cid] = ([[st, 0], [st + 120, 100], [st + 240, 200]] if cv == "full"
                               else [[st, 0], [st + 160, 100]])
                n["curve"] = cid
            notes.append(n)
    return notes, curves


def strums(rng):
    """strummed six-string chords; every other chord gets one whammy curve shared by all its strings."""
    shapes = [[40, 47, 52, 55, 59, 64], [45, 52, 57, 60, 64], [43, 47, 50, 55, 59, 67], [50, 57, 62, 66],
              [40, 47, 52, 55, 59, 64], [45, 52, 57, 60, 64], [48, 52, 55, 60, 64], [47, 54, 59, 62, 66]]
    notes, curves = [], {}
    for k, sh in enumerate(shapes):
        t = k * 2 * PPQ
        cid = f"whammy-{k}" if k % 2 == 1 else None
        if cid:
            curves[cid] = [[t, 0], [t + 240, -50], [t + 480, 0], [t + 720, -50], [t + 900, 0]]
        for j, p in enumerate(sh):
            st = t + j * 12 + rng.randint(0, 4)
            notes.append(dict(track=0, tick=st, off=t + 2 * PPQ + 200 + j * 8, pitch=p, vel=80 + rng.randint(0, 25),
                              curve=cid))
        # one string in chords 3, 4 and 6 is bent on its own (a "bend inside a chord"); chords let ring into the next
        if k in (3, 4, 6):
            n = notes[-2]
            own = f"own-{k}"
            curves[own] = [[n["tick"], 0], [n["tick"] + 120, 100], [n["tick"] + 240, 200]]
            n["curve"] = own
    return notes, curves


def pads(rng):
    """pad swells for the release-tail session (tempo 96): short gaps between chords, long releases."""
    chords = [[52, 59, 64, 67], [48, 55, 60, 64], [50, 57, 62, 66], [47, 54, 59, 62], [52, 59, 64, 67],
              [45, 52, 57, 60], [48, 55, 60, 64], [47, 54, 59, 63]]
    notes, curves = [], {}
    for k, ch in enumerate(chords):
        t = k * 4 * PPQ
        for j, p in enumerate(ch):
            cid = f"glide-{k}-{j}" if j == len(ch) - 1 else None   # the top voice glides into the next chord
            n = dict(track=0, tick=t + j * 4, off=t + 4 * PPQ - 120, pitch=p, vel=70, curve=cid)
            if cid:
                curves[cid] = [[t + j * 4, 0], [t + 3 * PPQ, 0], [t + 4 * PPQ - 120, 100]]
            notes.append(n)
    return notes, curves


SONG_PC_TICK = 8 * 4 * PPQ      # bar 9
SONG_TEMPO2_TICK = 4 * 4 * PPQ  # bar 5: 110 -> 124 bpm


def song():
    """16 bars, a lead line with bends; program change to the +-2 semitone pluck at bar 9."""
    notes, curves = [], {}
    rng = random.Random(SEED + 6)
    for bar in range(16):
        for beat in range(0, 4, 1):
            t = (bar * 4 + beat) * PPQ
            p = [64, 67, 69, 71, 72, 74, 76][(bar + beat * 3) % 7]
            n = dict(track=0, tick=t, off=t + PPQ - 30, pitch=p, vel=90 + rng.randint(0, 10), curve=None)
            if beat == 1 or (beat == 3 and bar % 2 == 0):
                cid = f"s{bar:02d}{beat}"
                amt = [150, 300, 100, 200][bar % 4]
                curves[cid] = [[t, 0], [t + 120, amt // 2], [t + 240, amt]]
                n["curve"] = cid
            notes.append(n)
    return notes, curves


def band(rng):
    """three tracks: Lead (pinned to channel 2 in s8), Rhythm (strums, shared whammy), Pad (flat)."""
    lead, curves = [], {}
    for k in range(24):
        t = k * PPQ
        p = [76, 74, 72, 71, 69, 71, 72, 74][k % 8]
        n = dict(track=0, tick=t, off=t + PPQ - 20, pitch=p, vel=100, curve=None)
        if k % 3 == 0:
            cid = f"lead-{k}"
            curves[cid] = [[t, 0], [t + 120, 100], [t + 240, 200]]
            n["curve"] = cid
        lead.append(n)
    # planted overlap: lead note 13 rings into note 14 with a different bend on the pinned channel
    lead[13]["off"] = lead[14]["tick"] + 200
    lead[13]["curve"] = "lead-13"
    curves["lead-13"] = [[lead[13]["tick"], 0], [lead[13]["tick"] + 200, 100]]
    rhythm = []
    for k in range(6):
        t = k * 4 * PPQ
        cid = f"rh-whammy-{k}" if k % 2 else None
        if cid:
            curves[cid] = [[t, 0], [t + 480, -50], [t + 960, 0]]
        for j, p in enumerate([40, 47, 52, 55, 59]):
            rhythm.append(dict(track=1, tick=t + j * 10, off=t + 4 * PPQ - 60, pitch=p, vel=85, curve=cid))
    pad = []
    for k in range(3):
        t = k * 8 * PPQ
        for p in (52, 59, 64):
            pad.append(dict(track=2, tick=t, off=t + 8 * PPQ - 240, pitch=p, vel=60, curve=None))
    return lead, rhythm, pad, curves


def stress(rng, seconds=15, per_sec=10_000, bpm=120):
    """dense polyphonic texture: ~10,000 note-ons per second, short notes, 1 in 8 bent."""
    tps = bpm * PPQ / 60   # ticks per second = 960
    notes, curves = [], {}
    total = seconds * per_sec
    for i in range(total):
        t = int(i * tps / per_sec) + rng.randint(0, 2)
        ln = rng.randint(4, 40)
        p = rng.randint(36, 96)
        cid = None
        if i % 8 == 0:
            cid = f"x{i}"
            curves[cid] = [[t, 0], [t + ln, rng.choice([50, 100, -100])]]
        notes.append(dict(track=0, tick=t, off=t + ln, pitch=p, vel=rng.randint(40, 120), curve=cid))
    return notes, curves


# ------------------------------------------------------------------------------------------------- writers
def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


def take_file(tracks_notes, names, bpm, extra_meta=None, running=False, vel0=(), program=None):
    t0 = [(0, meta_name(names[0] if len(names) == 1 else "Tempo")), (0, meta_tempo(bpm)), (0, TS44)]
    for tk, ev in (extra_meta or []):
        t0.append((tk, ev))
    t0.sort(key=lambda e: e[0])
    tracks = []
    if len(tracks_notes) == 1:
        evs = t0 + [(0, bytes([0xC0, program[0][1]]))] if program else t0[:]
        if program:
            evs += [(tk, bytes([0xC0, pg])) for tk, pg in program[1:]]
        evs += note_events(tracks_notes[0], vel0_ids=vel0)
        evs.sort(key=lambda e: e[0])
        tracks.append(evs)
    else:
        tracks.append(t0)
        for nm, ns in zip(names, tracks_notes):
            tracks.append([(0, meta_name(nm))] + note_events(ns))
    return smf(tracks, running)


def rel_ticks(ms, bpm):
    return math.ceil(ms * bpm * PPQ / 60000)


def events_for(notes, rows, curves, members, rng_by_tick):
    """Reference event list (tick, channel, kind, a, b) for the bend lines the checks look at."""
    out = [(0, 1, "cc", 101, 0), (0, 1, "cc", 100, 6), (0, 1, "cc", 6, members)]
    for c in range(2, 2 + members):
        out += [(0, c, "cc", 101, 0), (0, c, "cc", 100, 0), (0, c, "cc", 6, rng_by_tick(0))]
    for n, r in zip(sorted(notes, key=lambda n: (n["tick"], n["pitch"], n["track"])), rows):
        if r[2] == "" or not n["curve"] or r[3] == "flat":
            continue
        for tk, cents in curves[n["curve"]]:
            out.append((tk, r[2], "pitch_bend", bend14(cents, rng_by_tick(tk)), ""))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "takes", Path(o.truth), Path(o.check_inputs)
    T.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    def tw(name, obj):
        (T / name).write_text(json.dumps(obj, indent=1) + "\n")

    # ---- s1 riff
    rn, rc = riff()
    vel0 = (3, 9, 17, 25, 33, 40)
    riff_mid = take_file([rn], ["Gtr DI > MIDI (take 7)"], 112, running=True, vel0=vel0)
    write(S / "riff.mid", riff_mid)
    orphan = [{"track": 0, "tick": 7 * PPQ + 240, "pitch": 66, "curve": "n99-full"}]
    rc_side = dict(rc)
    rc_side["n99-full"] = [[7 * PPQ + 240, 0], [7 * PPQ + 360, 200]]
    write(S / "riff.bends.json", sidecar(rn, rc_side, "riff take 7", extra=orphan))
    write(C / "riff-truncated.mid", riff_mid[: len(riff_mid) - 37])
    srt = sorted(rn, key=lambda n: (n["tick"], n["pitch"]))
    tw("s1_riff.json", dict(note_count=len(rn), bent_count=sum(1 for n in rn if n["curve"]),
                            notes=[[n["tick"], n["off"], n["pitch"], n["vel"], n["curve"] or ""] for n in srt],
                            retrigger=dict(pitch=64, first=[rn[11]["tick"], rn[11]["off"]], second=[rn[12]["tick"], rn[12]["off"]]),
                            vel0_notes=[[rn[i]["tick"], rn[i]["pitch"], rn[i]["off"]] for i in vel0],
                            orphan=dict(tick=orphan[0]["tick"], pitch=66),
                            last_note=[rn[-1]["tick"], rn[-1]["off"], rn[-1]["pitch"]],
                            dip_points=rc["n45-dip"]))
    (T / "s1_notes.csv").write_text("tick_on,tick_off,pitch,velocity,curve\n" + "".join(
        f"{n['tick']},{n['off']},{n['pitch']},{n['vel']},{n['curve'] or ''}\n" for n in srt))

    # ---- s2 duo
    dn, dc = duo()
    write(S / "duo.mid", take_file([dn], ["Harmony bends (two voices)"], 100))
    write(S / "duo.bends.json", sidecar(dn, dc, "duo"))
    d_rows, _ = allocate(dn, share=False)
    (T / "s2_duo_assign.csv").write_text(rows_csv(d_rows))
    d_ev = events_for(dn, d_rows, dc, 15, lambda tk: 48)
    tw("s2_duo.json", dict(max_channel=max(r[2] for r in d_rows), channels_used=len({r[2] for r in d_rows}),
                           events_sample=[list(e) for e in d_ev[:6]] + [list(e) for e in d_ev if e[2] == "pitch_bend"][:6]))

    # ---- s3 strums
    sn, sc = strums(random.Random(SEED + 3))
    write(S / "strums.mid", take_file([sn], ["Rhythm gtr strums"], 92))
    write(S / "strums.bends.json", sidecar(sn, sc, "strums"))
    s_rows, _ = allocate(sn, share=True)
    s_rows_noshare, _ = allocate(sn, share=False)
    (T / "s3_strums_assign.csv").write_text(rows_csv(s_rows))
    (T / "s3_duo_assign.csv").write_text(rows_csv(allocate(dn, share=True)[0]))
    tw("s3_strums.json", dict(channels_used=len({r[2] for r in s_rows}), channels_used_without_sharing=len({r[2] for r in s_rows_noshare}),
                              max_channel=max(r[2] for r in s_rows)))

    # ---- s4 zones: 3 member channels, fallback
    write(Path(o.out) / "synths" / "zone-lower-3.json", json.dumps(
        {"name": "Lower zone, 3 member channels (hardware poly synth in MPE mode)", "zone": "lower", "manager_channel": 1,
         "member_channels": 3, "pitch_bend_range_semitones": 48,
         "note": "the synth only does 4-voice MPE; member channels 2-4"}, indent=1) + "\n")
    write(Path(o.out) / "synths" / "zone-lower-15.json", json.dumps(
        {"name": "Lower zone, all 15 member channels (soft synth)", "zone": "lower", "manager_channel": 1,
         "member_channels": 15, "pitch_bend_range_semitones": 48}, indent=1) + "\n")
    write(C / "zone-zero.json", json.dumps({"name": "broken zone", "zone": "lower", "manager_channel": 1,
                                             "member_channels": 0, "pitch_bend_range_semitones": 48}) + "\n")
    z_rows, z_over = allocate(sn, members=3, share=True, fallback=True)
    (T / "s4_strums_zone3.csv").write_text(rows_csv(z_rows))
    write(Path(o.out) / "synths" / "zone-upper-2.json", json.dumps(
        {"name": "Upper zone, 2 member channels (desktop synth, split keyboard: lower zone for the pads)",
         "zone": "upper", "manager_channel": 16, "member_channels": 2, "pitch_bend_range_semitones": 48}, indent=1) + "\n")
    zd_rows, zd_over = allocate(dn, share=True, fallback=True, chans=[15, 14])
    (T / "s4_duo_upper2.csv").write_text(rows_csv(zd_rows))
    tw("s4_zone3.json", dict(strums_overflow=z_over, strums_first_overflow=z_over[0] if z_over else None,
                             strums_flat=sum(1 for r in z_rows if r[3] == "flat"),
                             strums_dropped=sum(1 for r in z_rows if r[3] == "dropped"),
                             duo_overflow=zd_over, duo_flat=sum(1 for r in zd_rows if r[3] == "flat"),
                             duo_dropped=sum(1 for r in zd_rows if r[3] == "dropped")))

    # ---- s5 releases (tempo 96)
    patches = {"patches": [
        {"name": "Glass Pad", "program": 4, "release_ms": 1800, "pitch_bend_range_semitones": 48},
        {"name": "Saw Lead", "program": 12, "release_ms": 250, "pitch_bend_range_semitones": 48},
        {"name": "Pluck (+-2)", "program": 25, "release_ms": 400, "pitch_bend_range_semitones": 2},
        {"name": "Organ", "program": 17, "release_ms": 0, "pitch_bend_range_semitones": 48}]}
    write(Path(o.out) / "synths" / "patches.json", json.dumps(patches, indent=1) + "\n")
    pn, pc = pads(rng)
    write(S / "pad-swells.mid", take_file([pn], ["Pad swells"], 96, program=[(0, 4)]))
    write(S / "pad-swells.bends.json", sidecar(pn, pc, "pad swells"))
    rel = rel_ticks(1800, 96)
    p_rows, p_over = allocate(pn, members=15, share=True, release={i: rel for i in range(len(pn))}, fallback=True)
    p_rows0, _ = allocate(pn, members=15, share=True, fallback=True)
    (T / "s5_pads_release.csv").write_text(rows_csv(p_rows))
    (T / "s5_pads_organ.csv").write_text(rows_csv(p_rows0))
    p3_rows, p3_over = allocate(pn, members=3, share=True, release={i: rel for i in range(len(pn))}, fallback=True)
    (T / "s5_pads_release_zone3.csv").write_text(rows_csv(p3_rows))
    tw("s5_pads.json", dict(release_ticks=rel, channels_used=len({r[2] for r in p_rows}),
                            channels_used_without_release=len({r[2] for r in p_rows0}),
                            zone3_overflow=p3_over, zone3_dropped=sum(1 for r in p3_rows if r[3] == "dropped"),
                            zone3_flat=sum(1 for r in p3_rows if r[3] == "flat")))

    # ---- s6 song with program change to the +-2 pluck at bar 9, tempo 110 -> 124 at bar 5
    gn, gc = song()
    write(S / "song-patch-change.mid", take_file([gn], ["Song (verse lead)"], 110,
                                                 extra_meta=[(SONG_TEMPO2_TICK, meta_tempo(124))],
                                                 program=[(0, 12), (SONG_PC_TICK, 25)]))
    write(S / "song-patch-change.bends.json", sidecar(gn, gc, "song"))
    g_rows, _ = allocate(gn, share=True, fallback=True)
    (T / "s6_song_assign.csv").write_text(rows_csv(g_rows))
    rng_by = lambda tk: 2 if tk >= SONG_PC_TICK else 48
    g_ev = events_for(gn, g_rows, gc, 15, rng_by)
    bends_after = [e for e in g_ev if e[2] == "pitch_bend" and e[0] >= SONG_PC_TICK]
    clamped = sorted({(tk, cents) for n in gn if n["curve"] for tk, cents in gc[n["curve"]]
                      if tk >= SONG_PC_TICK and abs(cents) > 200})
    tw("s6_song.json", dict(program_change_tick=SONG_PC_TICK, new_range=2,
                            bends_before=[list(e) for e in g_ev if e[2] == "pitch_bend" and e[0] < SONG_PC_TICK][:8],
                            bends_after=[list(e) for e in bends_after],
                            clamped_points=[list(x) for x in clamped], clamped_count=len(clamped),
                            example_150_range2=bend14(150, 2), example_300_range2=bend14(300, 2),
                            example_150_range48=bend14(150, 48)))
    (T / "s6_song_bends.csv").write_text("tick,channel,kind,a\n" + "".join(
        f"{e[0]},{e[1]},{e[2]},{e[3]}\n" for e in g_ev if e[2] == "pitch_bend"))

    # ---- s7 host session
    write(Path(o.out) / "host" / "host-session.json", json.dumps(
        {"host": "plugin test harness (mirrors a DAW's process() calls)", "sample_rate": 48000,
         "block_sizes_seen": [64, 128, 441, 512, 1024], "note": "441 is what one host uses at 44.1 kHz with 10 ms buffers; "
         "tempo comes from the MIDI file (110 bpm, 124 from bar 5)"}, indent=1) + "\n")
    def tick_to_sample(tk):
        s1 = min(tk, SONG_TEMPO2_TICK) * 60 / (110 * PPQ)
        s2 = max(0, tk - SONG_TEMPO2_TICK) * 60 / (124 * PPQ)
        return math.floor((s1 + s2) * 48000 + 1e-9)
    tw("s7_host.json", dict(pc_sample=tick_to_sample(SONG_PC_TICK), tempo_change_sample=tick_to_sample(SONG_TEMPO2_TICK),
                            last_off_sample=tick_to_sample(max(n["off"] for n in gn)),
                            boundary_note_ticks=[n["tick"] for n in gn if tick_to_sample(n["tick"]) % 64 == 0][:10]))

    # ---- s8 band with pins
    lead, rhythm, padn, bc = band(rng)
    allb = lead + rhythm + padn
    write(S / "band-take.mid", take_file([lead, rhythm, padn], ["Lead", "Rhythm", "Pad"], 120))
    write(S / "band-take.bends.json", sidecar(allb, bc, "band take", track_names={0: "Lead", 1: "Rhythm", 2: "Pad"}))
    write(Path(o.out) / "pins" / "lead-on-2.json", json.dumps(
        {"pins": [{"track": "Lead", "channel": 2, "why": "the lead patch on the hardware synth listens on channel 2 only"}]},
        indent=1) + "\n")
    b_rows, b_over = allocate(allb, share=True, fallback=True, pins={0: 2})
    b_rows_np, _ = allocate(allb, share=True, fallback=True)
    (T / "s8_band_pinned.csv").write_text(rows_csv(b_rows))
    unp = [r for r in b_rows if r[3] == "unpinned"]
    tw("s8_band.json", dict(unpinned=[list(r) for r in unp], lead_on_2=sum(1 for r in b_rows if r[2] == 2),
                            others_on_2=0, channels_used=len({r[2] for r in b_rows if r[2] != ""}),
                            unpinned_differs_from_nopin=b_rows != b_rows_np))

    # ---- s9 stress
    xn, xc = stress(random.Random(SEED + 9))
    write(S / "stress-dense-10k.mid", take_file([xn], ["Stress: 10k notes per second"], 120))
    write(S / "stress-dense-10k.bends.json", json.dumps({"format": "bendlane-export/2", "take": "stress", "ppq": PPQ,
                                                         "units": "cents", "curves": xc,
                                                         "notes": [{"track": 0, "tick": n["tick"], "pitch": n["pitch"],
                                                                    "curve": n["curve"]} for n in xn if n["curve"]]},
                                                        separators=(",", ":")) + "\n")
    x_rows, x_over = allocate(xn, share=True, fallback=True)
    tw("s9_stress.json", dict(notes=len(xn), overflow=len(x_over), flat=sum(1 for r in x_rows if r[3] == "flat"),
                              dropped=sum(1 for r in x_rows if r[3] == "dropped"),
                              ok=sum(1 for r in x_rows if r[3] == "ok")))

    # ---- s10 tickets
    write(Path(o.out) / "tickets" / "support-tickets.md", TICKETS)
    tw("s10_pack.json", dict(ticket_ids=["SUP-412", "SUP-418", "SUP-431", "SUP-437", "SUP-440", "SUP-452"]))


TICKETS = """# Support tickets to turn into regression cases (exported from the helpdesk, trimmed)

SUP-412  "Strummed chords with the whammy bar: on my hardware poly synth (4-voice MPE) the chord
          wobbles and two strings jump a semitone." Customer's zone: 3 member channels.
          Take: strums.mid / strums.bends.json.

SUP-418  "Harmony bends: upper voice pulls the lower voice up with it." Take: duo.mid.

SUP-431  "Pad tails: the end of the previous chord bends when the next chord's top voice glides."
          Glass Pad, release 1.8 s. Take: pad-swells.mid.

SUP-437  "After switching to the pluck patch (bend range 2) bends are way too wide / then stuck at
          the top." Take: song-patch-change.mid.

SUP-440  "With 512-sample buffers a few notes end on the wrong channel compared to 64." Same song,
          rendered at 48 kHz.

SUP-452  "Lead must stay on channel 2 on the hardware synth, the rest can go anywhere." Take:
          band-take.mid with pins/lead-on-2.json.
"""

if __name__ == "__main__":
    main()
