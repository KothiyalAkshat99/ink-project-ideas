# talalang assets (more50 #11)

Everything here is own work, CC0: written by hand or made by `gen/make.py` (Python standard library, fixed seeds, exact fractions, no clock, no network)
with the reference model `gen/talamodel.py`. No recordings: every sound is described by rule in a `.kit` file. The thekas of teental, rupak, jhaptal and ektal and the
terms (vibhag, sam, khali, tihai) are common knowledge of the music; people, the committee and the letters are invented.

Regenerate, from this folder: `python3 -I gen/make.py` (about 5 s). `gen/refcli.py` is a plain command line over the model, used to run the checks against the reference.

| Files | What | Sessions | Source, licence |
|---|---|---|---|
| `samples/docs/<topic>/*` | Ritoban's pages and notes, one folder per session topic | s1-s8, s10 | hand-written, CC0 |
| `samples/kits/*.kit`, `samples/thekas/*.tala` | his sounds and four thekas | s1 | hand-written, CC0 |
| `samples/pieces/*/` | kaida, mukhra, Padma, dhunuchi naach (generated, 40 layers), the kaida with `human`, the solo | s2-s10 | hand-written / generated, CC0 |
| `samples/riyaz/taps-2026-12-07.csv` | 24 cycles of measured taps | s7 | generated, CC0 |
| `samples/live/adda/` | a small evening with two saves | s8 | generated, CC0 |
| `samples/from-dhaka/` | Mahbub's piece and kit (two spellings, joiners, BOM, CRLF) and the mail | s9 | generated / hand-written, CC0 |
| `check_inputs/` | click kit, mistake files, 300 drums, evenings, hostile files, stroke lists to listen for, `tools/wavtool.py` | all | generated / hand-written, CC0 |
| `truth/` | stroke lists, sheets, logs, averages, tihais, counts | all | generated, CC0 |
