# foleybox assets (more50 #16)

All own work, CC0: pages, patches, scripts and scenes written by hand; the "recordings" in `targets/` and `check_inputs/s7/` are calculated by small physical models in `gen/make.py` (damped modes, grains through a resonator, a bubble). No recorded sound is included.

Regenerate, from this folder: `python3 -I gen/make.py` (seconds). `gen/foley.cpp` is an independent reference in C++, `gen/refcli.py` compiles and runs it, to try the checks.

Distances that 1500 random patches reach with the reference, five seeds (median): shutter 9.3, jar 6.4, drip 8.0 dB; the nearest of the 18 patches: 11.0, 13.8, 12.4; the reference search: 5.7, 3.5, 4.9. `gen/plain_match.cpp` is a second, plain matcher with its own sound, from her pages alone; over eight seeds and three kinds of release its single runs end between 0.2 and 7.5, 3.3 and 5.9, 0.2 and 6.6 dB, its worst median of five is 6.1, 5.0, 5.8 (limits 8.0, 5.5, 6.5).

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | Châu's pages | s1-s10 |
| `samples/patches/*.foley` | 18 of her patches | s3-s10 |
| `samples/scripts/alley.txt` | eight seconds of a level | s4 |
| `samples/targets/*.wav` | bamboo sticks and gravel | s7 |
| `samples/scenes/alley_night.scene` | the title screen | s10 |
| `check_inputs/patches/` | four patches for mixes and banks | s3-s10 |
| `check_inputs/s*/` | wrong patches, scripts, banks, recordings, scenes | s1-s10 |
| `check_inputs/tools/eartool.py` | measures WAV files and scripts | all |
| `truth/` | lines of mistakes, banks in hex, lists | s1, s5, s6 |
