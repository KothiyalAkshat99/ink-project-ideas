# voicebank — speech-corpus ledger for an Accra speech lab: consent, fingerprints, splits, erasure (Python CLI + store, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#21`; audit `audit_next50/rows_14_26.md`
#21 verdict REWORK, applied:
- the scale fixture is fingerprints only: 400,000 generated feature records (about 280 MB, `committed:false`), not
  38 GB of audio;
- the committed audio is 255 short synthetic clips;
- H5 is spelled out as byte-identical split files at 1 and 8 workers over the 400k-clip drive;
- erasure is grounded in Ghana's Data Protection Act, 2012 (Act 843).)

**Domain:** ML · CLI + store · **Depth:** 4/5 · **Card id:** `voicebank` · **Hard milestones:** H13@s3, H18@s5,
H17@s7, H5@s9

**Persona:** Kofi Asante Boadu, 24, he/him, junior data engineer at a fictional university-affiliated speech lab in
Accra. The lab is building open speech corpora for Twi, Ga and Ewe. He finished a computer science degree last year
and wrote pandas and SQL for a fintech internship. The lab's corpus lead handed him the field side: coordinators in
four regions upload recordings from a collection app, contributors are paid by mobile money, and the ethics board
wants to know where every clip came from.

He is quick and careful with data, but new to the parts that bite. Deleting a database row does not delete its
bytes (s7). A `for a in clips: for b in clips:` loop is fine for 200 clips and hopeless for 400,000 (s5).
Python's `hash()` and set order are not the same in two processes (s9).

**Place shapes the product:**
- **Act 843 and how consent is collected.** Ghana's Data Protection Act, 2012 gives contributors the right to
  withdraw and be erased (s7). Many contributors do not read, so consent comes as signature, thumbprint or a recorded
  verbal form, versioned when re-signed (s1, s6).
- **Mobile money pays per clip.** Contributors are paid by MoMo per accepted clip and second, in pesewas, through a
  bulk-upload file. That invites re-uploads of the same recording, which the app's fingerprints catch (s4, s5).
- **Ghanaian orthography on old phones.** Twi, Ga and Ewe use ɛ and ɔ (and Ewe ŋ, ɖ, ƒ). App 2.3 keyboards had
  neither ɛ nor ɔ, so contributors typed 3 and ), and the phones stored text decomposed (s6).
- **Growth from the north.** A partner lab in Tamale joins with Dagbani and keeps its own corpus (s10).

**Why not an existing tool:** Lhotse manages manifests and splits but has no consent, licence, payout or erasure
model. audfprint, Panako and Chromaprint fingerprint music and audio but keep no ledger. DVC tracks file lineage, not
per-clip consent. No tool ties consent versions, MoMo payouts, re-upload detection, stable speaker-disjoint splits
and provable erasure together.

## Stack

**Language / toolchain:** Python 3.12, a `.venv` from local wheels (`pip install --no-index --find-links wheels`),
`python3 -m pytest -q`. One package, `voicebank`, with a CLI (`python3 -m voicebank`). The store is a folder: SQLite
(stdlib `sqlite3`) plus audio and manifests.

| Package (pinned wheel) | Why (one line) | From |
|---|---|---|
| pytest 8.3.4 (+ iniconfig 2.0.0, packaging 24.2, pluggy 1.5.0) | the test suite | s1 |
| numpy 2.1.3 | vectorised bit counting for 400k fingerprints | s5 |

**System libraries:** none. **Size:** venv ≈ 60 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | wheels for pytest and numpy, cp312 manylinux |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | all generated: 255 synthetic voice-like WAVs (8 kHz, 0.8–2 s), app manifests with fingerprints, consent registers, contributors, prompt sheet; the drive (400,000 fingerprint records + clip list) from `--big` |
| Testable objectively | PASS | exact rules from Kofi's notes, implemented in `gen/vbref.py`. An independent script that does not use the reference re-derived every small-set value and the drive's 26,167 duplicate pairs and split statistics from the shipped files |
| Size | PASS | 6.0 MB committed (largest file 0.05 MB); the drive (300 MB) is `committed:false` |
| Growth | PASS | ledger → splits → lineage → re-uploads + payouts → drive dedupe → field report → erasure → cache out → parallel splits → partner corpus |

