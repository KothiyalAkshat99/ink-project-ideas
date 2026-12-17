# fairshare assets

Own work, CC0. Invented families, things and wishes. No downloads.

Regenerate from this folder: `python3 -I gen/make.py` (some seconds; every estate has its own seed), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (10) | Ketevan's rules: turns, forms, promise, level, sealed, nomoney, best, chores, letter, paper | s1-s10 | written |
| `samples/notes/*.txt` (10) | why she is back | one per session | written |
| `samples/sololaki/`, `forms/`, `sealed/`, `home/`, `kakheti/`, `vake/` | a flat, the same untidy, an estate to seal with three lists at home, thirty things for four, eleven chores for five | s1, s2, s5, s7, s8 | make.py |
| `check_inputs/s1/` ... `s10/` | estates for each rule and edge; `s5/*.scene` are small scripts of what happens at the table; `s9` has pairs with the same split and the same wishes of one person | each session | make.py |
| `check_inputs/tools/splitcheck.py` | holds a printed split and its proof against the promises | s3, s6, s7, s8 | written |
| `check_inputs/tools/sealcheck.py` | what somebody who sees the folder finds out; recomputes the seals | s5 | written |
| `check_inputs/tools/pickupcheck.py` | who meets whom, and how many half hours are needed | s10 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
