# byexample assets: Lucas's tables, docs/ and keys/

Everything is own work (CC0), nothing is downloaded. All people, companies, phone numbers, invoices and addresses are invented and put together by a seeded script; streets, quarters and towns of Pernambuco are
real names. Addresses end in `.example`.

- `python3 gen/make.py [OUTDIR]` writes the tables. Every table with examples has a rule that Lucas has in mind; what the table should become is made by `check_inputs/tools/steps.py`, which can carry out a rule and
  cannot find one. The search therefore never decides what is true.
- `gen/refby.mjs` (Node, no packages) is a reference with the search. `REF_SURE=1` makes it say for how many rows the cheapest rules differ: none in all tables of the `learn` checks, so any correct learner gives the same cells.
- `python3 gen/make_screens.py PROGRAM [OUTDIR]` makes screens and questions with it (PROGRAM: a small script that runs `node gen/refby.mjs "$@"`). Cells the examples do not decide are `~~~` there.
- `check_inputs/tools/byex.py` compares files byte by byte, reads the steps that are printed or saved and carries them out again, and answers questions.

| File | What it is | Session |
|---|---|---|
| `samples/docs/STEPS.md`, `LEARN.md`, `samples/customers.csv`, `phones.csv` | what a rule is, two tables | s1 |
| `samples/docs/KEEP.md`, `samples/tomorrow.csv` | rule files | s2 |
| `samples/docs/FILES.md`, `FORGIVE.md`, `samples/exports/phone-system.csv` | Windows-1252, `;`, CR LF; mistyped examples | s3 |
| `samples/docs/DEEP.md`, `samples/deep/` | parts of parts, long results, the bound | s4 |
| `samples/docs/SCREEN.md`, `samples/blank.csv`, `samples/keys/first.txt` | the screen | s5 |
| `samples/docs/ASK.md`, `samples/short.csv` | the question | s6 |
| `samples/docs/LETTERS.md`, `samples/names/world.csv` | names and signs | s7 |
| `samples/docs/NOFORGIVE.md` | `--forgive` goes | s8 |
| `samples/docs/WHY.md` | who wrote which letters | s9 |
| `samples/docs/COLUMNS.md`, `samples/team.csv` | several columns, recipes | s10 |
| `check_inputs/`, `check_inputs/want/` | other tables, rules, keys, tools; how they should come out | checks |
