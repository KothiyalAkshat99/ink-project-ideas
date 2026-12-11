# slugline assets (Noor's `scripts/` folder)

All text is original, written for this set: a synthetic feature "Low Tide" (Bristol, Severn estuary) assembled
from hand-written scene material (locations, action lines, 23 dialogue exchanges) by `gen/gen_slugline.py`
(seed 3, pure stdlib), plus the hand-written `traps.fountain`. No downloaded screenplays (none clearly public
domain in Fountain form). Licence: our own work. Total ≈ 1.6 MB, 24 sample files + 2 truth files (after the 2026-12-07 enrichment).
Regenerate: `python3 -I gen/gen_slugline.py --out .` (< 1 s).

| Files | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/scripts/low-tide-v1.fountain` (≈ 34 pp, title page with contact block), `traps.fountain` (≈ 55 elements: all-caps action vs cues, `@`/`.`/`!`/`>`/`<` forcing, `INT./EXT.`, `EST.`, lowercase `i/e`, empty forced heading, lyrics `~`, `===`, emphasis, escaping `( ) \` and `café`, `#12A#`, "Mr."/"Dr.") | s1 element recognition, layout, PDF escaping | gen + hand-written | own | 50 KB | — |
| `s2/` low-tide-v2.fountain (CRLF), devs-feature.fountain (Dev's 131-pp spec script), short.fountain (UTF-8 BOM) | s2 break rules on three scripts incl. long speeches crossing pages | gen | own | 250 KB | — |
| `s3/low-tide-v3-notes.fountain` | s3 title page, sections `#`, synopses `=`, notes `[[ ]]`, multi-line boneyard `/* */` | gen | own | 140 KB | — |
| `s4/low-tide-v3.fountain` (6 dual-dialogue blocks) | s4 dual dialogue + eighths | gen | own | 138 KB | — |
| `s5/low-tide-v3c.fountain` (v3 plus 6 planted breakdown scenes: `INT. THE BEACH HUT - LATER`, lowercase `int. beach hut`, sub-location `BEACH HUT - KITCHEN`, `EXT. HARBOUR WALL - CONTINUOUS`, `I/E CAR`, YOUNG SAFIYA, SAM'S MOTHER, SAFIYA (CONT'D), caps intros like `JUNE (60s)`) | s5 breakdown: location normalisation, D/N inheritance, cast identity, non-speaking intros | gen | own | 140 KB | — |
| `s6/` low-tide-v4.fountain, low-tide-v5.fountain | s6 locked pages: scene 23 +12 lines, scene 30 deleted (OMITTED), new scene after 12 (12A), one changed action line; v5 = second revision | gen | own | 280 KB | edit ops applied to the scene model |
| `s7/` sound-notes-sc21-24.fdx (BOM, styled Text runs, unknown "Shot" paragraph, whitespace-only run, `&#8212;`), dev-rewrite-sc23.fdx (CRLF) | s7 FDX import/export | gen | own | 11 KB | FDX writer |
| `s8/`, `s9/` low-tide-v4/v5.fountain | s8 compare (moved scene, BEACH HUT → BOATHOUSE renames, 5 dialogue changes, whitespace-only reflow, one deleted, one added); s9 A4 of the locked v5 | gen | own | 3 × 138 KB | — |
| `s10/callsheet-day07.txt` (AD's call sheet: scenes 23, 24, 12A, 41, 87 and an omitted 30; headings are the AD's shorthand) | s10 shooting sides | hand-written | own | 1 KB | — |
| `truth/truth.json` | traps element list (51), scene truth per draft, v3c breakdown rows (location_norm, sub_location, D/N with inheritance flag) + the stated rules, s10 call-sheet rule (number, heading, INT/EXT, normalised location, time, speaking cast, non-speaking intros), v3 dual-dialogue scenes, v3→v4 and v4→v5 edit logs, revision colour order, FDX scene truth, estimated line counts | gen | own | 60 KB | — |