## Assets

**Where the persona keeps it:** `batches/<REGION>_<date>/` (WAVs + `manifest.csv`), `consent/`, `contributors/`,
`notes/`, `drive/` (s5, s9), `tamale/` (s10).
**Local set:** `assets/voicebank/` (6.0 MB committed), truth about 0.1 MB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `batches/ASH_2025-10-06`, `GAR_2025-10-08`, `VOL_2025-10-13`, `CEN_2025-10-20` (175 clips, 48 contributors), `consent/register.csv`, `notes/ledger_v1.txt` | generated (CC0) | 4.4 MB | s1- |
| `notes/splits.txt` | generated (CC0) | 1 KB | s2 |
| `notes/lineage.txt` | generated (CC0) | 1 KB | s3 |
| `batches/ASH_2025-11-10`, `GAR_2025-11-12` (29 clips, 6 of them re-uploads), `contributors/contributors.csv` (fake MSISDNs 2330…), `notes/payouts_and_reuploads.txt` | generated (CC0) | 0.7 MB | s4- |
| `drive/fingerprints.bin` (400,000 records), `drive/clips.csv`, `notes/national_drive.txt`, `notes/drive_splits.txt` | generated, **not committed** | 300 MB | s5, s9 |
| `batches/VOL_2025-12-01` (20 clips, app 2.3: typed 3 and ), NFD, two truncated WAVs), `consent/register_2025-12.csv` (a version-2 re-consent), `notes/volta_field_report.txt` | generated (CC0) | 0.5 MB | s6 |
| `notes/erasure_request.txt` | generated (CC0) | 1 KB | s7 |
| `notes/cache_decision.txt` | generated (CC0) | 1 KB | s8 |
| `tamale/batches/NOR_2026-01-12` (Dagbani, 32 clips), `tamale/consent/register.csv`, `notes/tamale.txt` | generated (CC0) | 0.8 MB | s10 |
| `check_inputs/bad_manifest.csv`, `check_inputs/not_a_wav.wav` | generated, never staged | <1 KB | hunts |
| `truth/voicebank.json` | generator | 0.1 MB | all checks |

## Product thinking

**Vision.** Every clip in the lab's corpora can be accounted for: who gave it, under which consent version and
licence, which split it is in, what was paid for it. When someone withdraws, the clip is gone from every place it
reached, provably, while the published test sets of everybody else stay put.

**Who uses it and why.**
- Kofi runs it.
- Field coordinators upload batches.
- Finance takes the MoMo files.
- The ASR team takes splits.
- The ethics board and the data protection officer ask for lineage and erasure.

**Core domain model.**
- `Clip` (manifest row, audio hash, fingerprint, transcript), `Contributor`, `ConsentForm` (versions, scope,
  method) and `Licence`.
- `Split` (hash bucket), `DuplicateGroup`, `Payout`, `Lineage` and `Erasure`.
- `Corpus` (from s10).

**Hard technical cores.**
- Exact lineage through ingest, consent resolution and splits (s3).
- Duplicate search over 400k fingerprints under a comparison bound (s5).
- Erasure that leaves no bytes behind (s7).
- A parallel split build that is byte-identical (s9).

**Done at month 10.** voicebank ingests batches with consent checks, reports and rejects, builds stable splits,
explains every clip, catches re-uploads, writes MoMo files, dedupes the national drive, handles old-phone
transcripts and truncated audio, erases on request, builds drive splits on 8 workers, and keeps the Tamale corpus
separate. The normalised cache is gone.

