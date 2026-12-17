# rainyday assets

Own work, CC0. No downloads, no real persons, banks' offers or statistics. UVA (a unit that follows inflation), the aguinaldo and the French instalment are public mechanisms, stated in full in `samples/docs/`.

Regenerate from this folder: `python3 -I gen/make.py` (about a minute; seeded), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (13) | Flor's rules: plan, prices, ideas, calm, UVA, dollars, play, memory, worlds, storms, wishes, why, carta | s1-s10, each with its session | written |
| `samples/notes/*.txt` (10) | why she is back | one per session | written |
| `samples/home/` | their plans, two files of ideas, four worlds | s1-s7 | make.py (text by hand) |
| `samples/mama/` | her mother's plan and ideas | s10 | make.py (text by hand) |
| `check_inputs/home/` | the same as samples/home | all | make.py |
| `check_inputs/s1` to `s3` | seeded households, trees of ideas, loans, broken files | s1-s3 | make.py (seed 2001) |
| `check_inputs/s5/` | fourteen ideas and five small edits | s5 | make.py |
| `check_inputs/s6/`, `s6x/` | one household in four worlds; the same without the newspaper's | s6 | make.py |
| `check_inputs/s7/` | sixty ideas, their chances (12.000 futures of the reference with another seed), a case with chances worked out by formula | s7 | make.py with ref.py |
| `check_inputs/s8/`, `s9/`, `s10/` | old and new wishes; failures with one, two and more causes; amounts that are hard to say | s8-s10 | make.py |
| `check_inputs/tools/stormcheck.py` | compares printed shares with known chances | s7 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