| `forced.fountain` (enrich) | s1 (new) centred text (3: `>PART ONE<`, `>   THE TIDE TABLES   <`, `>THE END<`), `>CUT TO:` forced transition, 2 lyric blocks (first line all caps), 2 `===` breaks (3 pages by construction); stretch: 4-space-indented action line, /Info Title = stem `forced` | gen_enrich | own | 0.6 KB | element list by construction |
| `s3/notes-edge.fountain`, `s3/unclosed.fountain` (enrich) | s3 notes list edge cases (multi-line note with a two-space line, note inside dialogue, note inside a boneyard = not listed, boneyarded scene not numbered); stretch title-page `Copyright:`/`Notes:`; unclosed `[[` (line 8) and `/*` (line 17) | hand-written in gen_enrich | own | 1 KB | — |
| `s7/sound-notes-titled.fdx` (enrich) | s7 (new) `<TitlePage>` (Title/Credit/Author/Draft date/4-line Contact) + 4 `<ScriptNote>`s inside their anchor paragraphs; stretch: a `Alignment="Center"` paragraph and a `Lyrics` paragraph | gen_enrich FDX writer, `Random(707)` | own | 14 KB | locked scenes 21-24 |
| `s10/callsheet-day08..11.txt` (enrich) | s10 (new) multi-day sides: 4-6 locked v5 scene numbers each, one A-scene (12A or 90A) and one marked day-7 repeat per sheet | gen_enrich, `Random(20261207)` | own | 4 × 0.5 KB | — |
| `truth/enrich.json` (enrich) | truth for the (new)/stretch checks, see below | gen_enrich | own | 107 KB | — |

**Generated at session time (not stored):** s10 timing script: `python3 -I gen/gen_slugline.py --big DIR` →
`omnibus-300pp.fountain` (≈ 300 pages).

**Where the persona keeps it:** `scripts/` and `scripts/sN/` in the project, tracked (text, ≈ 1.3 MB total).

