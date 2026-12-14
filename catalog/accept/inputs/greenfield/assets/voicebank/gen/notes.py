"""Kofi's notes for the voicebank card (hand-written 2026-12-14, next50, w3)."""
NOTES = {}

NOTES["ledger_v1.txt"] = """voicebank ledger -- what we agreed (Kofi, with the corpus lead)

Field coordinators upload one folder per collection day: batches/<REGION>_<date>/ with the WAV clips and the
collection app's manifest.csv:
  clip_file,contributor,language,recorded_at,duration_ms,transcript,app_version,fingerprint
recorded_at is UTC (Ghana has no daylight saving, so it is also Accra time). The fingerprint is the app's own
(see later); keep it with the clip.

Consent lives in consent/register.csv:
  form_id,contributor,version,scope,method,signed_at,withdrawn_at
scope is open (we may release the audio under CC BY 4.0) or research (lab use only). method is signature, thumbprint
(for contributors who do not read; the coordinator reads the form aloud) or recorded_verbal.

Rules for every clip:
  - the WAV must exist, else reject: missing_audio
  - the form that applies is the contributor's latest version signed at or before recorded_at;
    none at all: no_consent; none yet at that time: consent_after_recording;
    withdrawn at or before recorded_at: consent_withdrawn
  - accepted clips get the licence from that form's scope: CC-BY-4.0 or research-only
Everything goes in one store folder that I can back up (a --store option). Accepted audio is copied to
<store>/audio/<clip_id>.wav, where clip_id is the file name without .wav.

Report, CSV with header, one row per language (sorted):
  language,accepted_clips,accepted_ms,rejected_clips,speakers,open_ms,research_ms
(durations from the manifest, speakers = contributors with at least one accepted clip), and a rejects list:
  clip_file,reason
Ingesting the same batch twice must not double anything.
"""

NOTES["splits.txt"] = """Train/dev/test splits (Kofi)

The ASR team needs speaker-disjoint splits that never move a speaker once published:
  bucket = int(first 8 hex digits of sha256("voicebank-v1:" + contributor), 16) % 100
  bucket < 10 -> test, < 20 -> dev, else train
Only accepted clips. Write <out>/train.jsonl, dev.jsonl and test.jsonl, one JSON object per line sorted by clip_id:
  {"clip_id", "contributor", "language", "duration_ms", "licence", "transcript", "audio"}

And for training speed: keep a normalised copy of every accepted clip (peak at -1 dBFS, 16-bit) in
<store>/cache/norm/<clip_id>.wav so the export does not redo it each time.
"""

NOTES["lineage.txt"] = """Lineage per clip (Kofi, for the ethics board)

For any clip I must be able to show where it came from and where it went, one line per fact, kind:value:
  source:<manifest path relative to the project folder, e.g. batches/<batch>/manifest.csv>:<line number in that
         file, header = line 1>
  audio:<sha256 of the WAV as delivered>
  consent:<form_id>@v<version>
  licence:<CC-BY-4.0 | research-only>
  split:<train | dev | test>
More kinds will come; keep the lines in this form.
"""

NOTES["payouts_and_reuploads.txt"] = """Payouts and re-uploads (Kofi, with finance)

Contributors are paid by mobile money: 20 pesewas per accepted clip plus, per second of accepted audio, twi 3, ga 4,
ewe 4 pesewas (dagbani 5 when Tamale starts). Finance's contributor list with the MoMo numbers is
contributors/contributors.csv.

Some contributors re-upload the same recording (trimmed, re-encoded) to be paid twice. The app's fingerprint is a
list of 32-bit words, one per 20 ms, written as 8 hex digits each. Two clips are the same recording when, for some
offset o from -16 to 16, aligning word i of one with word i+o of the other gives at least 32 overlapping words and
the differing bits are at most a fifth of the overlapping bits (5 * differing <= 32 * overlap). Clips linked by
such matches form a group; the earliest recorded (then smallest clip_id) is the original, every other clip is a
duplicate_of it. Duplicates stay in the corpus but are never paid.

Monthly payout file for the MoMo bulk upload, CSV with header, sorted by contributor:
  msisdn,amount_ghs,reference
per contributor: for each language, 20 * clips + round half up of rate * accepted_ms / 1000 pesewas, summed; amount_ghs with 2
decimals; reference VB-<YYYYMM>-<contributor>; month of recorded_at; contributors with nothing to be paid are left
out. Also list duplicate pairs (a,b with a < b) and add duplicate_of:<clip_id> and payout:<YYYY-MM> to lineage.
"""

