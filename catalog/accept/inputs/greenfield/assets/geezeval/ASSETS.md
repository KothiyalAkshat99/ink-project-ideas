# geezeval assets: an Addis Ababa lab's OCR eval sets, model outputs and notes

`gen/build_all.py` (Python 3.11+ and Pillow) builds everything from the committed corpus lines and font.

Regenerate: `python3 -I gen/build_all.py` (about 25 s: eval sets with page PNGs, model outputs, notes, check inputs,
truth); `python3 -I gen/build_all.py --big` also writes the 100,000-line archive set and its model output (36 MB,
gitignored). The PNGs and the boxes in the manifests come from one Pillow/FreeType run (Pillow 12.1.1 here): another
version may move glyph pixels, so regenerate both together. Text files do not depend on Pillow. MANIFEST.json holds
every file's sha256 and command.

**Real material.**
- Text: printed lines cut from 10 Amharic and 22 Tigrinya Wikipedia articles (am.wikipedia.org, ti.wikipedia.org;
  plain-text extracts fetched 2026-12-14 through the MediaWiki API). Titles and permanent revision ids are in
  `gen/corpus/am_ATTRIBUTION.tsv` and `gen/corpus/ti_ATTRIBUTION.tsv`. Licence: CC BY-SA 4.0 (attribution: the
  Wikipedia contributors of each article, see the revision history at the recorded revision). Lines are 18–52
  characters, at least 85 % Ethiopic, no tabs or zero-width characters; articles on wars and political violence were
  skipped. The eval-set references and the generated outputs are adaptations and stay under CC BY-SA 4.0.
- Font: Noto Sans Ethiopic Regular (unhinted TTF, v2.102, github.com/notofonts/ethiopic release
  `NotoSansEthiopic-v2.102.zip`, zip sha256 4e3e53aa1586344ba842f310ab35c65281fa11e8cc2d259613ad06a9ae994d52),
  SIL Open Font License 1.1 (`gen/fonts/OFL.txt`). Used only to render the page images.

**Generated.** Model outputs are the references with seeded, spaced single edits of known class (vowel order,
palatal partner row, homophone row, space, punctuation, deletion, insertion), at least four characters apart so every
line's edit distance equals the number of edits; edits that a language's folding profile removes are not counted.
The lab, the models, the partner labs, Dawit, Annika and Selam are fictional.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/evalsets/am_synth_v1/` (`manifest.tsv`, `README.txt`, `pages/` 20 PNGs) | Amharic v1 set, 400 lines, clean/scan/fax pages | s1– | Wikipedia + render | CC BY-SA 4.0 | 2.1 MB | write_v1_set() |
| `samples/evalsets/ti_synth_v1/` (15 PNGs) | Tigrinya v1 set, 300 lines | s3– | same | CC BY-SA 4.0 | 1.6 MB | write_v1_set() |
| `samples/evalsets/am_ti_primer_v2/` (`.jsonl`, `images/` 8 PNGs) | bilingual v2 set, 160 lines, per-line language, polygons | s5, s7 | same | CC BY-SA 4.0 | 1.1 MB | main() |
| `samples/evalsets/am_news_v3_preview.jsonl` | draft v3 file, must be refused | s5 | generated | CC0 | <1 KB | main() |
| `samples/outputs/baseline-2511/*.tsv`, `samples/outputs/convtr-2602/{am_synth_v1,ti_synth_v1,am_ti_primer_v2}.tsv` | model outputs | s1–s10 | generated from the references | CC BY-SA 4.0 | 0.2 MB | corrupt() |
| `samples/outputs/partner-crnn-v4/ti_synth_v1.tsv` | partner outputs: BOM, CRLF, ፡፡ and `::`, ASCII colons, ZWJ | s6 | same | CC BY-SA 4.0 | 40 KB | main() |
| `samples/evalsets/archive_100k_v2/archive_100k_v2.jsonl`, `samples/outputs/convtr-2602/archive_100k_v2.tsv` (not committed) | 100,000 text-only lines; 0.4 % repeated outputs, 0.3 % blank | s9 | same | CC BY-SA 4.0 | 22.4 + 14.0 MB | build_big() with `--big` |
| `samples/notes/normalisation_am.md`, `normalisation_ti.md` | the two folding profiles | s1, s3 | written for the card | CC0 | 2 KB | PROFILES_NOTE_* |
| `samples/notes/sera_table.tsv` | SERA table (planted s2, removed s8) | s2 | written for the card | CC0 | 3 KB | sera_table_text() |
| `samples/notes/error_classes.md` | class definitions | s4 | written for the card | CC0 | 1 KB | ERROR_CLASSES |
| `samples/notes/evalset_format_v2.md` | v2 format | s5 | written for the card | CC0 | 1 KB | V2_FORMAT |
| `samples/notes/partner_mail_2026-02-03.txt` | the partner's report (1.2 % vs 2.9 %) | s6 | written for the card | CC0 | 1 KB | PARTNER_MAIL |
| `samples/notes/sera_feedback_2026-03-02.txt` | reason to remove SERA | s8 | written for the card | CC0 | 1 KB | SERA_RETIRE |
| `samples/notes/release_gates.toml` | gate rules | s10 | written for the card | CC0 | 1 KB | GATE_RULES |
| `check_inputs/bad/unknown_ids.tsv` | robustness hunts (never staged) | s1 | generated | CC BY-SA 4.0 | 1 KB | main() |
| `truth/geezeval.json` | every score, class count, error location, the gate verdicts, the Ethiopian date, the archive CER and DP-cell counts | all | generator | CC0 | 20 KB | main() |
| `truth/eval_*.csv`, `scores_*.csv`, `classes_*.csv`, `errors_*.csv` | CSV truths for csv-equal | s1–s7 | generator | CC0 | 60 KB | main() |
| `gen/corpus/*`, `gen/fonts/*` | generator inputs | — | Wikipedia / Noto | CC BY-SA 4.0 / OFL 1.1 | 0.7 MB | fetched once |

**Truth facts (for the session plans).** CER/WER are exact rationals (edits / reference characters after the line's
profile). Tigrinya convtr-2602 CER 2.23 % with the Tigrinya table, 2.07 % with the Amharic table (the H14 trap).
Partner crnn-v4: 2.94 % before the s6 rules, 1.19 % after. Archive (s9): CER 2.78 %, a full alignment table fills
about 256 million cells, a doubling band about 19.7 million; the check bound is 2 × the doubling count. Gate (s10):
convtr-2602 passes every CER and the WER rule but its Tigrinya homophone errors rise 9 → 22, so it is blocked;
9 January 2026 = ጥር 1 2018 ዓ.ም.
