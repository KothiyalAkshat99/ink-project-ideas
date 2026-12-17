# recallrun assets (more50 card #38)

Everything is own work (CC0), written for this card; no downloads. Docs, notes, decks and keys in `samples/` are hand-written; `samples/me/log.txt` is made with a seed by a simulated person (`check_inputs/tools/sched.py`, `person`).
Expected outputs come from the reference model `gen/recallref.py` (Python standard library). The judges have a second, independent implementation of the plan in `check_inputs/tools/sched.py`.
Aung Ko Latt, his trips and his habits are invented. The cards are general school knowledge. +06:30 is the offset of Myanmar, +08:00 that of Singapore.

Regenerate: `python3 gen/mkdata.py .` from this folder (about two minutes; rewrites `truth/`, `samples/me/log.txt` and `check_inputs/` except `tools/`; `-v` prints all outputs). It also runs every judge on the reference.

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how he wants it, one doc per topic | the session that names it |
| `samples/decks/` | sixty cards with what they need | all |
| `samples/me/` | his device, his places, five weeks of answers | s1, s3 to s10 |
| `samples/keys/`, `samples/notes/` | an evening of keys; notes | s2; all |
| `check_inputs/s1` .. `s10` | tables of commands, small logs, decks with mistakes, sheets | same |
| `check_inputs/tools/many.py`, `mistakes.py` | run a table of commands on copies of folders | all |
| `check_inputs/tools/fast_judge.py`, `sync_judge.py`, `memory_judge.py`, `plan_judge.py`, `sched.py` | four years of log; devices that meet; people who forget; plans and lapses; the second plan | s4; s5; s7; s8, s9 |
| `truth/` | expected prints | s1 to s10 |
| `gen/` | generator and reference model | never staged |