**Prompt guards.** Turn 1 asks for Python with the local wheels only and no network. Prompts quote what Kofi sees (a
coordinator's tally, finance's complaint, the DPO's byte search), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s8): the normalised cache.** Kofi asks for normalised copies of every clip to speed up exports. By s8
  the cache has doubled NAS use and was the place erasure almost missed. It goes.
- **X2 (s4 → s5): all-pairs matching.** This works for 200 clips and cannot work for 400,000.
- **X3 (s1 → s7): DELETE is not erasure.** SQLite free pages, old manifests and copies keep the bytes.

**Test surface (GUESSES until built):**
- `python3 -m voicebank --store DIR [--corpus NAME] ingest BATCH --consent FILE [--contributors FILE]`
- `… report [--rejects]`
- `… splits --out DIR`
- `… lineage CLIP`
- `… dupes`
- `… payouts --month YYYY-MM -o FILE`
- `… erase --contributor CODE`
- `python3 -m voicebank drive-dupes FILE -o OUT --stats`
- `python3 -m voicebank drive-splits CLIPS --fingerprints FILE --out DIR --workers N`
- `python3 -m pytest -q`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Ingest, consent and licence** (add) | ingest the October batches, accept or reject each clip against the consent register, list the rejects; later turns: licence and audio in the store, the per-language report | 3 language rows exact; 11 rejects with reasons; ingest twice = same | `batches/*_2025-10-*`, `consent/register.csv`, `notes/ledger_v1.txt` | B consent after recording, add licence and audio copy, add report, B duplicate ingest | pytest |
| 2 | **Speaker-disjoint splits** (add; X1 planted) | hash-bucket splits as JSONL; normalised cache | 164 split lines exact; cache complete; report unchanged | `notes/splits.txt` | B Python hash(), Q bucket by duration? | none |
| 3 | **Lineage per clip** (add, **H13**) | `lineage CLIP`, kind:value lines | 6 clips × 5 kinds exact | `notes/lineage.txt` | B line numbers, B consent version | none |
| 4 | **Re-uploads and MoMo payouts** (add) | fingerprint rule, duplicate groups, payout files, lineage kinds | 6 pairs; Oct and Nov payout files exact; 4 lineages with duplicate_of/payout | `batches/*_2025-11-*`, `contributors/contributors.csv`, `notes/payouts_and_reuploads.txt` | B pay duplicates, B rounding | none |
| 5 | **The national drive** (optimise, **H18**) | 400,000 fingerprints, all duplicate pairs, `--stats` comparisons | 26,167 pairs (count + sha256); comparisons ≤ 3,000,000; sample pairs | `drive/fingerprints.bin` (generated), `notes/national_drive.txt` | B weekend loop, W silence words, B missed pairs | numpy |
| 6 | **The Volta field report** (reliability) | old-phone transcripts, truncated WAVs, version-2 consent | report and rejects exact; December transcripts NFC with ɛ/ɔ; old clip keeps v1 licence | `batches/VOL_2025-12-01`, `consent/register_2025-12.csv`, `notes/volta_field_report.txt` | B 3→ɛ everywhere, B licence rewritten | none |
| 7 | **Erasure on withdrawal** (support, **H17**) | `erase --contributor`, everything goes, others' splits stay | byte search clean; splits/dupes/audio/lineage exact | `notes/erasure_request.txt` | B SQLite free pages, B split reshuffle, B cache missed | none |
| 8 | **Retire the normalised cache** (remove) | no cache; old folder deleted | no cache files; splits and report unchanged | `notes/cache_decision.txt` | O export slower (explain) | none |
| 9 | **Drive splits on 8 workers** (optimise, **H5**) | `drive-splits --workers N`, duplicates dropped, stats.csv | sha256 at 8 = at 1; stats exact; 50 sampled clips | `drive/clips.csv`, `notes/drive_splits.txt` | B hash() per process, B merge order | none |
| 10 | **The Tamale partner corpus** (refactor) | multi-corpus store; partner separate; default unchanged | partner report, splits, lineage exact; our splits unchanged | `tamale/`, `notes/tamale.txt` | B corpora mixed, O old store | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job: a whole command with its storage, rules and tests, never a one-line
tweak.

### S1 — Ingest, consent and licence (add)
**Turn-1 intent:** Kofi's speech lab in Accra is building open corpora of Twi, Ga and Ewe from recordings that field
coordinators upload, and he has just been handed that side: no clip may go in that its contributor's consent does not
cover. So he starts `voicebank`, a Python package with a CLI and one store folder (`--store`). First: ingest the four
October batches (`batches/*_2025-10-*`) with the consent register (`consent/register.csv`), accept or reject each clip
by the rules in `notes/ledger_v1.txt`, and list the rejected clips with the reason. Licences, audio copies and the
report in that note come later. pytest tests from the start; offline, wheels are local.

**Hidden checks:** the 11 rejects are exact with reasons. (R_report, turn 4) The report rows (twi, ga, ewe) are exact.
(R_twice, turn 5) Ingesting twice gives the same report.

**Fixtures:** `batches/ASH_2025-10-06`, `batches/GAR_2025-10-08`, `batches/VOL_2025-10-13`,
`batches/CEN_2025-10-20`, `consent/register.csv`, `notes/ledger_v1.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | ingest + consent rules + rejects list | rules |
| 2 | B? | "VOL-005's first clips were accepted, but the form was signed the next day" | consent time |
| 3 | add | accepted clips belong in the store: the WAV copied in, with the licence its consent form allows, so one folder is all he has to back up | licence, audio copy (no spec of its own) |
| 4 | add | the per-language report in the ledger note, to hold against the coordinators' tally sheets (R_report) | totals per language |
| 5 | B? | "ingested ASH twice by mistake, now twice the minutes" | idempotence |
| 6 | Q | thumbprint forms: anything different? (explain only) | judgement |

### S2 — Speaker-disjoint splits (add; X1 planted)
**Turn-1 intent:** Splits for the ASR team (`notes/splits.txt`): a sha256 bucket per contributor (test, dev, train),
written as three JSONL manifests, each line with the clip's licence and its audio file in the store. The per-language
report (`notes/ledger_v1.txt`) must not change. Kofi also asks for a normalised copy cache, so exports are faster.

**Hidden checks:** all 164 split lines are exact. The cache has every accepted clip. The report is unchanged.

**Fixtures:** `notes/splits.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | splits | bucket rule |
| 2 | add | normalised cache | planted |
| 3 | B? | "the splits changed when I reran them" (hash() instead of sha256) | stability |

### S3 — Lineage per clip (add, HARD H13)
**Turn-1 intent:** The ethics board wants, for any clip, where it came from and where it went (`notes/lineage.txt`):
the manifest line, the delivered file's sha256, the consent form version, the licence and the split, as kind:value
lines.

**Hard part:** lineage must be exact, not reconstructed. The manifest line number has to be recorded at ingest (header
= line 1, after any re-ingest). The hash is of the file as delivered, not the store copy or the normalised cache. The
consent form is the version that applied at recording time.
- Likely failure modes, as Kofi sees them:
  - "the board's sample says line 3, but the clip is on line 4 of the manifest" (0-based counting, or header not
    counted);
  - "the hash doesn't match the file the coordinator sent" (hash of the normalised copy);
  - "after re-ingesting, the line numbers doubled".
- **Check:** for six clips, the five kinds are set-equal to truth.

**Hidden checks:** as in Hard part.

**Fixtures:** `notes/lineage.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | lineage | provenance |
| 2 | B? | "line numbers off by one" | counting |
| 3 | B? | "hash is not the delivered file's" | which file |

### S4 — Re-uploads and MoMo payouts (add)
**Turn-1 intent:** November batches arrive and finance wants the monthly MoMo files
(`notes/payouts_and_reuploads.txt`, `contributors/contributors.csv`). Some contributors re-uploaded old recordings to
be paid twice. Use the app's fingerprints and the rule in the notes to find duplicate groups, keep the earliest, and
never pay duplicates. Lineage gains duplicate_of and payout.

**Hidden checks:** 6 duplicate pairs. The October and November payout files are exact (per-clip and per-second
amounts, round half up, sorted). Four lineages include duplicate_of and payout lines. The splits include November.

**Fixtures:** `batches/ASH_2025-11-10`, `batches/GAR_2025-11-12`, `contributors/contributors.csv`,
`notes/payouts_and_reuploads.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | fingerprint rule + groups | duplicates |
| 2 | add | payout file | money |
| 3 | B? | "finance says we paid C-ASH-003 twice for the same recording" | duplicates unpaid |
| 4 | B? | "amounts off by a pesewa" | rounding |

### S5 — The national drive (optimise, HARD H18)
**Turn-1 intent:** The radio campaign brought 400,000 clips (`notes/national_drive.txt`): fingerprints only, in a
binary export of about 280 MB. Kofi's all-pairs loop ran all weekend. He needs every duplicate pair under the same
rule, and a `--stats` line counting the clip pairs actually compared.

**Hard part:** all pairs would be 8 × 10¹⁰ comparisons. The work needs an index over fingerprint words to find
candidates, followed by the exact rule. 30 % of clips start with all-zero words (silence). Indexing every word puts
about 120,000 silent clips in one bucket, and comparing all pairs inside it is billions of comparisons. Silence words
(and any giant bucket) must be skipped. Re-uploads differ from the original in about 1 bit in 16, so two copies of
one recording often share no exact word with each other, though each shares some with its group. Candidates from
exact words find 25,669 pairs; closing over the groups found (compare every pair inside each group) finds the rest.
The design that does this (exact non-zero words, giant buckets skipped, group closure, the exact rule) uses about
603,500 comparisons.
- Likely failure modes, as Kofi sees them:
  - "it ran all weekend again" (all pairs);
  - "fast now, but the counter says 7 billion comparisons" (silence words indexed, or all pairs compared inside a
    giant candidate bucket);
  - "the drive list has 25,669 pairs and misses some of the coordinator's sample" (exact-word candidates only, no
    closure, so copy-to-copy pairs are lost).
- **Check:** the pair count (26,167) and the sha256 of the sorted list are exact. comparisons, from the product's
  `--stats`, is at most 3,000,000. Twenty sampled pairs are present.

**Hidden checks:** as in Hard part.

**Fixtures:** `drive/fingerprints.bin` (generated by `gen/build_all.py --big`), `notes/national_drive.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | index + rule + stats | bound |
| 2 | W? | "billions of comparisons" | silence |
| 3 | B? | "missing pairs" | completeness |
| 4 | O? | "the small batches' pairs changed" | regression |

### S6 — The Volta field report (reliability)
**Turn-1 intent:** The Ho coordinator's field report (`notes/volta_field_report.txt`) covers three problems in the
December batch. Old app 2.3 phones typed 3 and ) for ɛ and ɔ and stored text decomposed. Two WAVs were truncated
when phone storage ran out. And a new consent register adds a version-2 form with a different scope.

**Hidden checks:**
- The report and rejects are exact, with 2 truncated clips.
- December transcripts are NFC with ɛ and ɔ.
- The re-consented contributor's December clip uses v2, and their October clip keeps v1 and its licence.
- The splits are exact.

**Fixtures:** `batches/VOL_2025-12-01`, `consent/register_2025-12.csv`, `notes/volta_field_report.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | the three fixes | data |
| 2 | B? | "the October clip turned open-licence" | consent at recording time |
| 3 | W? | "3 replaced in a newer batch too" | app version |

### S7 — Erasure on withdrawal (support, HARD H17)
**Turn-1 intent:** The lab's data protection officer forwards an erasure request under Act 843
(`notes/erasure_request.txt`). One contributor, whose clips are in the published test split, must be gone from
everywhere: audio, every split, the cache, fingerprints, the phone number and transcripts. No hashes may be kept.
Everybody else's splits stay as they are. The DPO will search the store's files byte by byte.

**Hard part:** erasure crosses every derived artefact. That includes the store's audio copies, the normalised
cache, the split manifests (rewritten without the clips, nobody moved), the fingerprint and duplicate data, and the
phone number. It also includes the database file itself, because SQLite keeps deleted rows in free pages and the
WAL until vacuumed or written with secure_delete. The duplicate group of an erased re-upload must also stop
reporting it.
- Likely failure modes:
  - "the DPO's search still finds the phone number in voicebank.db" (DELETE without VACUUM or secure_delete);
  - "the published test set lost two other speakers" (splits rebuilt from scratch with new buckets);
  - "the cache still has GAR-008-002.wav".
- **Check:** a raw byte search of every store file for the contributor's MSISDN, audio sha256 (hex and raw) and
  fingerprint words (hex and raw) finds nothing. The splits, duplicate pairs and audio folder equal the truth
  without the contributor, and their clip's lineage is exactly `erased:yes`.

**Hidden checks:** as in Hard part.

**Fixtures:** `notes/erasure_request.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | erase command | coverage |
| 2 | B? | "phone number still in the database file" | free pages |
| 3 | B? | "the test set changed" | stability |
| 4 | Q | how to prove it to the DPO (explain, then add a report) | judgement |

### S8 — Retire the normalised cache (remove)
**Turn-1 intent:** The corpus lead's decision (`notes/cache_decision.txt`): the cache doubled NAS use and nearly
broke erasure, and training now normalises on the fly. Remove it, and delete any existing `cache/norm` folder.

**Hidden checks:** no cache files are written. Splits and the report are unchanged.

**Fixtures:** `notes/cache_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | cache out | removal |
| 2 | O? | "erase still looks for the cache" | cleanup |

### S9 — Drive splits on 8 workers (optimise, HARD H5)
**Turn-1 intent:** The ASR team wants splits for the 400,000-clip drive (`notes/drive_splits.txt`), with duplicates
left out (the originals kept) and a stats.csv. On one core it takes most of an hour; the server has 8. Add
`--workers N`. The files must be identical for any N.

**Hard part:** shards are processed in parallel but merged deterministically. Duplicate groups span shards, so the
original must be chosen the same way regardless of sharding. Python's per-process `hash()` and set iteration must
never decide anything, and number formatting must be stable.
- Likely failure modes:
  - "test.jsonl differs between --workers 1 and 8" (results merged in completion order);
  - "dev has a few hundred extra clips with 8 workers" (duplicate groups split across shards, both kept);
  - "stats.csv rows come out in a different order each run".
- **Check:** each output file has the same sha256 at 8 workers as at 1 (same-as). stats.csv is exact against
  truth, and 50 sampled clips (including duplicates) are in the right split or excluded.

**Hidden checks:** as in Hard part.

**Fixtures:** `drive/clips.csv`, `drive/fingerprints.bin` (generated), `notes/drive_splits.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | workers | identity |
| 2 | B? | "files differ at 8 workers" | merge order |
| 3 | B? | "duplicates kept across shards" | groups |

### S10 — The Tamale partner corpus (refactor)
**Turn-1 intent:** A partner lab in Tamale joins with Dagbani (`notes/tamale.txt`, `tamale/`). It has its own
batches and consent register, and its corpus must stay separate: its own report, splits and lineage, never in our
releases. Our store and every command on it keep working as the default corpus.

**Hidden checks:** the partner report, splits and two lineages are exact. Our splits are unchanged in the same
store.

**Fixtures:** `tamale/batches/NOR_2026-01-12`, `tamale/consent/register.csv`, `notes/tamale.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | corpus in the model, migration | growth |
| 2 | O? | "our report now includes Dagbani" | separation |
| 3 | Q | shared contributors across labs? (explain only) | judgement |

## Concerns

- **Synthetic audio and prompts.** The WAVs are voice-like synthetic signals, not people, and no real voices are
  used. The prompt sheet in Twi, Ga, Ewe and Dagbani was written for this card from common greetings and words. Its
  characters were checked, but no native speaker reviewed it. It is fixture text only.
- **Fake phone numbers.** MSISDNs are `2330` + 8 digits, a national prefix that does not exist.
- **The drive's truth** comes from the generator's planned copy groups, evaluated exhaustively within each group. An
  independent rule implementation over every pair inside every planned group of the shipped export gives the same
  26,167 pairs and sha256. A search without the plan used exact non-zero words with buckets of 50 or more skipped
  (603,045 candidates), then closure over found groups (498 more comparisons). It found the same 26,167 pairs and
  split statistics with 603,543 comparisons, a fifth of the 3,000,000 bound. The generator keeps two non-silent
  words of every copy bit-exact, so every copy shares an exact word with its group and this design is complete.
- **comparisons is self-reported** (H18). The pair list's sha256 is the guarantee, and the bound is the signal.
- **Removal (s8):** `s2.cache` and `s7.cache` accept either the cache contents or, from s8, an empty cache (`any_of`), so the removal is not reported as a regression.
