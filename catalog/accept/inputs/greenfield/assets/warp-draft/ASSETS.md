# warp-draft assets (Ines's `drafts/`, `wif/` and `plans/` folders)

Authored 2026-12-11 for the green-field pipeline (the teammate's card had only a fixture plan). Everything is written by
`gen/gen_warp.py` (pure stdlib, `random.Random(1104)`, deterministic, < 2 s): `python3 -I gen/gen_warp.py --out .`.
`MANIFEST.json` has sha256 + the command per file. Structures are classic public-domain weaves (plain weave, 2/2
twill, point twill, rosepath, log cabin, houndstooth, 8-shaft satin); drafts, plans and WIF files are our own work.
The WIF files follow the WIF 1.1 layout; `Developers=wif@mhsoft.com` and `Date=April 20, 1997` in `[WIF]` are the
values the 1.1 spec itself prescribes. `Source Program`/`Source Version` name the real drafting programs the guild
members export from (Fiberworks PCW 4.2, WeavePoint 6.0/7.0, WeaveIt Pro 6.1 for the file with the `[PRIVATE WEAVEIT LOOM]`
section); the drafts themselves are ours, not those programs' output. Truth never goes into `samples/`; nothing in a sample names an answer.

| File | Purpose (session / check) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/drafts/NOTATION.txt` | s1: her notebook notation, typed up (the format every `.draft` uses) | gen | own | 0.8 KB | constant text |
| `samples/drafts/practice.draft` | s1–s2: the teammate's fixture (4 ends 1,2,1,2; 2 treadles; 4 picks; navy/cream) | gen | own | 0.2 KB | notation writer |
| `samples/drafts/practice-natural.draft` | s1: one yarn for warp and weft (structure view) | gen | own | 0.2 KB | " |
| `samples/drafts/practice-typo.draft` | s1: line 7 has the letter l in the treadling (error names the line) | gen | own | 0.2 KB | " |
| `samples/drafts/twill-2-2.draft` | s1, s7: 2/2 twill sampler, 8 × 8 | gen | own | 0.2 KB | " |
| `samples/drafts/float-trap.draft` | s2: pick 5 leaves two 3-end weft floats; 3-pick warp floats | gen | own | 0.2 KB | " |
| `samples/drafts/seam-float.draft` | s2, s9: a weft float that exists only across the repeat join (pick 2, end 8 → 2) | gen | own | 0.2 KB | " |
| `samples/drafts/table-runner.draft` | s3, s6, s7, s10: 48 ends × 56 picks, 4 shafts / 6 treadles, `6N 2G` stripes | gen | own | 0.5 KB | " |
| `samples/drafts/table-runner-short.draft` | s3: the runner cut to 32 picks (stale progress) | gen | own | 0.4 KB | " |
| `samples/drafts/point-twill.draft` | s4: 24 × 24 point twill for the editor (one tie-up cell → 32 cells) | gen | own | 0.3 KB | " |
| `samples/wif/rosepath.wif` | s5: treadled, palette range 0–999, exceptions-only colour lists, notes | gen | own | 1.1 KB | WIF writer |
| `samples/wif/dobby-liftplan.wif` | s5 (X1): 8 shafts, `[LIFTPLAN]`, no treadles | gen | own | 0.7 KB | " |
| `samples/wif/sinking-shed.wif` | s5: `Rising Shed=false` (countermarch) | gen | own | 0.6 KB | " |
| `samples/wif/odd-sections.wif` | s5: CRLF, range 0–65535, `[PRIVATE WEAVEIT LOOM]`, unknown `[THREADING COLORS]` | gen | own | 1 KB | " |
| `samples/wif/broken.wif` | s5: CONTENTS lists THREADING, the section is missing | gen | own | 0.5 KB | " |
| `samples/drafts/log-cabin.draft`, `houndstooth.draft`, `stripe-reversed.draft` | s6 colour-and-weave, reversed pick 5 | gen | own | 0.7 KB | notation writer |
| `samples/plans/scarf-plan.txt`, `runner-plan-cm.txt` | s7 yardage (inches; cm) | gen | own | 0.5 KB | plan writer |
| `samples/drafts/variants/runner-v1.draft`, `-v2.draft`, `-v3-colour.draft` | s8: picks 9–16 reordered; colour-only change | gen | own | 1.2 KB | notation writer |
| `samples/wif/big-satin.wif` | s9: 2400 ends × 4800 picks, 8-shaft satin + tabby block, one 23-end weft float at pick 3001 | gen | own | 49 KB | WIF writer |
| `truth/s1.json` … `truth/s10.json` | per-session truth (grids, explanations, sheet rows, WIF grids, colour grids, measurements, diffs, float summary) | gen | own | 0.2–3 KB | reference drawdown |
| `truth/s2_float_trap_ge3.csv`, `s2_seam_ge3.csv`, `s2_float_trap_fixed_ge3.csv`, `s9_big_ge8.csv` | float lists (`kind,length,pick,end`) for csv-equal | gen | own | < 0.1 KB | reference float finder (s9 verified by brute force over the expanded 11.5 M cells) |
| `gen/gen_warp.py` | generator + reference model (drawdown, cyclic floats, colour view, WIF writer, formulas) | hand-written | own | 20 KB | — |

**Where the persona keeps it:** `drafts/`, `wif/`, `plans/` in the project (tracked; ≈ 60 KB).
**Generated at session time:** nothing.
