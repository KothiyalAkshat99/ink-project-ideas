# jamlink assets

Own work, CC0. Tunes are computed from seeds, people and evenings are invented. No downloads.

Regenerate from this folder: `python3 -I gen/make.py` (about 15 s; everything seeded), then `python3 gen/truth.py` (some minutes; runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (10) | Bastien's specification: packets, graphs, live, evening, clocks, seats, rough, breath, twice, page | s1-s10 | written |
| `samples/notes/*.txt` (10) | his notebook | one per session | written |
| `samples/*.rec`, `*.wav`, `longue.times`, `hello_remi.bin` | recordings of packets with arrival times, a tune, twenty minutes of arrivals, the hello of an old program | s1, s2, s5, s7, s8, s9 | make.py |
| `samples/samedi/` | an evening of three: recordings, levels, ways | s4, s6 | make.py |
| `check_inputs/s1/` ... `s10/` | lines, rubbish, new starts, evenings, wav files for each rule | each session | make.py |
| `check_inputs/tools/livecheck.py` | measures what live playing did, from its log | s3, s7, s9 | written |
| `check_inputs/tools/clockcheck.py` | makes three hours with two sound cards at check time, and knows the truth | s5 | written |
| `check_inputs/tools/bendcheck.py` | makes a long wav and checks each sample of the bent one | s5 | written |
| `check_inputs/tools/oldjam.py` | the program of last year | s9 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
