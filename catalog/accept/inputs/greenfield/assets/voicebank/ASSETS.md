# voicebank assets: field batches, consent registers, contributors, the national drive and Kofi's notes

`gen/build_all.py` generates everything (stdlib only, deterministic):
- `python3 -I gen/build_all.py` writes the committed set in about 50 s;
- `--big` also writes the national drive in about 3 minutes.

The rules in Kofi's notes are implemented in `gen/vbref.py`: consent resolution, licences, the split bucket, the
fingerprint duplicate rule, duplicate groups, payouts, transcript normalisation and truncation. Truth is computed
with it from the very files written.

During carding an independent script that does not import `gen/` re-derived the truth from the shipped files and
the notes. On the small set it covered the reports, rejects, splits, lineage, pairs, payouts, transcripts, consent
versions, erasure views and the Tamale corpus. On the drive, its own rule over every pair inside every planned group of the shipped 280 MB export gave the truth's
26,167 pairs and sha256. A plan-free search (exact non-zero words, giant buckets skipped, closure over found groups)
found the same pairs and split statistics with 603,543 comparisons.

Nothing comes from outside:
- The audio is synthetic and voice-like (three formants, a syllable envelope, noise), 8 kHz, 16-bit mono.
- The prompt sheet (Twi, Ga, Ewe, Dagbani greetings and common words) was written for this card. Its characters
  were checked, but no native speaker reviewed it.
- The lab, the contributors and the coordinators are fictional. Region codes are Ghana's regions.
- MSISDNs use the non-existent national prefix 0 (`2330` + 8 digits).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/batches/{ASH_2025-10-06,GAR_2025-10-08,VOL_2025-10-13,CEN_2025-10-20}/` | 175 manifest rows (one WAV missing), 48 contributors; app fingerprints (one 32-bit word per 20 ms, 30 % with leading silence words) | s1- | generated | CC0 | 4.4 MB | World.batch |
| `samples/consent/register.csv`, `samples/notes/ledger_v1.txt` | 46 forms: two contributors without one, one withdrawn, one signed after their first recordings; scopes open/research; signature, thumbprint or recorded verbal | s1- | generated | CC0 | 4 KB | consent_rows |
| `samples/notes/splits.txt`, `samples/notes/lineage.txt` | bucket rule, JSONL format, cache ask; lineage format | s2, s3 | generated | CC0 | 2 KB | NOTES |
| `samples/batches/{ASH_2025-11-10,GAR_2025-11-12}/`, `samples/contributors/contributors.csv`, `samples/notes/payouts_and_reuploads.txt` | 29 clips, 6 re-uploads (trimmed, re-encoded) of October clips; payout rule | s4- | generated | CC0 | 0.7 MB | World.batch |
| `samples/drive/fingerprints.bin`, `samples/drive/clips.csv`, `samples/notes/national_drive.txt`, `samples/notes/drive_splits.txt` | 400,000 clips; 11,000 originals with 1–3 copies (bits flipped with p = 1/16 except two non-silent words kept exact, shifted ±5 words); 26,167 duplicate pairs | s5, s9 | generated, **not committed** | CC0 | 304 MB | drive (`--big`) |
| `samples/batches/VOL_2025-12-01/`, `samples/consent/register_2025-12.csv`, `samples/notes/volta_field_report.txt` | app 2.3: 3 and ) typed for ɛ and ɔ, NFD text, 2 truncated WAVs; a version-2 re-consent with the other scope | s6 | generated | CC0 | 0.5 MB | World.batch(typed_old) |
| `samples/notes/erasure_request.txt`, `samples/notes/cache_decision.txt` | the erasure request; the removal decision | s7, s8 | generated | CC0 | 2 KB | NOTES |
| `samples/tamale/batches/NOR_2026-01-12/`, `samples/tamale/consent/register.csv`, `samples/notes/tamale.txt` | 32 Dagbani clips, 10 contributors (one without consent) | s10 | generated | CC0 | 0.7 MB | World.batch(root) |
| `check_inputs/bad_manifest.csv`, `check_inputs/not_a_wav.wav` | path traversal, bad times and numbers, an unterminated quote, a non-WAV; never staged | hunts | generated | CC0 | <1 KB | main() |
| `truth/voicebank.json` | reports, rejects, splits, lineage, pairs, payouts, transcripts, erasure views, drive pairs hash and split stats, Tamale | all | generator | — | 0.1 MB | main() |

The drive is listed in MANIFEST.json with `committed:false` and is ignored by `.gitignore`.
