# signscore assets (more50 card #34)

Everything is own work (CC0). Docs, notes, data/ and signs/first.sig are hand-written; the rest is made by `gen/mkdata.py` with the reference model
`gen/signref.py` (Python standard library, fixed seeds). No downloads.
**The signs are invented exercises.** The Spanish names are only names: no entry describes a sign of Colombian Sign Language (LSC) or of any other language, and the files say so. The notation is the
card's own. Arm lengths and joint limits are round numbers of docs/FIGURE.md and docs/MOTION.md.

Regenerate: `python3 gen/mkdata.py .` from this folder (three minutes; rewrites everything except docs/, notes/, data/, signs/first.sig, check_inputs/tools/ and gen/).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Valentina wants it, one doc per topic | the session that names it |
| `samples/data/`, `samples/notes/` | hands and places; notes and messages | s1-s9 |
| `samples/signs/` | first signs, the class, a file with stars, a left-handed file, a story | s1, s3, s6, s9, s10 |
| `check_inputs/s1` .. `s10` | all forms, mistakes, 300 and 6,000 signs, movements, pairs, stories; lists of lines and key moments for the judges | same |
| `check_inputs/tools/figure_judge.py`, `motion_judge.py` | compares a figure line by line; looks at bones, joints, speed | s2, s3, s7, s9 |
| `truth/` | expected prints and files | all |
| `gen/` | generator and reference model | never staged |
