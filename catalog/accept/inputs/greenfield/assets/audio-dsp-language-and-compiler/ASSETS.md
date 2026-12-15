# audio-dsp-language-and-compiler — asset set

Persona: Ines Varga, DSP engineer who writes patches in her own notation. Placed into the project as `patches/`,
`events/`, `audio/`, `library/` and `tools/` (renders and `audio/` gitignored).

Model: `gen/make_dsp.py` (stdlib, seeded). Input WAVs are 32-bit float (WAVE_FORMAT_IEEE_FLOAT), 48 kHz unless noted.
Patches and event lists are written in her notation (`patches/NOTATION.md`). Expected values are computed per patch by
a direct double-precision reference in the generator (sine tables, one-pole and biquad recursions, event gain steps,
reload state carry-over). Her measuring script `tools/wavstat.py` (own work, a copy of `gen/wavstat.py`) is what the
checks run on every render (`--only KEY` prints one value).

| File | Purpose (session / check) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/patches/NOTATION.md` | s1: her notation, the language to implement | own work | own work | 2 KB | text in `make_dsp.py` |
| `samples/tools/wavstat.py` | every session: her measuring script (peak, RMS, first samples, onset, zero-crossing freq, max step, non-finite, Goertzel) | own work | own work | 4 KB | copy of `gen/wavstat.py` |
| `samples/patches/s1/{sine440,delay1,gain_half,echo}.dsp`, `samples/audio/{impulse_48k,impulse_48k_1s,tone_1k_48k,silence_48k}.wav` | s1 evaluator: samples, frequency, delay, gain, feedback | generated | own work | 0.6 MB | s1 |
| `samples/patches/s2/two_onepoles.dsp`, `samples/audio/impulse_l0_r2400_stereo.wav` | s2 independent module state | generated | own work | 38 KB | s2 |
| `samples/patches/s3/{biquad_lp,bank64}.dsp`, `samples/audio/noise_10s_48k.wav` | s3 compiled = evaluator, block sizes, speed | generated | own work | 1.9 MB | s3, seed 303 |
| `samples/patches/s4/synth.dsp`, `samples/events/s4/{block_events,same_sample}.txt` | s4 sample-accurate events, tie order | generated | own work | 1 KB | s4 |
| `samples/patches/s5/lp_v{1,2,3_broken}.dsp`, `samples/events/s5/hold_note.txt` | s5 hot reload continuity, error isolation, state JSON, screenshot | generated | own work | 1 KB | s5 |
| `samples/patches/s6/identity_spectral.dsp`, `samples/audio/tone_{1500,1523}_48k.wav` | s6 identity STFT, spectrum bins, leakage | generated | own work | 0.4 MB | s6 |
| `samples/patches/s7/voice.dsp`, `samples/events/s7/{three_notes,steal}.txt` | s7 voices, release, stealing | generated | own work | 1 KB | s7 |
| `samples/patches/s8/bad_log.dsp`, `samples/events/s8/bad_depth.txt` | s8 NaN tracing to node/channel/sample | generated | own work | 1 KB | s8 |
| `samples/patches/s9/stereo_gain.dsp`, `samples/audio/stereo_44k1_1000.wav` | s9 host ABI, 44.1 kHz, short last block | generated | own work | 8 KB | s9 |
| `samples/library/filters/onepole/{1.0,1.1}/onepole.dsp`, `samples/patches/s10/warm_lead.dsp`, `warm_lead_old.preset` | s10 versioned library, renamed parameter, packaging | generated | own work | 1 KB | s10 |
| `truth/s1.json` … `truth/s10.json` | expected values per session | generated | own work | 6 KB | with the samples |
| `gen/make_dsp.py`, `gen/wavstat.py` | generator + her measuring script | own scripts | own work | 20 KB | — |

Regenerate from this folder: `python3 -I gen/make_dsp.py .` (≈ 2 s). `MANIFEST.json` lists every file with sha256,
size, committed flag and make command. Everything is committed (3.1 MB).
Gaps: no recorded audio; test signals are what she measures with.
