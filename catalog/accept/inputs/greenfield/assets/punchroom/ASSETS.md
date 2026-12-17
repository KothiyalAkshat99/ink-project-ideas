# punchroom assets (more50 card #40)

Everything is own work (CC0), written for this card; no downloads, no manual is quoted.
Docs, notes, boards, shops and the layout in `samples/` are hand-written; data, decks, the job's decks and the paper of March 1961 are made with a seed by `gen/mkdata.py`.
The character codes are the two common ones of card punches of the time, the counting by nines with the carry that goes around is how such counters subtracted; which pocket is picked up first, what a board file looks like, when a counter prints `CR` and all sizes are in Constance Abernathy's own docs, and the checks rest on those.
Expected outputs come from the reference model `gen/punchref.py` (Python standard library). `check_inputs/tools/tabsim.py` is a second tabulator for the judges, `job_judge.py` replays logs by itself.
Constance Abernathy, Ruth, Dale, the museums and all firms on the cards are invented.

Regenerate: `python3 gen/mkdata.py .` from this folder (under two minutes; rewrites `samples/data/*.csv`, `samples/decks/`, `samples/paper/`, `samples/jobs/*.deck`, `truth/` and `check_inputs/` except `tools/`; `-v` prints all outputs). It also runs every judge on the reference.

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how it really worked, one doc per topic | the session that names it |
| `samples/data/`, `samples/decks/` | two lists to punch; decks: sales, returns, the one from the stairs, March 1961, two from upstate | s1 to s9 |
| `samples/boards/`, `samples/paper/` | a list, one that smokes, totals, March 1961; its listing with a wrong total | s3, s5, s7, s10 |
| `samples/jobs/`, `samples/shops/` | a month end; Dale's machines | s9; s10 |
| `samples/notes/` | stories | all |
| `check_inputs/s1` .. `s10` | small decks, layouts, boards, keys, papers, jobs, shops, tables of commands; files a job has to give | same |
| `check_inputs/tools/many.py`, `mistakes.py` | run a table of commands | all |
| `check_inputs/tools/ledger_judge.py`, `desk_judge.py`, `tabsim.py` | long decks, a second tabulator | s5; s7 |
| `check_inputs/tools/card_judge.py`, `job_judge.py` | read a card from its picture; replay a log | s8; s9, s10 |
| `truth/` | expected prints | s1 to s10 |
| `gen/` | generator and reference model | never staged |
