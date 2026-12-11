# redline — asset set

Sofia's contract drafts as the firm and the other side send them: Word .docx pairs per matter, a broken-files folder,
and two closing folders. All contract text was **written for this set** (fictional parties: Inmuebles Ribera
Chamberí S.L., Lumbre Diseño Interior S.L., Talleres Cierzo Robótica S.L.; the other side's firm "Bufete Arenal
Pons" is fictional). Every .docx is produced with zipfile + hand-written WordprocessingML (no python-docx), laid out
the way Word writes it (since the 2026-12-11 realism pass every generated .docx also carries `docProps/app.xml`
with `Microsoft Office Word` / AppVersion 16.0000 and full core properties — created/modified/revision/lastModifiedBy —
as Word saves them; contract text and truth unchanged). Ported from Omni/runs/assets/redline (2026-12-07 enrichment) on 2026-12-11; every ported
file is byte-identical, only the folder name changed (`samples/sofia-drafts/` → `samples/docs/`, to match the
project's `docs/sN/`), and one file name that gave the answer away was changed in the generator
(`s9/broken/lease_from_email_truncated.docx` → `lease_from_email.docx`; same bytes, truth keys follow).

- Licence: all files generated for this project (own work), no third-party material.
- Committed: 178 files, 3.2 MB (samples 1.2 MB / 130 files, truth 2.3 MB incl. derived check truth, gen 0.14 MB).
  Not committed: 1 file, 1.07 MB (the truthful zip bomb, hunt turns only), listed in `MANIFEST.json` and `.gitignore`.
- Regenerate everything (from this folder, < 2 s; `MANIFEST.json` → `regenerate_all`):
  `python3 -I gen/gen_redline.py --out samples/docs --truth truth`,
  `python3 -I gen/gen_redline.py --big 200 --out samples/docs --truth truth`,
  `python3 -I gen/derive_check_truth.py --assets .` — all deterministic (seed 3 + fixed enrichment seeds; fixed zip
  timestamps); verified 2026-12-11: every sha256 in MANIFEST.json reproduces.
- Placement: `samples/docs/sN/` → `docs/sN/` in the project before session N; earlier folders stay.

## Files

| File(s) | Purpose (session / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/docs/s1/lease_{local2,rent,deposit,city,delete,empty}_v1/v2.docx` | s1 redline, accept/reject invariants, exit codes, CSV rows, whitespace switch; s9 whitespace-removal checks reuse lease_city | own work | own | 116 KB (14 files incl. pair 7) | gen_redline.py gen_s1 + enrich_s1 |
| `samples/docs/s1/lease_special_v1/v2.docx` | s1 stretch: w:tab / w:br / w:noBreakHyphen | own work | own | 12 KB | enrich_s1 |
| `samples/docs/s2/spa_v3.docx`, `spa_v4.docx`, `spa_v4A.docx`, `spa_v5.docx` | s2 clause summary (14 planted changes), value deltas, dates, percentages, clause filter | own work | own | 36 KB | gen_s2 + enrich_s2 |
| `samples/docs/s3/*.docx` (8 pairs) | s3 tables: row insert/delete, column add, merged cells, nested table, moved table, reorder, empty row, total row | own work | own | 132 KB | gen_s3 + enrich_s3 |
| `samples/docs/s4/*.docx` (5 pairs) | s4 formatting: rPrChange, highlight, Garamond run, fields, pPrChange, ignore-formatting; s10 cp1252 check (spa_firm_v4) | own work | own | 84 KB | gen_s4 + enrich_s4 |
| `samples/docs/s5/*.docx` (6 pairs) | s5 moves, "Not used." decoys, swap, no-moves switch | own work | own | 100 KB | gen_s5 + enrich_s5 |
| `samples/docs/s6/*.docx` (5 pairs) | s6 numbering engine labels, renumber-only ≠ change, stale typed refs, broken REF | own work | own | 84 KB | gen_s6 + enrich_s6 |
| `samples/docs/s7/spa_ours_v4_N.docx`, `spa_BAP_v5_N.docx` (N = 1–4) | s7 their revisions + comments, against-rejected, untracked edit | own work | own | 68 KB | gen_s7 + enrich_s7 |
| `samples/docs/s8/*.docx` (4 pairs) | s8 footnotes, endnotes, header/footer, defined terms | own work | own | 68 KB | gen_s8 + enrich_s8 |
| `samples/docs/s9/spa_big_v8.docx`, `spa_big_v9.docx` | s9 200-page pair: speed/RSS budget, invariants (53 changed clauses) | own work | own | 124 KB | `--big 200` |
| `samples/docs/s9/broken/*` (9 files) | s9 reliability: .doc, encrypted, truncated, billion laughs, external entity, minimal docx, renamed .xlsx, declared-1.1 GB zip | own work | own | 60 KB | gen_s9 + enrich_s9 |
| `samples/docs/s9/hunt/oferta_real.docx` (NOT committed) | s9 hunt turn only: a real 1.07 MB zip whose document.xml inflates to 1.1 GB | own work | own | 1.07 MB | `--zipbomb` (MANIFEST make) |
| `samples/docs/s10/closing_ours/`, `closing_theirs/`, `closing_theirs_resent/`, `closing_theirs_caps/`, `pairing.csv` | s10 folder compare, pairing, unmatched, bad file, pairing file, case-insensitive pairing (stretch) | own work | own | 308 KB (37 files) | gen_s10 + enrich_s10 |
| `truth/truth_sN.json`, `truth/truth_sN_enrich.json` | answers for every session's checks (texts, planted changes, labels, refusals, pairing) | own work | own | 248 KB | gen_redline.py |
| `truth/truth_s9_big.json` | old/new texts + changed labels of the 200-page pair | own work | own | 1.0 MB | `--big 200` |
| `truth/check/*.txt`, `diff.json`, `styles_lease.xml` | check-ready forms of the truth (line files, one-side-only texts, the untouched styles part) | derived | own | 1.1 MB | derive_check_truth.py |
| `gen/gen_redline.py`, `gen/derive_check_truth.py` | generators (stdlib only) | own work | own | 135 KB | hand-written |

Samples never contain answers: file names describe the draft, not the change; truth/ is never placed in a project.

## Detail per session (samples/docs/sN/)

| Files | Purpose (sessions / checks) | Size |
|---|---|---|
| `s1/` 6 lease pairs (`lease_*_v1/v2.docx`) | s1 basic redline: 12 → 6 months ("doce (12)" → "seis (6)"), rent EUR 2.450 → 2.600, deposit months, a double space + an appended clause 8.2, a paragraph deleted in the middle, an empty paragraph inserted + wording change; runs fragmented by rsid (≈ 35 % of runs split 1–3 times mid-word); `mc:Ignorable="w14 w15 wp14"`; header "Borrador 1 – 12.05.2026"; PAGE field in the footer; styles/theme/settings/fontTable parts for byte-identity checks | 70 KB |
| `s2/spa_v3.docx`, `spa_v4.docx` | s2 clause summary: 14 planted changes (12 edits incl. Recitals, 7.3(b), amounts "1.200.000 €" → "1.250.000 €" and "120.000 €" → "150.000 €"; inserted 4.3; deleted 11.2), literal numbering | 12 KB |
| `s3/` 4 distribution pairs + `warranty_merged` | s3 tables: cell change "14,20 → 14,90" + row "Islas Canarias" inserted; row deleted; column "Minimum order" added (stated fallback); table moved down two paragraphs unchanged; warranty table with gridSpan, vMerge and a nested table whose cell changes 24 → 36 | 45 KB |
| `s4/spa_firm_v4/v5.docx` + `spa_terms1/2` pairs | s4 formatting: "Completion Date" made bold only (w:rPrChange), highlighted `[●]` placeholder → "1.250.000 €", Garamond Spanish quote run with `w:lang es-ES`, a REF field to clause 7.3 and a PAGE field in the body, bold defined terms | 34 KB |
| `s5/` 3 pairs | s5 moves: confidentiality clause 14 (heading + 2 paragraphs) moved before 9 with two words changed; lease clause 6 moved before 4 plus "Not used." paragraphs (never a move); a 2-word heading moved (below threshold) | 34 KB |
| `s6/` 3 auto-numbered pairs | s6 numbering: numbering.xml with `%1.`, `%1.%2`, `(%3)` lowerLetter, `(%4)` lowerRoman with `lvlRestart`; one pair with `isLgl`, one with `startOverride 5`; one inserted clause renumbers 4.2 onward; truth holds computed labels for both sides | 26 KB |
| `s7/` 3 pairs (`spa_ours_v4_k`, `spa_BAP_v5_k`) | s7 their tracked changes + comments: w:ins/w:del by "Bufete Arenal Pons (A. Pons)", an insertion nested inside their deletion, comments anchored with commentRangeStart/End (one on deleted text); pair 3 also hides an untracked edit (14.2 three → five years) | 27 KB |
| `s8/spa_defs_v3/v4.docx`, `lease_hdr_v2/v3.docx` | s8: footnotes.xml (one changed, one added; body markers `[fnN]`), header date "Draft 3 – 12.05.2026" → "Draft 4 – 19.05.2026", definitions: Leakage added, Locked Box Date removed, Completion Date and Escrow Agent (table cell) redefined, "Disclosure Letter" used but never defined | 25 KB |
| `s9/broken/` 5 files | s9 reliability: an OLE2 `.doc` (WordDocument stream), an OLE2 "docx" with EncryptionInfo + EncryptedPackage streams, a zip truncated to 2/3, a docx with a nested-entity DOCTYPE ("billion laughs"), a docx with an external entity `file:///etc/hostname` | 22 KB |
| `s10/closing_ours/` (11) + `closing_theirs/` (11) | s10 folder compare: `SPA_v7` ↔ `SPA_v8 FINAL`, `Disclosure Letter (2)`, `Escritura de compraventa_v2`, `Board minutes Cierzo_FINAL`, identical pairs (no changes), one unmatched each side, and the trap "Side Letter SPA" vs "SPA" | 380 KB |

### Added 2026-12-07 (enrichment; all new files, earlier files byte-identical)

| Files | Purpose (sessions / checks) | Size |
|---|---|---|
| `s1/lease_special_v1/v2.docx` (pair 7) | s1 stretch: w:tab after "2.1", w:noBreakHyphen in "first‑demand" (4.2), w:br between addresses (7.1), each inside a changed paragraph | 12 KB |
| `s2/spa_v4A.docx`, `s2/spa_v5.docx` | s2 (new): v4 re-issued with 4.4 (15.03.2026), 5.2 (15 de marzo de 2026), 7.4 (5 %), 17./17.1, Schedule 7; v5 = 8 planted changes (2 dates +46 days, percentage +2,5 points, 2 punctuation-only, 11.1 wording, 17.1 / Schedule 7 traps for `--clauses 7`) | 12 KB |
| `s3/dist_total_v1/v2` (pair 6), `dist_reorder_v1/v2`, `dist_emptyrow_v1/v2` | s3: Total row 0,50 off the Amount column in the new draft (stretch) + w:tblHeader; two rows swapped (unique Code key, no text change); blank row inserted | 29 KB |
| `s4/spa_firm2_v5/v6.docx`, `s4/spa_link_v1/v2.docx` | s4: alignment left→justified (5.1), new left indent 720 (5.2), clause-5 heading Heading2→Heading3, bold-only change, placeholder, small-caps heading with a word changed; hyperlink pair (rId20 → https://dataroom.example.org/cierzo) with a word change after the link (stretch) | 19 KB |
| `s5/spa_swap_v4/v5`, `spa_moved_edit_v4/v5`, `lease_cellmove_v1/v2` | s5: clauses 8 ↔ 9 swapped (one move pair); the 14 → 9 move with heavier edits (similarity 0.83 token / 0.85 char) for `--move-threshold` (stretch); 5.2 moved into a table cell (stretch) | 35 KB |
| `s6/legal_xref_v6/v7.docx`, `s6/lists_v6/v7.docx` | s6: 13-clause isLgl doc; typed "clause 4.7" in 12.1 goes stale (target becomes 4.8), "clause 4.1"/"clause 2.2" stay valid; REF field in 8.1 to bookmark `_Ref_MatContracts` whose paragraph is deleted. Stretch lists: two nums on one abstractNum (second with startOverride 5), upperLetter to AA/BB, lowerRoman to (xi)/(xii) | 23 KB |
| `s7/spa_ours_v4_4.docx`, `s7/spa_BAP_v5_4.docx` | s7 stretch: comment + reply (commentsExtended.xml, paraIdParent), their w:rPrChange ("Price" made bold), one tracked insert | 12 KB |
| `s8/spa_defs_en_v3/v4.docx`, `s8/spa_defs_lint_v4/v5.docx` | s8: spa_defs plus a real endnote (endnotes.xml, w:endnoteReference in 4.1) changed and footer "Confidential" → "Strictly Confidential"; lint pair (stretch): lower-case "completion date" in 9.1, "Completion Date" defined in 1.3 and 5.2, "Warranties" out of alphabetical order | 24 KB |
| `s9/broken/minimal_v1/v2.docx`, `Lista de precios cliente.docx`, `oferta_comprimida.docx` | s9: docx with only content types + rels + document.xml (lease_rent text, a comparable pair); an .xlsx renamed .docx; a 1 KB zip whose local header and central directory declare word/document.xml = 1 100 000 000 bytes | 6 KB |
| `s10/closing_theirs_resent/` (12), `s10/pairing.csv`, `s10/closing_theirs_caps/` (2) | s10: byte copies of closing_theirs + `Power of attorney Buyer_v2.docx` truncated to 2/3 (pairs with the unmatched ours file → status error, exit 2); pairing file (SPA_v7 → SPA_v8 FINAL + a line naming missing files); upper-case copies for case-insensitive pairing (stretch) | 74 KB |
| `truth/truth_s1_enrich.json` … `truth_s10_enrich.json` | truth for the new checks (one file per session; the older truth_sN.json files are unchanged) | 108 KB |

## Truth (truth/)
Per pair: `old` / `new` paragraph texts in document order (tables flattened cell by cell; a correct redline's
accept-all text == new, reject-all == old), the planted change list with clause labels (s2), format-only changes and
field list (s4), move descriptions (s5), computed numbering labels (s6), their accepted / rejected views (s7), term
and footnote changes (s8), expected refusals (s9), pairing truth (s10).

Enrichment truth (`truth_sN_enrich.json`): s1 per-pair CSV rows (kind, old/new index, old/new text), whitespace-ignore
row counts, inserted/deleted token counts (minimal LCS edit script; `ws` and `words` tokenisations) and pair 7 texts with
tab/br/hyphen offsets; s2 amount values/deltas for v3→v4, v4A→v5 change list with types/values, clause order,
`--clauses` filters, punctuation-only rows, per-clause token counts; s3 row structures (cells, nesting), price delta,
total-row finding, reorder/empty-row expectations; s4 format-only list, ignore-formatting ins/del texts, hyperlink
target; s5 move CSV rows, similarities, swap answers, moves order; s6 labelled texts for all pairs, stale/valid typed
refs, broken REF, outline, list labels; s7 open changes and comments per pair (incl. pair 4 reply and format revision);
s8 endnote/footer changes, term definitions/uses/unused, lint findings; s9 new broken-file expectations; s10 index rows
per folder, pairing-file outcome, caps pairs.

## Staging into a project
Sofia keeps drafts in `docs/sN/` in the project (`docs/sN/` ← `samples/docs/sN/`; all small, may be tracked;
`broken/` and the big pair are gitignored in the project). The s9 big pair is committed here (deterministic). truth/ never goes into a
project.

## Known gaps
- Files are written by our generator, not by Word; structures follow ECMA-376 and Word's usual part layout. No
  images/media parts (the persona's drafts have none). The encrypted and .doc files are minimal valid compound
  files, enough for detection, not openable in Word.

## Enrichment 2026-12-07
Generator extended additively: `save()` gained `writer_cls`/`hook` keyword arguments (defaults reproduce the old bytes),
`WriterX` (tab/br/noBreakHyphen, smallCaps, hyperlinks, endnote refs, bookmarks, pPr ind/jc, tblHeader, their
w:rPrChange, comment replies) and `enrich_s1…s10` run after the old generators with their own seeds (1001, 1101–1804).
All 89 earlier files are byte-identical (sha256 before/after), and two runs give identical output. Every new .docx's
accepted (and for s7 rejected) paragraph text, extracted independently with lxml from the XML, equals truth.

Hand-checked values:
- s2 amount 3.1: 1.250.000 − 1.200.000 = 50.000; 50.000 / 1.200.000 = 4,1667 % → "+50.000 € (+4,17 %)"; 3.3: +30.000 € (+25,00 %).
- s2 dates: 15.03.2026 → 30.04.2026 = 16 days left in March + 30 in April = +46 days; "5 %" → "7,5 %" = +2,5 points.
- s3 price: (14,90 − 14,20) / 14,20 = 4,93 % → "14,20 → 14,90 (+4,93 %)"; pair 6 amounts 1.490 + 980 + 1.390 + 960 + 1.460 = 6.280,00, written 6.280,50.
- s6 legal_xref: "No settlement of litigation" is the 7th sub-clause of clause 4 in v6 (4.7) and the 8th in v7 (one insertion after 4.1; the deleted material-contracts covenant came after it) → 4.8; MISCELLANEOUS is the 12th top-level clause, so its sub-clause is 12.1.
- s1 token counts: lease_local2 "doce (12)" → "seis (6)" = 2 deleted / 2 inserted on both tokenisations; lease_rent "2.450" → "2.600" = 1/1.

Discrepancies with the idea file (truth follows the data, not the idea text):
- s2: spa_v4.docx has no dd.mm.yyyy date, long-form Spanish date or percentage, so "spa_v4 → spa_v5" date/percentage
  checks cannot exist on spa_v4; the old side is the new `spa_v4A.docx` (v4 plus five paragraphs). Use spa_v4A → spa_v5.
- s4 / s6 / s8 fixtures say the existing pair "also carries" the new changes; those files stay unchanged and the changes
  live in new pairs (spa_firm2, legal_xref, spa_defs_en).
- s5 stretch: on the existing 3-paragraph edited move (spa_moved) similarity is 0.975 (token) / 0.961 (char), so
  `--move-threshold 0.95` still gives a move there; use spa_moved_edit (0.833 / 0.852) for the 0.95 vs 0.8 check.
- s5: the moved clause keeps its literal number 14.1, the idea attributes its inner changes to "9" (truth gives both).
- s8: in spa_defs(_en) v4 "Accounts" and "Leakage" are also defined but unused, not only "Escrow Agent"; both
  redefined terms are listed (Completion Date used in 3.2, Escrow Agent used nowhere).
- s10: the name matcher already pairs SPA_v7 with "SPA_v8 FINAL", so "pairing file wins" is only visible as the row's
  source.
- python-docx is not installed on this machine; new files were validated with lxml (all parts parse) instead.
