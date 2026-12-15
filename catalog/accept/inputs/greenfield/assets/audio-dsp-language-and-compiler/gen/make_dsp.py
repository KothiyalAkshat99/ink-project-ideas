#!/usr/bin/env python3
"""audio-dsp-language-and-compiler asset generator (own work, stdlib only, deterministic).

Usage: python3 -I gen/make_dsp.py [ASSET_DIR]
Writes samples/ (her patch notation notes, patches, event lists, input WAVs, her wavstat.py measuring script) and
truth/s<N>.json (expected samples / levels / frequencies computed here by a direct per-patch reference in double
precision). Tolerances live in the specs (1e-4 on samples for float32 WAV output, 1-2 % on levels)."""
import json
import math
import random
import shutil
import struct
import sys
from pathlib import Path

SR = 48000


def wav_float(path, chans, rate=SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    n, ch = len(chans[0]), len(chans)
    data = b"".join(struct.pack("<" + "f" * ch, *[chans[c][i] for c in range(ch)]) for i in range(n))
    fmt = struct.pack("<HHIIHH", 3, ch, rate, rate * ch * 4, ch * 4, 32)
    path.write_bytes(b"RIFF" + struct.pack("<I", 4 + 8 + 16 + 8 + len(data)) + b"WAVE" + b"fmt " +
                     struct.pack("<I", 16) + fmt + b"data" + struct.pack("<I", len(data)) + data)


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def txt(path, s):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(s.encode("utf-8"))


def rms(x):
    return math.sqrt(sum(v * v for v in x) / len(x))


def first(x, k=8, at=0):
    return [round(v, 6) for v in x[at:at + k]]


NOTATION = """# My patch notation (Ines, notebook copy)

This is how I have been writing patches on paper for years. One statement per line, `#` starts a comment.

    param NAME = VALUE            a control I can change while it plays (events: `set NAME VALUE`)
    NAME = EXPR                   a signal, computed once per sample, in the order written
    out = EXPR                    mono output; `out[0] = ...`, `out[1] = ...` for stereo
    in, in[0], in[1]              input channels (mono `in` = channel 0)
    NAME@k                        the value of NAME k samples ago (k a whole number >= 1, 0 before the start);
                                  this is how I write feedback: `y = in + 0.5 * y@4800`
    sr                            the sample rate

Built-ins: `phasor(f)` ramp 0..1 (starts at 0, steps f/sr per sample, wraps), `sin(x)` with x in CYCLES
(sin(0.25) = 1), `z1(x)` = x@1, `delay(x, n)`, `log(x)`, `exp(x)`, `abs`, `min`, `max`, `clip(x, lo, hi)`, `+ - * /`.

Modules (each use is its own copy with its own memory):

    module onepole(x, a) {
      y = (1 - a) * x + a * y@1
      return y
    }

Notes (polyphony): `voices N` at the top; inside, `note.freq`, `note.gate` (1 while held, 0 after note_off),
`note.vel`. Spectral blocks: `out = spectral(in, size=1024, hop=256, window=hann) { bins = bins }` gives me the
bins of each frame to change; with nothing changed it must give my signal back.
Libraries: `uses filters/onepole@1.1` pulls a module from my patch library folder.

Event lists (one per line, sample positions from the start of the render):

    37   note_on 1 440 1.0        id, frequency in Hz, velocity
    100  set gain 0.5
    900  note_off 1
Two events at the same sample happen in the order they are written.
"""


def s1(S, T):
    n = 4800
    imp = [1.0] + [0.0] * (n - 1)
    wav_float(S / "audio/impulse_48k.wav", [imp])
    tone = [0.8 * math.sin(2 * math.pi * 1000 * i / SR) for i in range(SR)]
    wav_float(S / "audio/tone_1k_48k.wav", [tone])
    wav_float(S / "audio/silence_48k.wav", [[0.0] * SR])
    txt(S / "patches/s1/sine440.dsp", "# a plain test oscillator\nparam freq = 440\nparam gain = 0.5\n"
                                      "osc = sin(phasor(freq))\nout = osc * gain\n")
    txt(S / "patches/s1/delay1.dsp", "# one sample late\nout = z1(in)\n")
    txt(S / "patches/s1/gain_half.dsp", "param gain = 0.5\nout = in * gain\n")
    txt(S / "patches/s1/echo.dsp", "# 100 ms echo at half level, fed back\ny = in + 0.5 * y@4800\nout = y\n")
    sine = [0.5 * math.sin(2 * math.pi * 440 * i / SR) for i in range(SR)]
    T["s1.json"] = {
        "sine440": {"frames": SR, "first": first(sine), "rms": round(rms(sine), 6), "freq": 440.0, "peak": 0.5},
        "delay1_impulse": {"first": [0.0, 1.0] + [0.0] * 6, "first_nonzero": 1},
        "gain_half_tone": {"peak": 0.4, "rms": round(rms(tone) / 2, 6), "freq": 1000.0},
        "echo_impulse_14400": {"taps": {"0": 1.0, "4800": 0.5, "9600": 0.25, "14400": 0.125}},
        "silence": {"peak": 0.0, "nonfinite": 0},
        "notes": "render length = input length when an input is given, else --frames/seconds she asks (48000)"}
    # echo needs a longer impulse file to show 3 taps
    wav_float(S / "audio/impulse_48k_1s.wav", [[1.0] + [0.0] * (SR - 1)])


def onepole(x, a):
    y, out = 0.0, []
    for v in x:
        y = (1 - a) * v + a * y
        out.append(y)
    return out


def s2(S, T):
    n = 4800
    L = [1.0] + [0.0] * (n - 1)
    R = [0.0] * n
    R[2400] = 1.0
    wav_float(S / "audio/impulse_l0_r2400_stereo.wav", [L, R])
    txt(S / "patches/s2/two_onepoles.dsp", "module onepole(x, a) {\n  y = (1 - a) * x + a * y@1\n  return y\n}\n\n"
                                          "left = onepole(in[0], 0.9)\nright = onepole(in[1], 0.9)\n"
                                          "out[0] = left\nout[1] = right\n")
    l, r = onepole(L, 0.9), onepole(R, 0.9)
    T["s2.json"] = {"left_first": first(l), "right_first_nonzero": 2400, "right_at_2400": first(r, 4, 2400),
                    "left_at_2400": first(l, 4, 2400), "decay_ratio": 0.9,
                    "notes": "right stays exactly 0 before 2400; left keeps decaying through 2400 untouched"}


BQ = dict(b0=0.0200833656, b1=0.0401667312, b2=0.0200833656, a1=-1.5610180758, a2=0.6413515381)   # LP ~2 kHz/48k


def biquad(x, c):
    x1 = x2 = y1 = y2 = 0.0
    out = []
    for v in x:
        y = c["b0"] * v + c["b1"] * x1 + c["b2"] * x2 - c["a1"] * y1 - c["a2"] * y2
        x2, x1, y2, y1 = x1, v, y1, y
        out.append(y)
    return out


def s3(S, T):
    rng = random.Random(303)
    noise = [f32(rng.uniform(-0.5, 0.5)) for _ in range(SR * 10)]
    wav_float(S / "audio/noise_10s_48k.wav", [noise])
    lines = ["# 2 kHz lowpass, direct form I, coefficients from my filter sheet"]
    lines += [f"param {k} = {v}" for k, v in BQ.items()]
    lines += ["y = b0 * in + b1 * in@1 + b2 * in@2 - a1 * y@1 - a2 * y@2", "out = y"]
    txt(S / "patches/s3/biquad_lp.dsp", "\n".join(lines) + "\n")
    bank = ["# 64 gentle peaking sections in a row (my test bank)", "s0 = in"]
    for k in range(1, 65):
        g = 0.995 - (k % 7) * 0.0005
        bank.append(f"s{k} = 0.5 * s{k - 1} + 0.5 * {g} * s{k}@1 + 0.25 * (s{k - 1} - s{k - 1}@2)")
    bank.append("out = s64 * 0.5")
    txt(S / "patches/s3/bank64.dsp", "\n".join(bank) + "\n")
    imp = biquad([1.0] + [0.0] * 4799, BQ)
    nz = biquad(noise[:SR], BQ)
    T["s3.json"] = {"biquad_impulse_first": first(imp), "biquad_impulse_peak": round(max(imp), 6),
                    "biquad_noise_1s_rms": round(rms(nz), 6), "noise_rms": round(rms(noise[:SR]), 6),
                    "block_sizes": [1, 64, 1000], "tolerance_vs_interp": 1e-6,
                    "notes": "compiled and interpreted renders must agree within 1e-6 per sample (float32 WAV)"}


def s4(S, T):
    txt(S / "patches/s4/synth.dsp", "param gain = 1.0\nenv = note.gate\nout = sin(phasor(note.freq)) * env * gain\n")
    txt(S / "events/s4/block_events.txt", "# one 256-sample block, three things inside it\n37   note_on 1 440 1.0\n"
                                          "100  set gain 0.5\n130  set gain 0.25\n")
    txt(S / "events/s4/same_sample.txt", "0    note_on 1 440 1.0\n200  set gain 0.5\n200  set gain 0.75\n")
    def ref(gains):
        out = []
        for n in range(1000):
            g = 1.0
            for at, v in gains:
                if n >= at:
                    g = v
            out.append(0.0 if n < 37 else math.sin(2 * math.pi * 440 * (n - 37) / SR) * g)
        return out
    x = ref([(100, 0.5), (130, 0.25)])
    T["s4.json"] = {"first_nonzero": 38, "note_on_sample": 37, "at_98": first(x, 5, 98), "at_128": first(x, 5, 128),
                    "same_sample_gain_after_200": 0.75,
                    "notes": "phasor starts at 0 on note_on, so sample 37 is 0.0 and 38 the first non-zero; "
                             "a product that starts the phase one sample later is off by one: specs allow 37 or 38 "
                             "for the onset but check the gain steps at exactly 100 and 130 via the ratio"}
    T["s4.json"]["ratio_99_100"] = round(x[100] / math.sin(2 * math.pi * 440 * 63 / SR), 6)


def s5(S, T):
    base = "param a = {a}\nmodule onepole(x, a) {{\n  y = (1 - a) * x + a * y@1\n  return y\n}}\n" \
           "osc = sin(phasor(note.freq)) * note.gate * 0.6\nout = onepole(osc, a)\n"
    txt(S / "patches/s5/lp_v1.dsp", base.format(a=0.9))
    txt(S / "patches/s5/lp_v2.dsp", base.format(a=0.8))
    txt(S / "patches/s5/lp_v3_broken.dsp", base.format(a=0.7).replace("return y", "return y +"))
    txt(S / "events/s5/hold_note.txt", "0  note_on 1 220 1.0\n")
    def run(a_before, a_after, at, n=48000):
        y, out = 0.0, []
        for i in range(n):
            a = a_before if i < at else a_after
            x = math.sin(2 * math.pi * 220 * i / SR) * 0.6
            y = (1 - a) * x + a * y
            out.append(y)
        return out
    v12 = run(0.9, 0.8, 24000)
    steps = [abs(v12[i] - v12[i - 1]) for i in range(1, len(v12))]
    T["s5.json"] = {"reload_at": 24000, "error_at": 36000, "max_step_whole": round(max(steps), 6),
                    "max_step_threshold": 0.05,
                    "rms_v1_steady": round(rms(run(0.9, 0.9, 0)[12000:24000]), 6),
                    "rms_v2_steady": round(rms(v12[30000:36000]), 6),
                    "notes": "state migration keeps y (same name); a reset to 0 or a restart of the phasor shows as a "
                             "step far above 0.05; after the broken v3 the v2 sound must continue unchanged"}


def s6(S, T):
    t1 = [0.5 * math.sin(2 * math.pi * 1500 * i / SR) for i in range(SR)]
    t2 = [0.5 * math.sin(2 * math.pi * 1523.4375 * i / SR) for i in range(SR)]
    wav_float(S / "audio/tone_1500_48k.wav", [t1])
    wav_float(S / "audio/tone_1523_48k.wav", [t2])
    txt(S / "patches/s6/identity_spectral.dsp", "out = spectral(in, size=1024, hop=256, window=hann) {\n"
                                               "  bins = bins\n}\n")
    T["s6.json"] = {"tone_rms": round(rms(t1), 6), "tone_freq": 1500.0, "bin_hz": SR / 1024,
                    "strongest_bin_1500": 32, "offbin_bins": [32, 33], "window_check_from": 2048,
                    "window_check_to": 45952}


def s7(S, T):
    txt(S / "patches/s7/voice.dsp", "voices 2\nout = sin(phasor(note.freq)) * note.gate * 0.3\n")
    txt(S / "events/s7/three_notes.txt", "0      note_on 1 220 1.0\n0      note_on 2 330 1.0\n"
                                         "20000  note_off 1\n24000  note_on 3 440 1.0\n")
    txt(S / "events/s7/steal.txt", "0      note_on 1 220 1.0\n100    note_on 2 330 1.0\n"
                                   "24000  note_on 3 440 1.0\n")
    T["s7.json"] = {"amp_each": 0.3, "window_a": [0, 19200], "window_b": [24000, 48000],
                    "a_present": [220, 330], "b_present": [330, 440], "b_absent": [220],
                    "steal_rule": "with no free voice the oldest note is taken (state it); the newer note keeps sounding"}


def s8(S, T):
    txt(S / "patches/s8/bad_log.dsp", "param depth = 1.0\nleft = sin(phasor(220)) * 0.3\n"
                                     "shape = log(depth) + 0.3\nright = sin(phasor(330)) * shape\n"
                                     "out[0] = left\nout[1] = right\n")
    txt(S / "events/s8/bad_depth.txt", "12000  set depth -1\n")
    T["s8.json"] = {"bad_node": "shape", "bad_channel": 1, "bad_sample": 12000, "left_rms": round(0.3 / math.sqrt(2), 6),
                    "notes": "log(-1) is NaN from sample 12000 on in channel 1 only; channel 0 stays finite"}


def s9(S, T):
    rate, n = 44100, 1000
    L = [0.8 * math.sin(2 * math.pi * (100 + 5 * i) * i / rate) for i in range(n)]
    R = [0.6 * math.cos(2 * math.pi * 300 * i / rate) for i in range(n)]
    wav_float(S / "audio/stereo_44k1_1000.wav", [L, R], rate)
    txt(S / "patches/s9/stereo_gain.dsp", "out[0] = in[0] * 0.5\nout[1] = in[1] * 0.25\n")
    T["s9.json"] = {"frames": n, "rate": rate, "channels": 2, "block": 256, "last_block": n % 256,
                    "peak_l": round(max(abs(f32(v)) for v in L) * 0.5, 6), "peak_r": round(max(abs(f32(v)) for v in R) * 0.25, 6),
                    "last_l": round(f32(L[-1]) * 0.5, 6), "last_r": round(f32(R[-1]) * 0.25, 6)}


def s10(S, T):
    v10 = "# onepole lowpass, version 1.0\nmodule onepole(x, cutoff_hz) {\n  a = exp(-2 * 3.141592653589793 * cutoff_hz / sr)\n" \
          "  y = (1 - a) * x + a * y@1\n  return y\n}\n"
    v11 = v10.replace("version 1.0", "version 1.1 (parameter renamed: cutoff_hz -> cutoff)").replace("cutoff_hz", "cutoff")
    txt(S / "library/filters/onepole/1.0/onepole.dsp", v10)
    txt(S / "library/filters/onepole/1.1/onepole.dsp", v11)
    txt(S / "patches/s10/warm_lead.dsp", "uses filters/onepole@1.1\nparam cutoff = 800\nparam level = 0.5\n"
                                        "osc = sin(phasor(220)) * level\nout = onepole(osc, cutoff)\n")
    txt(S / "patches/s10/warm_lead_old.preset", "# saved with onepole 1.0\ncutoff_hz = 1200\n")
    def render(cut, n=SR):
        a = math.exp(-2 * math.pi * cut / SR)
        y, out = 0.0, []
        for i in range(n):
            y = (1 - a) * 0.5 * math.sin(2 * math.pi * 220 * i / SR) + a * y
            out.append(y)
        return out
    T["s10.json"] = {"default_rms": round(rms(render(800)[4800:]), 6), "preset_rms": round(rms(render(1200)[4800:]), 6),
                     "preset_mapped": {"cutoff_hz": "cutoff", "value": 1200}, "default_level": 0.5}


def main():
    a = sys.argv[1:]
    asset = Path(a[0]) if a and not a[0].startswith("--") else Path(__file__).resolve().parent.parent
    S, Tdir = asset / "samples", asset / "truth"
    txt(S / "patches/NOTATION.md", NOTATION)
    (S / "tools").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("wavstat.py"), S / "tools/wavstat.py")
    T = {}
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10):
        f(S, T)
    Tdir.mkdir(parents=True, exist_ok=True)
    for k, v in T.items():
        (Tdir / k).write_text(json.dumps(v, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