NOTES["national_drive.txt"] = """The national drive (Kofi)

The radio campaign brought 400,000 clips in three months. The app team exported the fingerprints only
(drive/fingerprints.bin, about 300 MB; audio comes later): "VBFP", u32 count, then per clip u32 clip number (clip_id
is D + 6 digits), u16 word count, the words as little-endian u32. Find every duplicate pair with the same rule.
My loop over all pairs did not finish over the weekend.

So we can see how much work it does, print a stats line with --stats: clips=<n> pairs=<n> comparisons=<n>, where
comparisons counts the clip pairs whose words were actually compared under the rule. Write the pairs as a,b (a < b),
sorted.
"""

NOTES["volta_field_report.txt"] = """Field report -- Volta, December (from the Ho coordinator, forwarded to Kofi)

1. The December batch (batches/VOL_2025-12-01) came from the old phones with app 2.3. That keyboard has no ɛ or ɔ,
   so contributors typed 3 for ɛ and ) for ɔ, and these phones store text decomposed (combining accents as separate
   characters). For app versions below 2.4, replace 3 with ɛ and ) with ɔ; store every transcript in NFC.
2. Two phones ran out of storage mid-recording: the WAV header says more audio than the file holds. Reject a clip as
   truncated when the audio in the file is more than 10% shorter than the manifest's duration_ms.
3. Some contributors signed a new consent form in November (version 2) with a different scope. Use the new
   register consent/register_2025-12.csv. Clips keep the form that applied when they were recorded.
"""

NOTES["erasure_request.txt"] = """Erasure request (lab data protection officer, to Kofi)

A contributor has withdrawn and asked for erasure under the Data Protection Act, 2012 (Act 843). Everything that
holds their personal data goes: their clips' audio wherever it was copied, the clips in every split manifest, the
normalised cache, their fingerprints, their phone number and the transcripts. Do not keep hashes of their audio
"to block re-uploads" either, because a hash of their recording is still their data. I will search the store's
files byte by byte afterwards, database files included. The splits of everybody else must not change (published
test sets stay as they are). Payments already made stay in finance's own records, not ours.
Lineage for an erased clip says only: erased:yes. Give me one command: erase --contributor <code>.
"""

NOTES["cache_decision.txt"] = """The normalised cache -- decision (corpus lead, to Kofi)

The cache/norm copies doubled our use of the lab NAS and were the one place the erasure almost missed. The training
pipeline now normalises on the fly. Remove the cache: nothing writes it any more, and an existing cache/norm folder
is deleted on the next run.
"""

NOTES["drive_splits.txt"] = """Splits for the national drive (Kofi)

The ASR team wants splits for the drive (drive/clips.csv: clip_id,contributor,language,region,duration_ms,
recorded_at) with the same bucket rule, leaving out duplicates (keep the original of each group, as for payouts).
The build takes most of an hour on one core and the lab server has 8: add --workers N. The files must be identical
whatever N is -- the ASR team diffs them. Besides the three JSONL files (clip_id, contributor, language, duration_ms,
sorted by clip_id), write stats.csv:
  split,language,clips,speakers,duration_ms     sorted by split, then language
"""

NOTES["tamale.txt"] = """Tamale (Kofi)

The partner lab in Tamale joins with Dagbani: their batches and their own consent register live in tamale/ (forms
TL-2026-...). Same rules, but their corpus must stay separate from ours: their own report and splits, and their
data must never end up in our releases. Our existing store and every command on it must keep working as before
(our corpus is the default one).
"""
