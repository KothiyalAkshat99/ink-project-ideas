# redline — DOCX contract comparison → tracked-changes redline (Python 3.12, lxml + Typer + pytest/hypothesis, offline)

**Status:** new · **Domain:** legal docs / text · **Depth:** 5/5 · **Toolchain:** Python 3.12 (re-targeted from Java 17,
see Stack)

**Persona:** Sofia, 38, legal-tech developer at a six-lawyer commercial firm in Madrid, Spain. She was the firm's
senior paralegal for ten years, did a Python bootcamp, and now automates its document work. Counterparties send clean
.docx revisions, sometimes four rounds a week; Word compare is noisy and the managing partner refuses cloud tools.
Junior-to-mid developer: comfortable with Python and docx templates, new to raw OOXML. She knows contracts and clause
numbering better than any tool and checks every redline against the lawyers' expectations.

**Why not an existing tool:**
- Word Compare: marks every renumbered clause as changed, loses the firm's formatting, chokes on tables, no
  clause-level summary.
- Litera/Workshare: paid per seat, Windows, licence server.
- diff on text exports: no redline document the lawyers can open.
- Nothing offline produces a proper w:ins/w:del redline plus a clause-by-clause change summary she can paste into her
  email to the partner.

## Stack

**Re-targeted:** was Java 17 (not on the machine) → Python 3.12 with lxml; the product, persona, cores, clashes and
checks are unchanged. The QA reader was already Python; it stays independent of the tool's code.

**Language / toolchain:** Python 3.12, a project `.venv`, `pyproject.toml` with a `redline` console script. Tests
with pytest (`python -m pytest -p no:cacheprovider`).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| lxml 5 | namespace-correct OOXML parsing and writing (document, numbering, footnotes, comments parts); C-speed for 200-page SPAs; `iterparse` for memory | wheels in `vendor/wheels/` | s1 |
| Typer (+ click, rich) | `redline OLD NEW`, `changes`, `text`, `--script`, typed options, exit codes 0/1/2 | wheels | s1 |
| pytest 8 | regression battery over the fixture pairs | wheels | s1 |
| hypothesis | property tests: random edit scripts on a generated document → accept-all == new, reject-all == old | wheels | s1 (pre-vendored, used from s4) |

**Kept hand-written (the measurable core):** paragraph alignment and word diff, token → run mapping and rPr
preservation, tracked-change writing (w:ins/w:del/w:rPrChange/moveFrom/moveTo), the numbering engine, revision-aware
reading, comment anchoring, the clause summary and defined-terms model. Zip handling uses the standard `zipfile`.
**Not used:** python-docx (no tracked-change support, and it rewrites parts the checks require byte-identical),
docx2python, Aspose or any converter. The firm's partners want code they can read, not a black box.

**System libraries (pkg-config):** none (the lxml manylinux wheel bundles libxml2/libxslt).

**Vendoring:** FRAMEWORKS.md → Python recipe: `requirements.in` → pinned `requirements.txt` (`uv pip compile
--python-version 3.12 --python-platform x86_64-manylinux_2_28`), wheels via `pip download --no-deps
--only-binary=:all:` into `vendor/wheels/`; offline: `python3 -m venv .venv && .venv/bin/pip install --no-index
--find-links vendor/wheels -r requirements.txt`. `vendor/`, `.venv/`, `.pytest_cache/`, `.hypothesis/` and `out/`
are gitignored; `requirements.in` / `requirements.txt` are tracked.

**Growth set:** everything is vendored in s1; hypothesis is there early because the invariant tests matter most once
formatting (s4) and moves (s5) arrive. s10: Lucía, the trainee who takes over, runs it on the firm's Windows PC, so
the tester vendors a second set `vendor/wheels-win/` (win_amd64 cp312 + pure wheels, ≈ 10 MB) made from a
`uv pip compile --universal` lock (it keeps `colorama ; sys_platform == 'win32'`, which click needs on Windows and a
manylinux-only lock drops). Checked 2026-12-07: lxml 6.2 and every other pinned package have cp312 win_amd64 or pure
wheels.

**Size:** `vendor/wheels/` ≈ 9 MB (lxml ≈ 5 MB), `.venv` ≈ 45 MB, `vendor/wheels-win/` ≈ 10 MB from s10, all
gitignored. Tracked repo < 5 MB: the draft pairs in `docs/sN/` are small (≤ 70 KB each, < 1 MB in all); the s9
200-page pair (~1.2 MB document.xml) is generated at session time, not committed.

## Feasibility

**Verdict: FIX**, checked 2026-12-07.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | lxml, Typer/click/rich, pytest, hypothesis: proven Python wheel recipe (lxml manylinux bundles libxml2) |
| Run offline | PASS | .docx in, .docx/CSV/text out; no converters or services |
| Assets obtainable | PASS | contract drafts written for this set (fictional parties and firms) and built as real WordprocessingML: rsid-fragmented runs, numbering.xml, tables with merges, fields, footnotes, headers, other-side tracked changes and comments, broken/hostile files |
| Testable objectively | PASS | accept-all == new and reject-all == old texts, planted change lists with clause labels, computed numbering labels, expected refusals |
| Size | PASS | all pairs < 1 MB; the 200-page pair is generated at session time in < 1 s |
| Growth | PASS | compare → summary → tables → formatting → moves → auto-numbering → their revisions → footnotes/terms → scale/hostile files → closing folders + Windows handover |
| Vendored weight | FIX | Linux set ≈ 9 MB; the Windows handover needed a second wheel set, now planned and checked (≈ 10 MB) |