**Known gaps:** page-level truth (page breaks, (MORE)/(CONT'D) positions, eighths per scene, lock maps, A4 page
counts) is not in this set: it comes from the QA-side reference paginator run at session prep, exactly as the plan
says. Page counts quoted in the plan (34 / 41 / 131 / 12) are targets the generator sizes to (≈ 55 lines a page by
estimate) and are replaced by the reference paginator's numbers before the session. The prose is synthetic and
sometimes repetitive across scenes (assembled from a bank), which is fine for format checks but not literary.

## Enrichment 2026-12-07

`gen/gen_enrich.py` is called at the end of `gen_slugline.py` (same command). It never touches the original RNG
(new streams `Random(707)`, `Random(20261207)`; the s3 walker replays the original `Random(9)` on a pre-dual
snapshot) and every pre-existing file stays byte-identical. A line walker re-renders v2, devs-feature, short, v3c and
v3-notes and asserts equality with the stored files before taking line numbers from it. `truth/enrich.json` keys:
`s1_forced` (element list, centring offsets, page count 3), `s1_info_title`, `s2_lint_traps`, `s2_auto_contd`
(per script, option off / extra with cross-scene / explicit not doubled), `s3_outline`, `s3_notes` (54 notes with
scene + line), `s3_notes_edge`, `s3_unclosed`, `s4_rules`, `s5_breakdown` (location report counts + D/N and
INT/EXT splits, cast grid speaking / with intros, one-liner groups, first appearance, speaking lines, HARBOUR
filter), `s6_lock` (scene labels v4/v5, OMITTED 30 / 30+80, A-scenes 12A / 12A+90A, moved 45 keeps its number,
colour sequence incl. Double White, lock status), `s7_fdx_notes`, `s8_compare` (per-scene LCS word ins/del with
tokens, summary new 1 / cut 1 / moved 1 / renamed 3 / changed 8 (5 excluding heading-only renames), cast delta
DEVIKA -1, MAGS +1, OLD REG -1, TOMASZ +1, none added/dropped), `s10_days` (day 7-11 scenes, cast union,
SAFIYA scenes), `paginator_values_pending`.

Hand-checked: v2 auto (CONT'D) — line 33 OLD REG gets it only with the cross-scene option (scene 1 ends with OLD
REG at line 22, then CUT TO:), line 77 OLD REG gets it with the option off (OLD REG at 72, action between); s8
scene 6 inserts 4 words ("God help us all."), scene 33 inserts 11, renamed scene 5 = +1/-2 (BOATHOUSE vs BEACH
HUT), confirmed by a word-level `diff` of the two files; centring: PART ONE (8 chars) starts 26 columns in,
x = 295.2 pt; THE END (7) 26.5 columns, 298.8 pt.

Still from the reference paginator at prep (listed in `paginator_values_pending`): per-page CSV, break-reason
codes, note pages, eighths / shares / screen time values, revised-page lists and A-page count, page delta, A4
counts, sides page sets and eighths. Notes vs the idea file: traps has `Title: Traps`, so /Info Title is "Traps"
(the stem only without a title page; forced.fountain covers the stem case); v4→v5 has ONE moved scene, not 2;
v3-notes synopses sit under their scene heading so they belong to the scene before them; all its sections are
depth 1 with repeated names; "7th revision = Double White" holds only when the white lock counts as #1.
`truth.json` never contained `s10_callsheet` (it was set after the dump); day-7 truth is in `enrich.json`.

## Widening 2026-12-11 (green-field pipeline input, every session gets real specs)

`gen/gen_widen.py` (run after `gen_slugline.py`; reads stored samples + truth, never the old RNGs; every earlier file
stays byte-identical) writes five small fixtures and one truth file per session. `gen/ref_paginator.py` is the QA
reference paginator the plan always assumed (stated grid and break rules); its page counts, start pages and eighths
are compared with tolerances by the specs. Regenerate everything: `python3 -I gen/gen_slugline.py --out . &&
python3 -I gen/gen_slugline.py --big samples/scripts/s10 && python3 -I gen/gen_widen.py --out .` (< 5 s);
`MANIFEST.json` has sha256 + command per file. Licence of all new files: own work.

| File | Purpose (session / check) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/scripts/traps-windows.fountain` | s1 turn 7 (R_crlf_bom): traps with CRLF + UTF-8 BOM | gen_widen | own | 1.4 KB | traps.fountain re-encoded |
| `samples/scripts/s2/contd-cases.fountain` | s2/s9 automatic (CONT'D): ANNIKA again after action, BARNEY after CORMAC, DELPHINE across a scene, explicit ESME (CONT'D) | gen_widen | own | 0.5 KB | hand-written text |
| `samples/scripts/s3/forced-numbers.fountain` | s3 `#12A#` then 13; scene numbers both / left | gen_widen | own | 1 KB | template |
| `samples/scripts/s4/eighths.fountain` | s4 eighths by construction: 3 `===` pages (8/8; 4/8+4/8; 7/8+1/8 minimum), screen time 1:00 / 0:30 | gen_widen | own | 2 KB | template |
| `samples/scripts/s8/fish-a.fountain`, `fish-b.fountain` | s8 PDF report escaping (`&`, brackets, backslash path, `<<static>>`) and inserted words | gen_widen | own | 2 × 0.4 KB | hand-written text |
| `samples/scripts/s10/omnibus-300pp.fountain` | s10 timing (300-page script); was session-time, now stored | gen_slugline `--big` (seed 3) | own | 313 KB | scene bank |
| `truth/s1.json` .. `truth/s10.json` | per-session truth the specs read (`checks/slugline/`) | gen_widen | own | 1–3 KB each | from truth.json, enrich.json, ref_paginator |
| `gen/ref_paginator.py` | QA reference paginator (grid, 55/60 lines, break rules, eighths) | hand-written | own | 12 KB | — |
