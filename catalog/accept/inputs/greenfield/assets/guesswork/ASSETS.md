# guesswork assets: Ximena's docs/, models/, students/, data/, notes/

Everything is own work (CC0), nothing is downloaded. All numbers (how often a test finds dengue, how many children have fever) are invented round numbers for examples and no medical
facts; people, the thesis and the paper are invented. Places are real.

- Models, students' files and notes are hand-written. `python3 gen/make_models.py [OUTDIR]` writes the four big models with their check twins, the visits (seeded) and the models that read them.
- `gen/refgw.py` is a reference in Python: parser, mistakes, variable elimination in doubles or in fractions, sampling, next, why, talk. `python3 gen/make_truth.py [OUTDIR]` makes `truth/` with it in exact
  fractions and warns if an answer lies near a rounding edge.
- `check_inputs/tools/gwcheck.py` reads positions out of error messages, compares files and judges samples.

| File | What it is | Session |
|---|---|---|
| `samples/docs/LANGUAGE.md`, `samples/models/{monday,ns1,severity}.gw` | the language and what `run` prints; one patient | s1 |
| `samples/docs/GROUPS.md`, `samples/models/{household,neighbours,thesis}.gw` | loops, indexes, tables | s2 |
| `samples/docs/ERRORS.md`, `samples/notes/students.txt`, `samples/students/` | what a message must look like; two students' files | s3 |
| `samples/docs/TABLES-2.md`, `samples/notes/retraction.txt` | the coin nobody wrote | s4 |
| `samples/docs/BIG.md`, `samples/models/big/` | a year of weeks, a ward of 60 beds, 150 contacts, 40 houses | s5 |
| `samples/docs/DATA.md`, `samples/data/visits*.csv`, `samples/models/share*.gw` | 300 and 4,000 visits with a quick test | s6 |
| `samples/docs/EXACT.md`, `samples/notes/reviewer-2.txt`, `samples/models/{paper,reviewer}.gw` | fractions, sampling | s7 |
| `samples/docs/NEXT.md`, `samples/models/first-test.gw` | which test first | s8 |
| `samples/docs/WHY.md` | which observation moved the answer | s9 |
| `samples/docs/TALK.md`, `samples/models/radio.gw`, `samples/data/radio-tuesday.txt` | a conversation over the radio | s10 |
| `check_inputs/` | other models, wrong models, scripts, data | checks |