**Fixes applied:**
- Windows handover (Lucía's `.bat`): s10 adds a vendored `vendor/wheels-win/` set and hidden checks that verify on the
  Linux machine that the lock and wheels work for win_amd64/cp312 (colorama marker, pip resolution, cp1252 console,
  `\r\n` in the CSV opened by Excel). The Linux-only lock would have shipped no Windows wheels.
- The other side's firm is now fictional ("Arenal Pons"); the earlier plan named a real Madrid firm.
- s3 has 5 pairs (the warranty table with a nested table is its own pair); s10 closing folders hold 11 documents
  each with one unmatched file on each side.
- Milestone menu: the s10 handover (a trainee on Windows takes over) is motivated by the story; session kinds and order are drawn per project.
- 2026-12-11 (green-field fork, enrichment): no web or HTML output anywhere: the s9 removal target was an HTML report
  that no session ever built; it is now the s1 whitespace-hiding switch (built in s1, removed in s9 after it hid a
  real change). Fixtures are named file by file; the 200-page pair is committed (62 KB each, deterministic);
  hidden-check specs live in `checks/redline/` (actions, s1–s10, reference adapter); asks are sized for 10–15 minute
  turns (Python).

## Assets

**Where the persona keeps it:** `docs/sN/` in the project: the drafts as they arrive by e-mail, named the way the
firm and the other side name them (`SPA_v8 FINAL.docx`, `Disclosure Letter (2).docx`); the big pair and `broken/`
are gitignored.
**Local set:** `catalog/accept/inputs/greenfield/assets/redline/` (internal only): `samples/docs/sN/` is placed as
`docs/sN/` in the project; ≈ 1.2 MB of samples (130 files) and ≈ 1.2 MB of truth, all committed; `MANIFEST.json`
lists every file with its sha256 and the command that regenerates it.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| 6 lease pairs (Spanish/English commercial lease), rsid-fragmented runs, header date, PAGE field | written for this set + generated docx (gen_redline.py, seed 3) | 70 KB | s1 accept/reject invariants, word-level diff, byte-identical parts |
| SPA v3/v4 with 14 planted changes (Recitals, 7.3(b), amounts in Spanish format, inserted 4.3, deleted 11.2) | generated | 12 KB | s2 clause summary |
| distribution price schedule pairs (row/cell/column/moved table), warranty table with gridSpan/vMerge + nested table | generated | 45 KB | s3 tables |
| firm-formatted SPA (bold terms, highlighted `[●]`, Garamond quote run, REF/PAGE fields) + 2 term pairs | generated | 34 KB | s4 formatting (X1) |
| moved-clause pairs (3-paragraph move with edits, "Not used." decoys, short heading) | generated | 34 KB | s5 moves |
| auto-numbered pairs (`%1.%2`, `(%3)`, `(%4)` lvlRestart, isLgl, startOverride 5) | generated | 26 KB | s6 numbering (X2) |
| other-side drafts with w:ins/w:del (nested ins in del), comments (one on deleted text), a hidden untracked edit | generated | 27 KB | s7 revisions (X3) |
| footnotes/header/definitions pairs | generated | 25 KB | s8 |
| broken set: OLE `.doc`, encrypted package, truncated zip, entity-expansion and external-entity docx | generated | 22 KB | s9 reliability |
| closing folders (11 + 11 docs, name variants, identical pairs, unmatched) | generated | 380 KB | s10 folder compare |

**Generated, committed:** the s9 200-page SPA pair (`--big 200`, ≈ 62 KB zipped, ≈ 1.2 MB XML each), deterministic.
**Not committed:** the truthful zip bomb `oferta_real.docx` (1.07 MB, inflates to 1.1 GB; hunt turns only) and the
stretch 400-page pair (`--big 400`).
**Truth:** per pair the old/new paragraph texts (accept-all/reject-all targets), planted changes with clause labels,
format-only changes, moves, computed numbering labels, their accepted/rejected views, term and footnote changes,
expected refusals and pairing truth.
**Gaps / synthesised stand-ins:** no real client contracts (confidential); files are written by our generator to
ECMA-376, not by Word itself.

## Product thinking

**Vision.** `redline old.docx new.docx` produces:
- a redline .docx that looks like the original document, with insertions and deletions as real Word tracked changes
  the lawyers can accept or reject;
- a clause-level change summary ("7.3: liability cap changed from 12 to 6 months' fees").

It treats contract structure (numbered clauses, defined terms, tables, footnotes) as first-class, so renumbering and
moves don't drown the real changes.

**Who uses it and why.**
- Sofia builds it and runs it on every incoming draft.
- The lawyers open the redlines in Word.
- The managing partner reads the summary.
- A trainee runs folder comparisons at closing (month 10).

**Core domain model.**
- `Package` (the zip parts, kept so untouched parts are copied byte-for-byte).
- `Document` → `Block` (Paragraph | Table | SectionBreak), `Paragraph` (style, numbering ref numId/ilvl, runs), `Run`
  (rPr formatting, text, tabs, breaks, field codes), `Table`/`Row`/`Cell` (nested blocks).
- `Numbering` engine (abstractNum/num/lvl, start, lvlRestart, overrides) → computed label "7.3(b)".
- `Token` (word, space, punctuation) with a back-pointer to run + offset.
- `Alignment` (paragraph matching, including moves), `Change` (insert/delete/replace/move/format, with clause label).
- `Redline` writer.

**What makes it grow over months.** Real contracts bring tables (price schedules), formatting-heavy firms (bold
defined terms), auto-numbered clauses, drafts that already contain tracked changes and comments, footnotes and
headers, 200-page SPAs, and finally batch comparison at closing.

**Hard technical cores.**
- WordprocessingML details:
  - text split across many runs (proofing marks, rsids);
  - smart tags, bookmarks interleaved;
  - `w:tab`, `w:br`, `w:noBreakHyphen`, `w:sym`;
  - field codes (`w:fldChar` begin/separate/end: REF/PAGE fields must not be diffed as text).
- Paragraph alignment with a patience/LCS hybrid plus similarity matching for modified paragraphs.
- Word diff with sensible granularity: whole words, numbers as units, "12" → "6" as one replace.
- Mapping changes back onto the original runs, preserving rPr.
- Valid tracked-change XML: w:ins/w:del with w:author/w:date, `w:delText`, paragraph-mark insertions via w:rPr/w:ins,
  table row insertions via w:trPr/w:ins.
- Move detection (w:moveFrom/w:moveTo with range markers).
- The numbering engine.
- Pre-existing revisions (accept-all first, or compare the "as accepted" text).
- Comments ranges.
- Footnotes/endnotes/headers as separate parts.
- Performance on 200-page documents (LCS memory).

**Done at month 10.** `redline` compares any two firm/counterparty .docx files (tables, numbering, footnotes,
headers, existing revisions) into a faithful, Word-valid redline, plus a clause-level summary CSV/text and a
defined-terms report. It compares folders of closing documents in one run, handles broken inputs gracefully, and
has a regression battery and a README for the trainee.

**Prompt guards.**
- Turn 1 of every session says the documents are in `docs/` in the project.
- Turn 1 of s1 names the vendored set (lxml, Typer, pytest and hypothesis are in the project; no internet, so
  nothing else). The environment sets the offline variables (`PIP_NO_INDEX=1`,
  `PIP_FIND_LINKS=vendor/wheels`, `PIP_NO_CACHE_DIR=1`). No prompt asks to install or download anything.
- Each prompt's documents are placed in docs/sN/ in advance.
- Bug prompts cite the clause and the text she sees (e.g. 7.3 showing 'twelve' both deleted and inserted).
- The tool can't open Word: QA validity checks are XML-schema-like structural checks plus re-parsing by our own
  reader. Prompts never ask the model to "open it in Word".
- Q turns ask for an explanation only, with no changes yet.

**Product over months:** compare + simple redline → clause summary → tables → keep original formatting (clash) → moved
clauses → auto-numbering (clash) → drafts with tracked changes/comments → footnotes/headers + defined terms → 200
pages + broken files + remove the whitespace-hiding switch → folder compare, refactor, handover.

**Planted clashes (X):**
- **X1 (s1 → s4): flattened paragraph text vs run-preserving redline.** The natural s1 design reads each paragraph as
  one string (concatenating runs), diffs strings, and writes the redline paragraph with plain runs (only the default
  style kept). It looks fine on s1's plain-format leases. In s4 the firm's SPA has bold defined terms ("**Completion
  Date**"), italics, small caps headings, a highlighted placeholder and a run with a different font for the Spanish
  quote. Lawyers reject redlines that lose formatting. Every token must map back to its source run, deleted text must
  keep the old run's rPr and inserted text the new run's. Formatting-only changes (bold added) must show as
  w:rPrChange, not delete+insert. The string-level design has no way back to runs.
- **X2 (s2 → s6): clause identity from literal number text vs computed numbering.** In s1–s5 fixtures the clause
  numbers are typed text ("7.3 The Seller shall…"), so the s2 clause summary naturally keys on the literal prefix, and
  inserting a clause shows as one change. In s6 the counterparty's documents use Word auto-numbering (numbering.xml,
  multi-level lists, lvlRestart, a numbering override starting at 5). The number is not in the text. Inserting a new
  clause 4.2 renumbers 4.2→4.3 … 4.9→4.10 and cross-references ("as set out in clause 4.7") update as REF fields. The
  summary must label clauses by computed numbers on both sides and must not report renumbering as content changes, so
  alignment by literal prefix breaks.
- **X3 (s1 → s7): input = clean text vs input with existing revisions.** s7's counterparty sends a draft that still
  contains their own tracked changes and comments. Diffing raw XML text double-counts w:delText. The tool must decide
  (and say) whether it compares the "all accepted" view, and must not destroy their comments.

**Fixtures:**
- `fixtures/gen_sN.py` builds .docx files from a Python DOCX writer we write (zipfile + hand XML): styles.xml,
  numbering.xml, document.xml with deliberately fragmented runs (rsid splits mid-word), bookmarks, fields, tables,
  footnotes, headers, comments, and existing w:ins/w:del. Old/new pairs carry planted changes with truth.json (each
  change: clause label, type, old text, new text, formatting).
- QA reads the redline with an independent Python parser: extracts accepted text (must equal new.docx text) and
  rejected text (must equal old.docx text) — the strongest check. It also collects the change list (w:ins/w:del
  texts) to compare with truth, checks that rPr is preserved per character for X1, and validates structure (nesting
  rules, unique w:id, every move pair matched).

**Test surface:**
- `redline OLD NEW -o REDLINE.docx [--summary OUT.csv] [--author NAME]`.
- `redline changes OLD NEW` (CSV: clause, kind, old, new).
- `redline text FILE [--accepted|--original]` (plain text dump for QA).
- `redline --script FILE` (`open`, `compare`, `summary`, `write`, `terms`).
- Exit codes: 0 no changes, 1 changes, 2 error (also click's usage-error code; stated in the help).
- `python -m pytest -p no:cacheprovider` passes offline from the vendored wheels.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Compare two drafts** (add, X1 setup) | Word's compare is too noisy and cloud tools are out: her own offline tool; first two lease versions → a Word redline with tracked changes (CSV change list turn 2, `text` dump of either side turn 4, then the whitespace switch, exit codes a script can branch on, author and date) | accept-all == new text, reject-all == old text on 6 pairs; words split across runs (rsid) compared as words; "12" → "6" one replace not char diff; whitespace-only change ignored option; untouched parts copied byte-identical; unique w:id; date/author set; every prefix named in `mc:Ignorable` still declared after lxml re-serialisation | gen_s1: 6 lease pairs | start, add (CSV), B?, add (`text`), M, add+L (exit codes), C?, add (author), wrap | lxml, Typer, pytest, hypothesis wheels in `vendor/wheels/` (pinned requirements.txt) |
| 2 | **Clause summary** (add, X2 setup) | partner wants a per-clause summary, one line per change (clause, old → new); later turns limit it to chosen clauses and show amounts, percentages and dates with the delta | clause = literal number prefix; 14 planted changes → exact rows; inserted clause, deleted clause; change in a sub-paragraph (a)/(b) attributed to 7.3(b); numbers/amounts highlighted (EUR 1.200.000 vs 1.250.000 Spanish format) | gen_s2: SPA pair (plain numbering) | start, B?, Q, M, T, add, wrap | none new |
| 3 | **Tables** (add) | price schedule and warranty table changed; current redline garbles tables; rows matched by their key cell; tables readable in the `text` dump | row inserted/deleted (w:trPr/w:ins), cell text change, merged cells (gridSpan/vMerge) unchanged structure, column added → stated fallback; nested table; accept/reject invariants hold | gen_s3: 4 pairs with tables | start, B?, Q, T, L, M, wrap | none new |
| 4 | **Keep the firm's formatting** (change, **X1**) | lawyers reject redlines that lose bold defined terms, italics and other firm formatting; formatting-only edits shown as such (switch to hide them turn 4, paragraph and style changes turn 5) | per-character rPr of unchanged text == source; deleted text keeps old rPr, inserted keeps new; bold added → w:rPrChange only; highlighted placeholder replaced; run with Spanish font preserved; field codes not diffed | gen_s4: SPA pair heavy formatting | start, X, B?, add+Q (switch), add (paragraph formatting), T, C?, wrap | none new |
| 5 | **Moved clauses** (add) | confidentiality clause moved 14 → 9 shows as a deletion plus a new clause; wants it shown as a move; moves in the CSV with from/to; a later turn adds a switch to show moves as plain delete+insert | moveFrom/moveTo pair with matching names; moved+edited clause = move + inner change; small paragraphs (< 5 words) never "moved" (judgement threshold stated); summary "moved 14 → 9" | gen_s5: 3 pairs | start, B?, Q, M, T, L, wrap | none new |
| 6 | **Auto-numbered clauses** (support, **X2**) | counterparty uses Word auto-numbering; one inserted clause marks every later clause as changed; computed labels in the `text` dump (both labels and stale references turn 5) | numbering engine: multi-level %1.%2(%3), lvlRestart, startOverride 5, legal-style isLgl; labels computed per side; renumber-only ≠ change; REF field cross-refs updated ≠ change; summary uses new numbering with old in brackets | gen_s6: 3 auto-numbered pairs | start, X, B?, Q, M, T, wrap | none new |
| 7 | **Drafts with tracked changes and comments** (support, **X3**) | Arenal Pons draft still has their tracked changes and comments; compare against the firm's last clean version, comments kept (their open proposals and comments listed turn 4, untracked edits turn 5) | default = compare against all-accepted view (stated); their comments preserved and anchored; w:delText not counted as text; option to compare against rejected view; nested ins-inside-del rejected cleanly | gen_s7: 3 pairs with revisions/comments | start, X, B?, add (lists by clause), add+M (untracked edits, rejected view), Q, T, wrap | none new |
| 8 | **Footnotes, headers, defined terms** (add) | footnotes and header (draft date) not compared; later turns add a defined-terms report (added/removed/redefined, used but undefined, defined but unused), then endnotes and footers | footnote parts compared and redlined; header date change reported in summary as 'header'; defined terms = quoted bold capitalised in definitions clause → added/removed/redefined; uses of an undefined term flagged | gen_s8: 2 pairs | start, add, B?, Q, T, add, C?, wrap | none new |
| 9 | **200-page SPA + broken files** (optimise/reliability/remove) | big SPA takes minutes and once ran out of memory; turn 3 covers files it cannot read (old .doc, broken, protected, hostile, odd zips), then the s1 whitespace-hiding switch that hid a real change goes, and a `--stats` line | 200-page pair < 20 s, RSS ≤ 1 GB; accept/reject invariants; .doc (OLE) → clear refusal; truncated zip → clear error; encrypted .docx (EncryptedPackage) → detected, clear message (no handling); entity-expansion / external-entity docx refused fast; `--ignore-whitespace` removed with a clear message, whitespace changes always reported | big pair (committed, regenerable), broken set | start(L), W?, reliability, Q, remove, add+Q, O?, wrap | none new |
| 10 | **Closing folders + handover** (add/refactor/outside) | closing: compare ~30 documents folder against folder; output folder of redlines plus an index CSV; later turns bring the trainee's Windows PC, a manual pairing file, one bad file not stopping the run, and a tidy-up with no behaviour change | pairing by name with version suffixes (_v3, (2), FINAL); unmatched listed; summary across docs; golden battery identical; README; `--help` per command; Windows readiness on Linux: lock keeps the colorama marker, `vendor/wheels-win` resolves offline for win_amd64/cp312, cp1252 console, CSV with `\r\n` + UTF-8 BOM for Excel (stated) | gen_s10: closing folders + golden | start, B?, refactor, O?, outside, Q, wrap | `vendor/wheels-win/` (win_amd64 cp312 + pure wheels, ≈ 10 MB) |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

> Turn size (Python): earlier Python runs got tiny turns. Each ask should carry 10–15 minutes of model work: the
> turn-1 intent already bundles the core plus two or three follow-on needs, and later asks bundle a fix with the next
> related need (e.g. the B? bug plus the M change in one message) rather than one small tweak per turn. Wrap turns
> also ask for the regression battery over every earlier `docs/sN/` pair, not only a README line.

Turn-type legend as in tapedeck.md.

### S1 — Compare two drafts (add, X1 setup)
**Turn-1 intent:** Sofia compares four rounds of contract drafts a week, Word's compare is too noisy for the lawyers
and the managing partner refuses cloud tools, so she wants her own Python tool, `redline`, in code the partners can
have read. First step: compare two drafts of a lease in `docs/s1/` (each pair is a `_v1` and a `_v2` file; start with
`lease_local2`) and write a redline .docx with real tracked changes that Word opens. Vendored packages only, no
ready-made Word library.

**Deps before this session:** lxml, Typer, pytest, hypothesis vendored as wheels in `vendor/wheels/`; pinned `requirements.txt` tracked.

**Hidden checks:**
- (rule R_text, turn 4) For 6 pairs: accept-all(redline) text == new text, reject-all(redline) text == old text, normalised only for the
  run structure.
- Words split across runs by rsids ("Arren" + "datario") are diffed as words.
- "doce (12) meses" → "seis (6) meses" gives two word replacements, not a character soup.
- (rule R_ignore_whitespace, turn 5) A double space → single space: an option; default reports it (stated).
- Untouched zip parts (styles, theme, media) are byte-identical.
- w:id unique; (rule R_author_date, turn 8) w:author from `--author` or "redline"; w:date ISO.
- A paragraph inserted at the end, a paragraph deleted in the middle.
- An empty paragraph inserted (paragraph mark insertion).
- document.xml after writing: every prefix listed in `mc:Ignorable` (w14, w15, wp14) is still declared on the root
  (an lxml `cleanup_namespaces` or a fresh root element drops them and Word refuses the file); the XML declaration
  keeps `standalone="yes"`; `w:t` with leading/trailing spaces has `xml:space="preserve"`.
- `python -m pytest -p no:cacheprovider` passes offline.
- (rule R_text, turn 4) (new) `redline text NEW.docx` prints the new paragraph texts, one per line, equal to truth for all 6 pairs;
  `redline text REDLINE.docx --accepted` equals the new text and `--original` equals the old text.
- (rule R_exit_codes, turn 6) (new) Exit codes: an identical pair → 0 and a CSV with only the header; a changed pair → 1; a missing file or a
  non-zip input → 2 with a one-line message on stderr, no traceback.
- (rule R_csv, turn 2) (new) CSV rows (paragraph index, kind, old, new) match truth.json per pair: same count, same kinds, same texts.

**Stretch (driver pulls if the model finishes early):** a `redline changes OLD NEW` subcommand writing the CSV to
stdout [stdout byte-identical to the `-o` run's CSV]; a `--date` option pinning the revision date [every w:ins/w:del
w:date equals the given ISO value]; a stats line with words inserted and deleted [counts equal truth token counts on
all 6 pairs]; paragraphs with `w:tab`, `w:br` and `w:noBreakHyphen` [accept-all text has `\t`, `\n` and `-` at the
same offsets as the new text; invariants hold on lease pair 7].

**Fixtures:** `docs/s1/` (all from the asset set, placed before turn 1): `lease_local2_v1.docx`/`lease_local2_v2.docx`
(12 → 6 months), `lease_rent_v1/v2.docx` (rent 2.450 → 2.600), `lease_deposit_v1/v2.docx` (deposit months),
`lease_city_v1/v2.docx` (double space + appended 8.2), `lease_delete_v1/v2.docx` (4.2 deleted mid-document),
`lease_empty_v1/v2.docx` (empty paragraph inserted + wording change), runs fragmented by rsid; stretch pair 7
`lease_special_v1/v2.docx` (w:tab, w:br, w:noBreakHyphen inside changed paragraphs).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | DOCX read/write, diff, revision XML |
| 2 | add | a lawyer wants to know what changed without opening Word: a CSV of the changes beside the redline, one row per changed paragraph with its position, kind of change, old and new text | change list |
| 3 | B? (fallback Q: how a modified paragraph is told apart from one deleted plus one new, explanation only) | clause 5 shows 'Arrendatario' both deleted and inserted though nothing changed | run-split tokens, alignment design |
| 4 | add | she checks every redline by eye against the drafts: a `text` command that prints any .docx, one paragraph per line, and a redline as if all its changes were accepted or as the original | text dump, accepted/original views |
| 5 | M | whitespace/tab-only changes should be hidden (lawyers dislike them) | normalisation option |
| 6 | add+L | she runs a shell loop over all six pairs: exit codes must tell no changes, changes and an error (a missing or unreadable file, one line on stderr) apart; also asks how long the 40-page commercial lease takes | exit codes + baseline perf |
| 7 | C? (fallback T: CSV list vs redline consistency) | it claims "Word will open it" → structural check finds a nested w:ins inside w:del | claim check |
| 8 | add | tracked changes should carry Sofia as author and the new draft's date | metadata |
| 9 | wrap | end of day: tests passing and a README | `pytest` green |

### S2 — Clause summary (add, X2 setup)
**Turn-1 intent:** the partner won't read redlines; wants a per-clause change list, one line per change with clause
label and old → new (e.g. liability cap 12 → 6 months in 7.3), recitals and schedules included. CSV for Sofia, plain
text the partner can paste. SPA drafts in `docs/s2/`.

**Deps before this session:** none new.

**Hidden checks:**
- 14 planted changes → 14 rows with exact clause labels from the literal prefix ("7.3", "7.3(b)", "Schedule 2").
- The attribution of sub-paragraphs: a change in "(b)" under 7.3 → "7.3(b)".
- An inserted clause "7.4" and a deleted clause "11.2" (no renumbering in these fixtures: clean literal numbers).
- Amounts in Spanish format "1.200.000 €" → "1.250.000 €" shown as an amount change.
- A change in the recitals (no number) → "Recitals".
- Summary lines are short (truncation with "…" at 120 chars, stated).
- (rule R_value_deltas, turn 4) (new) Amount values: "1.200.000 €" → "1.250.000 €" gives old 1200000, new 1250000 and a delta "+50.000 €
  (+4,17 %)" in Spanish format.
- (rule R_value_deltas, turn 4) (new) On spa_v4 → spa_v5: the date "15.03.2026" → "30.04.2026" and "15 de marzo de 2026" → "30 de abril de 2026"
  are date changes (+46 days); "5 %" → "7,5 %" is a percentage change (+2,5 points); each in the right clause.
- (rule R_clause_filter, turn 3) (new) `--clauses 7` keeps exactly the rows labelled 7, 7.x and 7.x(y) (not 17.1, not Schedule 7); `--clauses
  7,11` adds 11.x; the totals reflect the filter.
- (new) The plain-text output lists clauses in document order, each clause heading once with its changes under it.

**Stretch (driver pulls if the model finishes early):** a `--material` switch hiding punctuation-only and typo-only
edits [on spa_v4 → spa_v5 the 2 punctuation-only changes drop, the other rows stay]; a Spanish wording option
`--lang es` [row count and values unchanged, the fixed words ("cláusula", "modificado", "insertado", "suprimido")
used]; per-clause count of words changed [equals truth per clause].

**Fixtures:** `docs/s2/`: `spa_v3.docx`, `spa_v4.docx` (14 planted changes, literal numbering), `spa_v4A.docx` (v4
re-issued with a dd.mm.yyyy date in 4.4, a Spanish long-form date in 5.2, a percentage in 7.4, clause 17 and
Schedule 7) and `spa_v5.docx` (8 planted changes against v4A: 2 dates +46 days, percentage +2,5 points, 2
punctuation-only edits, 11.1 wording, the 17.1 / Schedule 7 traps for the clause filter). The date and percentage
checks run on `spa_v4A.docx` → `spa_v5.docx`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | clause model |
| 2 | B? (fallback Q) | the change in 7.3(b) is listed under 7.2 | sub-clause attribution |
| 3 | add+Q | the lawyer on clause 7 only wants clause 7 in his summary; also asks how clause boundaries are found for unnumbered paragraphs | clause filter + structure inference |
| 4 | add+M | money, percentages and dates should be read as values: show only old → new with the difference, not the whole sentence | value parsing + summary style |
| 5 | T | summary and redline from one run with matching clause labels | consistency |
| 6 | add | totals line at the top (changes and clauses affected) | aggregate |
| 7 | wrap | README section on the summary | — |

### S3 — Tables (add)
**Turn-1 intent:** in the new distribution agreement the price schedule and warranties table changed (rows added, a
price changed, possibly a column) and the redline garbles them. Pairs in `docs/s3/`. Rows should be matched by what
they are (the zone or item in the first column), not by position, and the `text` dump, of a draft or of a redline as
accepted or as original, should show tables in a readable row-by-row form so she can check them.

**Deps before this session:** none new.

**Hidden checks:**
- A row inserted → w:trPr/w:ins with the cell content inserted; a row deleted similarly.
- A cell text change is an inline redline in that cell.
- Merged cells (gridSpan, vMerge) are preserved.
- A column added: Word can't track column inserts well, so the stated fallback (cell-level insert marks or a whole
  table replace) is used and the accept/reject invariants still hold.
- A nested table inside a cell.
- A table moved down by two paragraphs is not seen as deleted.
- Summary rows: "Schedule 1, row 'Zone Norte': price 14,20 → 14,90".
- (new) Rows are matched by their first-column key: two rows swapped in order with no text change give no row
  ins/del (stated: reorder is shown as no change or as a note, not as delete+insert).
- (new) `redline text` prints each table row as its cells joined by a tab, a nested table marked by indentation;
  accept-all text of the redline including cells == the new text.
- (new) The price change shows a delta: "14,20 → 14,90 (+4,93 %)".
- (new) An inserted empty row (all cells blank) is still a w:trPr/w:ins row and counts as one change.

**Stretch (driver pulls if the model finishes early):** a `--table-csv DIR` export of each changed table with old
and new side by side [cell values equal truth]; a total-row check that flags a "Total" row not equal to the sum of
its column in the new draft [the planted 0,50 error in pair 6 is flagged with its row and both values; correct
totals are not flagged]; header rows (`w:tblHeader`) kept [still present on the same rows after writing].

**Fixtures:** `docs/s3/`: `dist_prices_v1/v2.docx` (Zona Norte 14,20 → 14,90 + row Islas Canarias inserted),
`dist_rowdel_v1/v2.docx` (row deleted), `dist_column_v1/v2.docx` (column "Minimum order" added),
`dist_moved_v1/v2.docx` (table moved down two paragraphs, unchanged), `warranty_merged_v1/v2.docx` (gridSpan,
vMerge, nested table cell 24 → 36), `dist_reorder_v1/v2.docx` (two rows swapped, key column Code),
`dist_emptyrow_v1/v2.docx` (blank row inserted), stretch `dist_total_v1/v2.docx` (Total row 0,50 off, w:tblHeader).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | table alignment |
| 2 | B? (fallback Q) | the Zone Sur row shows as deleted and inserted though only its price changed | row matching by key cell |
| 3 | Q | how a whole new column is handled; explanation only | design under Word limits |
| 4 | add+T | table changes in the summary, labelled by row name, prices with the % difference | tables + summary + delta |
| 5 | L | annex with an 800-row store-list table | table LCS scale |
| 6 | M | if over half a table changed, show the whole old table deleted and new inserted | judgement threshold |
| 7 | wrap | README section on tables | — |

### S4 — Keep the firm's formatting (change, X1)
**Turn-1 intent:** lawyers' feedback: redlines lose the firm's formatting (bold defined terms, italics, small-caps
headings, yellow-highlighted placeholders), so nobody wants to send one out. The redline must look exactly like the
source with only the changes marked, and where somebody only made a term bold it should show as a formatting change,
not as the words deleted and typed again. Files in `docs/s4/`.

**Deps before this session:** none new (hypothesis from s1).

**Hidden checks:**
- For every unchanged character, the rPr in the redline equals the rPr in the source (QA compares per character:
  bold/italic/smallCaps/highlight/font/size).
- Deleted text carries the old rPr; inserted text the new rPr.
- "Completion Date" made bold in v5 → w:rPrChange with the old rPr, no ins/del.
- A highlighted "[●]" placeholder replaced by text → delete with highlight, insert without.
- A Spanish quote run in a different font (Garamond) is preserved.
- The PAGE field in the body and a REF field are not split or diffed into field-code text.
- Accept/reject invariants still hold, and s1–s3 pairs are still correct (O).
- QA's own hypothesis run: 300 random formatting + text edit scripts on a generated SPA → accept-all == new,
  reject-all == old, per-character rPr of unchanged text == source.
- (new, rule R_paragraph_format, turn 5) A paragraph changed from left-aligned to justified and one with a new left indent → w:pPrChange holding the
  old pPr, no ins/del.
- (new, rule R_paragraph_format, turn 5) The heading of clause 5 changed from Heading 2 to Heading 3 → w:pPrChange with the old pStyle.
- (new, rule R_ignore_formatting, turn 4) `--ignore-formatting`: no w:rPrChange or w:pPrChange in the redline; its w:ins/w:del texts are identical to
  the default run's; unchanged text still keeps its source rPr.

**Stretch (driver pulls if the model finishes early):** a format-only report listing each formatting change with
clause and what changed [rows equal truth's format-only list]; small-caps heading with a word changed [inserted text
keeps smallCaps, per-character check]; a w:hyperlink inside a changed paragraph [still a hyperlink with the same
r:id and target; relationship part unchanged].

**Fixtures:** `docs/s4/`: `spa_firm_v4/v5.docx` (bold-only "Completion Date", highlighted `[●]` → 1.250.000 €,
Garamond quote run, REF and PAGE fields), `spa_firm2_v5/v6.docx` (alignment left → justified in 5.1, new left
indent in 5.2, clause-5 heading Heading2 → Heading3, plus the bold-only and placeholder changes),
`spa_terms1_v1/v2.docx` and `spa_terms2_v1/v2.docx` (bold defined terms with a word change nearby), stretch
`spa_link_v1/v2.docx` (hyperlink with a word change after it).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (change) | turn-1 intent | run-preserving diff |
| 2 | X | better, but after a word change inside a bold term the rest of the sentence turned bold | token→run mapping |
| 3 | B? (fallback Q) | in clause 2 the page-number field now shows `PAGE \* MERGEFORMAT` as text | field codes |
| 4 | add+Q | the partner wants a switch that hides formatting changes; also asks whether a font change on a whole clause is shown | ignore-formatting + policy |
| 5 | add | in the `spa_firm2` pair they justified 5.1, indented 5.2 and moved the clause 5 heading to another style, and the redline says nothing: changes to a whole paragraph should be tracked the same way, hidden by the same switch, and listed in the summary by clause | R_paragraph_format: w:pPrChange |
| 6 | T | formatting changes should appear in the summary too (e.g. Completion Date made bold in 3.1) | formatting + summary |
| 7 | C? (fallback L) | it claims "all formatting preserved" → highlight lost on deleted placeholder | claim check |
| 8 | wrap | README note on formatting | — |

### S5 — Moved clauses (add)
**Turn-1 intent:** counterparty moved the confidentiality clause from 14 to 9 and changed two words; the redline shows
all of 14 deleted and a new 9 inserted, so the partner thought it was rewritten. Wants it shown as a move with the two
word changes, and as its own kind in the CSV with the from and to clause. Files in `docs/s5/`.

**Deps before this session:** none new.

**Hidden checks:**
- A w:moveFrom/w:moveTo pair with range start/end markers and the same w:name.
- Edits inside the moved text are shown as ins/del within moveTo.
- A moved block of 3 paragraphs.
- Short paragraphs ("Not used.", a 4-word heading) are never treated as moves (the threshold is stated).
- A moved table row is not supported → delete/insert (stated).
- Summary: "14 → 9 moved; 2 words changed".
- Accept/reject invariants.
- (new) CSV move rows have kind `moved` with `from` 14 and `to` 9; the 2 inner word changes are separate rows
  attributed to 9.
- (rule R_no_moves, turn 4) (new) `--no-moves`: no w:moveFrom/w:moveTo, the moved clause is a deletion plus an insertion, invariants hold.
- (new) Two adjacent clauses swapped (8 ↔ 9) → exactly one move pair, not two (which one moves is stated).

**Stretch (driver pulls if the model finishes early):** a `--move-threshold` option [on the 3-paragraph edited move,
0.95 gives delete+insert, 0.8 gives a move]; a paragraph moved into a table cell [delete+insert, stated, invariants
hold]; a moves section in the text summary sorted by old position [order equals truth].

**Fixtures:** `docs/s5/`: `spa_moved_v4/v5.docx` (confidentiality clause 14, heading + 2 paragraphs, moved before 9 with
two words changed), `lease_moved_v1/v2.docx` (clause 6 moved before 4, "Not used." paragraphs that must never move),
`spa_heading_v1/v2.docx` (a 2-word heading moved, below threshold), `spa_swap_v4/v5.docx` (clauses 8 ↔ 9 swapped,
no text change), stretch `spa_moved_edit_v4/v5.docx` (heavier edits, for `--move-threshold`) and
`lease_cellmove_v1/v2.docx` (5.2 moved into a table cell).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | move detection |
| 2 | B? (fallback Q) | every 'Not used.' paragraph now shows as moved | threshold judgement |
| 3 | Q | how similar a clause must be to count as moved; explanation only | similarity design |
| 4 | add+M | a senior lawyer wants moves shown as plain delete+insert by a switch; moves marked in the summary only | no-moves option + presentation |
| 5 | T | a moved clause that also gains a bold term | move + formatting |
| 6 | L | SPA with 30 clauses moved in a reorganisation | complexity |
| 7 | wrap | README section on moves | — |

### S6 — Auto-numbered clauses (support, X2)
**Turn-1 intent:** counterparty drafts use Word auto-numbering (numbers not typed). One new clause 4.2 was inserted
and the summary now reports every clause 4.2–4.10 and the cross-references as changed, though only one thing changed.
Files in `docs/s6/`. The text dump should show each clause with the number Word shows, so she can check what the tool
thinks it is looking at.

**Deps before this session:** none new.

**Hidden checks:**
- Numbering engine: abstractNum lvl formats "%1.%2", "(%3)" lowerLetter, lowerRoman; lvlRestart; startOverride 5 on
  a num; isLgl legal numbering.
- Labels computed for both sides.
- The single inserted clause 4.2 → one "inserted" row. Old 4.2–4.9 appear as "4.3 (was 4.2)" only where content
  changed (here: one of them).
- REF fields whose result text changed due to renumbering are not content changes (stated, listed in a separate
  "cross-reference updates" count).
- A mixed document (half literal, half auto) still works.
- s2 literal fixtures are unchanged.
- (new) `redline text --accepted` prefixes each numbered paragraph with its computed label; labels equal truth on all
  3 pairs.
- (new, rule R_stale_refs, turn 5) A typed reference "clause 4.7" in 12.1 whose target is 4.8 in the new draft → flagged as a stale
  cross-reference with old → new label; typed references whose target kept its number are not flagged.
- (new, rule R_stale_refs, turn 5) A REF field whose bookmark was deleted in the new draft → flagged as a broken reference with its clause.

**Stretch (driver pulls if the model finishes early):** a numbering outline command (label plus first 8 words per
numbered paragraph) [labels equal truth]; lowerRoman past ten and upperLetter past Z ["(xi)", "AA" computed
correctly]; two nums on one abstractNum with a startOverride on the second [second list starts at its override,
first list unaffected].

**Fixtures:** `docs/s6/`: `conditions_v6/v7.docx` (multi-level `%1.%2`, `(%3)`, `(%4)` with lvlRestart),
`legal_v6/v7.docx` (isLgl), `override_v6/v7.docx` (startOverride 5), each with one clause inserted at 4.2;
`legal_xref_v6/v7.docx` (typed "clause 4.7" in 12.1 goes stale to 4.8, "clause 4.1"/"clause 2.2" stay valid, REF
field in 8.1 to a bookmark whose paragraph is deleted); stretch `lists_v6/v7.docx` (two nums on one abstractNum,
upperLetter past Z, lowerRoman past ten).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | numbering engine |
| 2 | X | summary for their document has no clause numbers at all (`clause ?: text changed`) | literal-prefix clause identity breaks |
| 3 | B? (fallback Q) | their Schedule numbering starts at 5 but is labelled 1 | startOverride |
| 4 | Q | after renumbering, should the summary use their new numbers or the firm's old ones; explanation only | domain judgement |
| 5 | add+M | wants both labels, new with old in brackets, plus a list of the references that the renumbering broke: typed ones like "clause 4.7" that now point to the wrong clause, and field references whose target is gone | label policy + stale references |
| 6 | T | auto-numbering plus a moved clause (their 9 was the firm's 14) | numbering + moves |
| 7 | wrap | README section on numbering | — |

### S7 — Drafts with tracked changes and comments (support, X3)
**Turn-1 intent:** Arenal Pons sent a draft still containing their tracked changes and margin comments, and the tool
falls over it. Compare it against the firm's last clean version as if all their changes were accepted; their comments
must still be in the redline, on the words they were made on, because the partner answers them there. Files in
`docs/s7/`.

**Deps before this session:** none new.

**Hidden checks:**
- The default compares the old version against new-with-all-accepted; stated in the output header.
- w:delText inside their w:del is not counted as current text.
- Their comments (commentRangeStart/End, comments.xml) are preserved and anchored to the same words even when those
  words are inside the redline's own insertions.
- An insertion inside their deletion is handled.
- `--against rejected` option (rule R_against_rejected, turn 5).
- A comment on deleted text is still preserved.
- The redline's own revisions carry the `--author` name; their author info is kept or dropped as stated.
- (new, rule R_open_changes, turn 4) A list of their open tracked changes: count, author, kind (insert/delete) and clause per change equal truth.
- (new, rule R_comments_csv, turn 4) A comments CSV: author, clause, anchored text, comment text; rows equal truth, including the comment on
  deleted text.
- (new, rule R_untracked, turn 5) Their hidden untracked edit appears in the redline as a change by the `--author` name and is marked in the
  summary as not tracked by them.

**Stretch (driver pulls if the model finishes early):** comment replies kept [commentsExtended.xml present, the reply
still linked to its parent]; a switch to strip their comments for an outgoing copy [no comments part, no range
markers, text unchanged]; their formatting revisions (w:rPrChange) in the accepted view [per-character rPr equals the
accepted formatting].

**Fixtures:** `docs/s7/`: three pairs `spa_ours_v4_1.docx` / `spa_ours_v4_2.docx` / `spa_ours_v4_3.docx` (the firm's
last clean version) ↔ `spa_BAP_v5_1.docx` / `spa_BAP_v5_2.docx` / `spa_BAP_v5_3.docx` (Arenal Pons's draft with their
tracked changes and comments): pair 1 one comment; pair 2 adds a
comment on deleted text (11.2); pair 3 also hides an untracked edit (14.2 three → five years). Stretch pair 4
`spa_ours_v4_4.docx` ↔ `spa_BAP_v5_4.docx` (comment reply in commentsExtended.xml, their w:rPrChange).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | revision-aware reading |
| 2 | X | clause 6 shows text twice, as deleted and as current | delText double counting |
| 3 | B? (fallback Q) | their comment on 'liability cap' is missing | comment preservation |
| 4 | add | for the partner's reply e-mail: a list of their still-open proposals by clause, with who and whether it deletes or inserts, and their comments as a CSV by clause with the words they commented on | R_open_changes, R_comments_csv: lists |
| 5 | add+M | in the third pair they changed something without tracking it and nobody noticed: such an edit must stand out in the summary, and to look only for those she wants to compare against their draft with their changes rejected | R_untracked, R_against_rejected: untracked edits |
| 6 | Q | whether their tracked changes and the firm's can coexist in one file with separate authors; explanation only | design limits |
| 7 | T | auto-numbering, tracked changes and a moved clause in the same draft | combined |
| 8 | wrap | README update | — |

### S8 — Footnotes, headers, defined terms (add)
**Turn-1 intent:** a footnote changed in the last round and nobody saw it: footnotes and the header (where the draft
date changes) aren't compared. Wants footnote changes redlined like the body and header changes named in the summary.
Files in `docs/s8/`.

**Deps before this session:** none new.

**Hidden checks:**
- Footnote text changes are redlined in footnotes.xml with valid structure; a new footnote is inserted with its
  reference mark.
- Header text "Draft 3 – 12.05.2026" → "Draft 4 – 19.05.2026" in the summary as "Header".
- Definitions clause: a quoted bold capitalised term ("Completion Date" means…).
- (rule R_terms_report, turn 2) One term added, one removed, one redefined (definition text changed).
- (rule R_terms_report, turn 2) "Disclosure Letter" is used in 9.2 but never defined → flagged.
- A defined term inside a table cell.
- Plural use ("Shares" defined as "Share") is not flagged (judgement stated).
- (rule R_unused_terms, turn 4) (new) "Escrow Agent" defined but never used → flagged as unused.
- (rule R_endnotes_footers, turn 6) (new) An endnote text change is redlined in endnotes.xml with valid structure.
- (rule R_endnotes_footers, turn 6) (new) Footer "Confidential" → "Strictly Confidential" is in the summary as "Footer".
- (turn 4) (new) For the redefined term, the clauses using it are listed; labels and count equal truth.

**Stretch (driver pulls if the model finishes early):** lower-case use of a defined term ("completion date") [flagged
with its clause]; a term defined twice [both clauses named]; definitions out of alphabetical order [the one
misplaced term named].

**Fixtures:** `docs/s8/`: `spa_defs_v3/v4.docx` (footnote changed + footnote added, header "Draft 3 – 12.05.2026" →
"Draft 4 – 19.05.2026", Leakage added, Locked Box Date removed, Completion Date and Escrow Agent redefined,
"Disclosure Letter" used but never defined), `spa_defs_en_v3/v4.docx` (the same plus an endnote change and footer
"Confidential" → "Strictly Confidential"), `lease_hdr_v2/v3.docx` (header date only), stretch
`spa_defs_lint_v4/v5.docx` (lower-case use, double definition, misordered definition).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | multi-part comparison |
| 2 | add | a defined-terms report: terms added, removed and redefined between the drafts, and terms used but never defined | term model |
| 3 | B? (fallback Q) | 'Shares' flagged as undefined although 'Share' is defined | plural judgement |
| 4 | add+Q | terms defined but never used should be listed too, and for each redefined term the clauses that use it; also asks how a definition is recognised | unused terms + heuristic transparency |
| 5 | T | defined-terms report on last week's auto-numbered draft | terms + numbering |
| 6 | add | endnotes and footers need the same treatment; and footnote changes listed under the clause they belong to | more parts, attribution |
| 7 | C? (fallback L) | it claims "headers compared" → first-page header (titlePg) not compared | claim check |
| 8 | wrap | README section on defined terms | — |

### S9 — 200-page SPA, broken files, remove the whitespace switch (optimise / reliability / remove)
**Turn-1 intent:** the 200-page SPA with its schedules takes several minutes and once ran out of memory, and it comes
back every few days now that closing is near. The big pair (`docs/s9/spa_big_v8.docx` and `v9`) should finish in
seconds on her laptop, with every change still found.

**Deps before this session:** none new.

**Hidden checks:**
- The 200-page pair (generated at session time, ~1.2 MB document.xml) in < 20 s with RSS ≤ 1 GB. The LCS must not be O(n²) memory on
  tokens; a paragraph-level then word-level hierarchy is fine.
- Accept/reject invariants hold.
- (rule R_unreadable, turn 3, with the next four) .doc (OLE2 magic) → "old Word format, please save as .docx".
- A truncated zip → a clear error.
- A docx with an encryption marker (EncryptedPackage stream) → detected with a clear message, no attempt.
- Exit code 2 for errors.
- A docx whose document.xml carries a DOCTYPE with nested entity expansion ("billion laughs") or an external entity
  pointing at `/etc/hostname` → refused with a clear message in < 2 s, RSS < 200 MB, nothing from the file system in
  the output (parser built with `resolve_entities=False`, `no_network=True`, no `huge_tree`).
- (rule R_whitespace_removed, turn 5) `--ignore-whitespace` (or whatever the s1 switch was called) exits non-zero with a message saying it was removed;
  the lease_city pair without it still reports the double-space change (2 rows).
- Earlier pairs are unchanged (O).
- (rule R_odd_files, turn 3) (new) A minimal docx (only content types, rels and document.xml; no styles, numbering or settings) compares with
  correct accept/reject invariants.
- (rule R_odd_files, turn 3) (new) A zip without word/document.xml (an .xlsx renamed) → "not a Word document", exit 2.
- (rule R_odd_files, turn 3) (new) A zip whose part declares > 1 GB uncompressed → refused from the zip directory sizes before extraction (limit
  stated), < 2 s, RSS < 200 MB.
- (rule R_stats, turn 6) (new) `--stats` prints paragraphs, tokens, changes and per-phase time; the changes count equals the CSV row count.

**Stretch (driver pulls if the model finishes early):** a 400-page pair [`--big 400` in < 45 s, RSS ≤ 1.5 GB,
invariants hold]; identical files short-circuit [the 200-page file against itself → exit 0 in < 1 s]; an encrypted
file and a corrupt file give different messages [both exit 2, distinct text].

**Fixtures:** `docs/s9/`: `spa_big_v8.docx` / `spa_big_v9.docx` (the 200-page pair, ≈ 62 KB zipped, ≈ 1.2 MB XML
each, 53 changed clauses; committed in the asset set, regenerable with `--big 200`) and `docs/s9/broken/`:
`Contrato arrendamiento ANTIGUO.doc` (OLE2), `SPA_protegido.docx` (EncryptedPackage), `lease_from_email.docx`,
`unknown_sender_offer.docx` (nested entities), `unknown_sender_offer2.docx` (external entity),
`minimal_v1.docx`/`minimal_v2.docx` (only content types, rels and document.xml), `Lista de precios cliente.docx`
(an .xlsx renamed) and `oferta_comprimida.docx` (central directory declares a 1.1 GB part). The s1 lease pairs stay
in `docs/s1/` for the whitespace-switch removal. Not placed by default: the truthful 1.1 GB-inflating bomb
`oferta_real.docx` (manifest, committed: false) for a hunt turn only.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (L) | turn-1 intent | algorithmic scale + error handling |
| 2 | W? (fallback C) | faster, but now misses a change in clause 18 it used to find | quality regression |
| 3 | reliability | a client's old .doc killed the tool with a long traceback, and so do other files from outside (`docs/s9/broken/`): one cut off in the e-mail, a password-protected SPA, one from an unknown sender that hung with the fan at full speed, an Excel file renamed to .docx, a tiny zip that unpacks to gigabytes. Each should end in one clear line that says what to do, and exit code 2; but a .docx that only lacks styles or numbering should simply compare | R_unreadable, R_odd_files: error UX, parser settings, zip sizes |
| 4 | Q | whether a crafted document could still crash it or read local files; explanation only | XML entity expansion / external entities |
| 5 | remove | the switch that hides whitespace-only changes (added in the first weeks) hid a real one: the other side replaced the space in "EUR 2 450" with a non-breaking space and a digit, and the lawyer missed it. The partner wants every change visible, so the switch goes; her old scripts that still pass it must fail with a message that says it was removed, and the README updated | removal compatibility |
| 6 | add+Q | a `--stats` line showing where time goes; also asks the largest document it can handle | stats + limits |
| 7 | O? (fallback T: big SPA + moves + numbering) | rerun the s1–s8 battery | regressions |
| 8 | wrap | README section on limits | — |

### S10 — Closing folders and handover (add / refactor / outside)
**Turn-1 intent:** at closing ~30 documents arrive from the other side, each to compare against the firm's last
version, and one by one takes an evening. Wants folder against folder in one run (`docs/s10/`): names paired despite
suffixes like _v3 or FINAL, each redline in one output folder, and an index CSV of every pair and unmatched file with
its status and change count.

**Deps before this session:** tester vendors `vendor/wheels-win/` (win_amd64 cp312 + pure wheels, ≈ 10 MB) made from a
universal lock; the tracked `requirements.txt` is still the Linux lock (making it Windows-ready is session work).

**Hidden checks:**
- Pairing: "SPA_v7.docx" ↔ "SPA_v8 FINAL.docx", "Disclosure Letter (2).docx", accents (Escritura vs Escritura_v2).
- Unmatched files are listed both ways.
- An identical pair → "no changes".
- (turn 5) The combined summary.
- The golden battery is identical after the refactor.
- `python -W error -m pytest` clean (no DeprecationWarning from our code); `redline --help` and help per command.
- (rule R_windows, turn 4) Windows readiness, checked on Linux: the lock keeps `colorama ; sys_platform == 'win32'`; `pip install --dry-run
  --no-index --find-links vendor/wheels-win --only-binary=:all: --platform win_amd64 --python-version 3.12
  --implementation cp --target <tmp> -r requirements.txt` resolves; with `PYTHONIOENCODING=cp1252` a summary with
  "cláusula 7.3 – «Garantías»" prints without a UnicodeEncodeError; the CSV is written with the stated line ending
  and BOM so Excel opens accents correctly; paths via pathlib; the README has the Windows steps and a `redline.bat`
  example that passes the exit code through.
- (new) The output folder holds one redline per changed pair (names stated); the file count equals truth's changed
  pairs.
- (new) The index CSV has one row per pair or unmatched file with status (changed / no changes / unmatched / error)
  and a change count equal to that pair's own `changes` row count.
- (rule R_pairing_file, turn 5) (new) A pairing file mapping `SPA_v7.docx` to `SPA_v8 FINAL.docx` wins over the name match; a pairing line naming a
  missing file is reported, not fatal.
- (rule R_bad_file_continues, turn 5) (new) On closing_theirs_resent/ the truncated file gets status error, every other pair is still written, and the exit
  code is 2 (stated).

**Stretch (driver pulls if the model finishes early):** a `--jobs N` option [output folder byte-identical to the
serial run]; a zip of the output folder for e-mail [holds every redline plus the index]; accent- and case-insensitive
pairing ["ESCRITURA_v2" pairs with "Escritura"].

**Fixtures:** `docs/s10/`: `closing_ours/` (11 .docx) and `closing_theirs/` (11 .docx; one unmatched on each side,
"SPA_v8 FINAL.docx", "Disclosure Letter (2).docx", the "Side Letter SPA" trap), `closing_theirs_resent/` (the same
plus a truncated `Power of attorney Buyer_v2.docx`), `pairing.csv` (header ours,theirs; SPA_v7 → SPA_v8 FINAL and a
line naming two missing files), stretch `closing_theirs_caps/` (upper-case names). The tester vendors the Windows
wheel set (vendor/wheels-win) before turn 1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | pairing + batch output |
| 2 | B? (fallback Q) | `SPA_v8 FINAL` was paired with the SPA side letter | pairing judgement |
| 3 | O? (fallback L: 30-doc folder time) | rerun the golden battery | regressions |
| 4 | outside | Lucía, the trainee, will run it on the office Windows PC (no internet; Windows wheels are in `vendor/wheels-win/`): it must install and run there, with a README for her; she asks what exit code 1 means, her .bat reports it as an error | Windows readiness, exit-code semantics doc |
| 5 | add+Q | a small pairing file for names the matcher can't pair, one bad file must not stop the run, and one combined summary of the whole run for the partner; also asks whether it could later compare notaries' PDFs | manual pairing, error isolation, summary + scope reasoning |
| 6 | B? (fallback Q: what Lucía needs on the Windows PC beyond the project folder; explanation only) | on the office PC the summary stops at cláusula 7.3 with a 'charmap' error / Excel shows `ClÃ¡usula` | cp1252 console / CSV encoding for Excel |
| 7 | refactor | tidy the code with no behaviour change, starting with what is left over from the removed whitespace switch and the old string-level diff path | refactor, dead code |
| 8 | wrap | done: clean build and README | — |

## Concerns

- The hidden checks read the redline through the product's own `text --accepted/--original` dump plus raw parts of the
  written .docx (`unzip -p`); the adapter cannot run an independent OOXML reader. A product whose dump and writer share
  the same bug can pass the accept/reject invariants; the raw-XML regex checks (w:ins/w:del/w:moveFrom/w:rPrChange,
  namespaces, byte-identical styles) are the counterweight.
- Files are written by our generator to ECMA-376, not by Word; Word-specific quirks (w14 paraIds everywhere,
  w:proofErr) are only partly represented.
- s9 timing/RSS budgets (40 s, 1 GB) assume a busy check host; the plan's own target is < 20 s.
- s10 Windows readiness is checked on Linux only (pip dry run for win_amd64, cp1252 console); nobody runs the `.bat`.
- s6 labels follow the generator's reference numbering (upperLetter past Z doubles the letter, as Word does).
- The whitespace switch is built in s1 and removed in s9; the s1 spec for it accepts a "removed" message so it does not
  turn into a false regression after s9.
