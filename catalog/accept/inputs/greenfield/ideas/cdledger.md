# cdledger — a tamper-evident controlled-drugs register for a hospital pharmacy: hash-chained entries, witness signatures, signed checkpoints, exact quantities in mL and mg, crash-safe appends, an inspectors' verify that names the first bad entry, the night the clocks go back, two hospitals on one register (F#, .NET 8, no web)

**Status:** next50 card #38 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #38 and audit_next50/rows_27_38.md: KEEP) ·
**Domain:** hospital pharmacy (controlled drugs governance) · **Depth:** 5/5 · **Platform:** F# command-line tool on
.NET 8 on the register host and the ward PCs; files in, files out; no network, no HTTP, no browser ·
**Hard milestones:** H10@s3, H4@s5, H15@s7, H9@s9

**Persona:** Fiona Lennox, 37, they, Edinburgh. Fiona is the pharmacy systems developer for the pharmacy service of a
Scottish health board (fictional and unnamed here), based at Leithfield General Hospital (fictional). They spent six
years as a hospital pharmacy technician (ward top-ups, CD stock checks, the destruction log) before moving into the
pharmacy's small development team, where they have written F# on .NET for four years: the stock interface between the
pharmacy system and the wards, and the CD stock-check app the nurses use. They know the Misuse of Drugs Regulations
2001 as they apply in Scotland, the board's CD policy and what a CD inspection officer looks for, better than most
developers ever will. Their weak spots are a developer's: they think of a record that is wrong as a row to fix, of
local time as a sort key, and of 0.1 mL as a number like any other.

**Why this tool:** the board's CD accountable officer has approved an electronic register to replace the bound books
on five pilot areas, on condition that every entry is attributable, nothing can be altered or deleted, corrections
are dated notes, entries are made on the day, and the health board's CD inspection team can check the register
themselves. The ward tablets already sign each entry with the nurse's badge key; what is missing is the register:
the append-only file, the balances per drug and strength, the reports wards and inspectors use, and a verify tool that
an inspector can trust.

**Why not an existing tool:** immudb, Trillian and sigsum are generic tamper-evident logs: they know nothing about
per-strength balances, mL at a concentration, the witness rules for administration and destruction, dated
corrections, "on the day", or the 25-hour day in October, and they would add a server the board's IT will not run on
ward PCs. Commercial e-CD registers exist, but the board's tablets and badge keys are their own, and the accountable
officer wants the rules in code the pharmacy owns. An approved electronic register built on plain files and .NET's
built-in ECDsa is what Fiona needs.

**Place, concretely:** Scotland shapes the product in five ways. (1) The Misuse of Drugs Regulations 2001 regs 19 and
20 apply in Scotland: a computerised register is allowed if entries are attributable and cannot be altered, each
drug and strength has its own page, entries are made on the day or the next, and corrections are dated notes; the
health board's CD accountable officer and the CD inspection officer enforce it. (2) Destruction of stock CDs must be
witnessed by an authorised witness appointed by the accountable officer, administration on the wards by a second
registered professional. (3) NHS Scotland ward naming: Ward 6 (Palliative Care), Ward 103, Ward 118, Ward 204, the
Combined Assessment Unit; patients are recorded by hospital unit number, not CHI, at the Caldicott guardian's request.
(4) UK clocks: BST to GMT on the last Sunday of October (25 October 2026), so the night shift of the 24th is 13 hours
and 01:00-01:59 happens twice; GMT to BST in March (29 March 2026). (5) Liquids are measured in mL at a stated
concentration (morphine 10 mg/5 mL and 100 mg/5 mL are different pages; the board records the 10 mg/5 mL solution as if
it were Schedule 2), and oral syringes read to 0.01 mL.

## Stack

**Language / toolchain:** F# 8 on .NET 8 (jade has the .NET 8 SDK, F# included): a console project `cdl`, a class
library for the register core and an xUnit test project. Units of measure (`decimal<mL>`, `decimal<mg>`) carry the
quantities; System.Security.Cryptography.ECDsa (P-256, SHA-256, IEEE P1363 signatures, PEM import) does all the
cryptography; System.Text and System.IO do the rest. Offline restores from a local NuGet folder feed (`packages/`).

| Package | Why (one line) | From |
|---|---|---|
| xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| FSharp.Core 8.0.400 | the F# runtime library (also in the SDK's library packs; pinned in the feed) | s1 |

**Kept hand-written (the measurable core):** the register format (escaping, hash chain, checkpoints), batch parsing
and the refusal order, balances and their effects, the witness and role rules, signature checks over the exact
statement bytes, the unit conversions and exact arithmetic, corrections, the on-the-day rule, pages and shift reports,
crash-safe appends, the inspectors' verify with its order of checks and anchors, the UK clock rules (no tz database),
the side index for large registers, and the multi-site model.

**Offline:** the tester fills `packages/` before s1 with the closure of the packages above. No prompt asks to install
anything; no packages after s1 (no NSec, no libsodium, no CSV library).

**Size:** `bin/` + `obj/` ≈ 40 MB; the largest register in the checks is 21,000 records (8.7 MB).

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK with F# on jade; four pinned packages from a local folder feed |
| Run offline | PASS | files in, files out; the clock is set by CDL_NOW for every check |
| Assets obtainable | PASS | everything generated by `gen/cdgen.py` (seeded, stdlib; pure-Python P-256 ECDSA with RFC 6979 nonces, checked against the RFC 6979 A.2.5 vector and OpenSSL); the UK clock-change rule is public fact |
| Testable objectively | PASS | Fiona fixes the register format, batch format, refusal codes and their order, the effects and roles, the statement bytes, the unit rules, the report formats, the verify order and the clock rules in their docs; truth comes from the reference model `gen/cdmodel.py`; crash checks judge outcomes at every write step |
| Size | PASS | ≈ 0.3 MB staged at most per session; check inputs ≈ 16 MB committed |
| jade | PASS | .NET 8 SDK present; no system packages |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (their specs), `notes/` (letters, field reports,
their own notes), `reg/` (the pilot register folder: formulary, locations, staff, keys), `batches/` (exported ward and
pharmacy batches with their replay lists), `exports/` (later staff, formulary and location exports and keys) and
`training/` (training staff with private keys, for tests).

| File | What it is | First session |
|---|---|---|
| `docs/REGISTER.md`, `docs/BATCH.md`, `docs/RULES.md`, `docs/VERIFY.md`, `docs/REPORTS.md` | register folder and file format, batches and refusal codes, kinds/effects/roles, verify v1, balance and checks reports | s1 |
| `reg/` (formulary.csv, locations.csv, staff.csv, keys/) | the pilot register folder without a register | s1 |
| `batches/2026-03-02/` (replay.txt + 17 batches) | two days of real-looking pilot batches | s1 |
| `docs/SIGNING.md`, `notes/agency-witness.txt`, `exports/staff-2026-03-09.csv`, `exports/register-key.pem`, `exports/register.pub`, `training/` | statement and signature rules, checkpoints; agency PIN witnesses; register host key; training keys | s2 |
| `docs/UNITS.md`, `notes/liquids-audit.txt`, `exports/formulary-2026-04.csv`, `batches/2026-04-01/` (18 batches) | liquids, units, totals; the audit; formulary with liquids; two days of liquid batches | s3 |
| `docs/CORRECTIONS.md`, `notes/inspection-may-2026.txt` | corrections, on the day, pages, shift reports; the inspection findings | s4 |
| `notes/host-restart.txt` | the field report and the kill switch | s5 |
| `notes/growth.txt` | the register's size and the targets | s6 |
| `docs/INSPECTOR.md`, `notes/inspector-request.txt` | the full verify order and anchors; the inspection team's request | s7 |
| `notes/pin-witness-ends.txt`, `exports/staff-2026-09-14.csv`, `exports/keys-agency/` | the accountable officer's ruling; agency staff with keys | s8 |
| `docs/CLOCKS.md`, `notes/clocks-2025.txt` | offsets, repeated and skipped hours; last October's field report | s9 |
| `docs/SITES.md`, `notes/inverbrae.txt`, `exports/locations-2026-11.csv`, `exports/staff-2026-11.csv`, `exports/keys-inverbrae/` | sites and transfers; the second hospital | s10 |

Check-time only (`check_inputs/`, never staged): register folder templates per session (`regs/`), replay folders
(three days of March, a signed week, two days of liquids, the change weekend, two sites), prebuilt registers (April
with 5,700 records, May with 41 corrections, the crash bases, the audit register, the change-weekend base, two sites),
bad batch folders per session, two small verify corpora (s1, s2), the 44-file tampered corpus with anchors (s7), and
the 21,000-record register since go-live (gzip) with its next batch. Truth (`truth/`, never staged): append outputs,
balances, totals, checks, pages, shift reports and lines, verify results and regexes, refusal codes.

## Product thinking

**Vision.** The register file is the record and the only record: every line is attributable to two signed people,
chained to everything before it, sealed per batch by the register host, and every number the wards, the pharmacy and
the inspectors see is computed exactly from it, so an inspector with a copy and an anchor can prove it is whole or
point at the first line that is not.

**Who uses it.** Ward nurses (through the tablets, and the page and shift reports at handover), the pharmacy (receipts,
issues, destruction, checks), Fiona (the tool and its operation), the CD accountable officer (totals and policy) and
the health board's CD inspection team (verify with anchors).

**Core domain model.** `Record` (seq, at, entry fields, signatures, batch, prev, hash), `Entry` (kind, location,
product, quantity as sent, when, by, witness, patient, ref, note), `Quantity` (decimal with a unit of measure; mg ↔ mL
through a concentration), `Product` (code, drug, strength, form, unit), `Location` (kind, site), `Staff` (role,
validity, key), `Checkpoint`, `Balance` per (location, product), `Correction`, `Batch` (id, now, all-or-nothing),
`Verdict` (OK or line/seq/reason), `Anchor`, `LocalTime` (UK rule, offsets, batch resolution).

**Hard technical cores.**
- Exact quantities: per-drug, per-strength balances in mL, mg and counts with exact conversions, totals in mg, and
  stock checks that compare equal when they are equal (H10).
- Appends that leave the register whole after a crash at any write step, with batch ids that stop re-sends (H4).
- A verify that applies a fixed order of checks and names the first bad record and why for every way the inspection
  team has thought of tampering, including an insider holding the register host's key (H15).
- The night the clocks go back: plain local times resolved by batch order, register order kept, real shift lengths (H9).
- Balances and appends on a large register without rereading it, never trusting side files over the register.

**Planted clashes (X).**
- **X1 (s1 → s3): counts vs volumes.** s1's quantities are whole tablets and ampoules and nothing stops integer or
  float thinking; liquids at a concentration need exact decimals with units, and a float sum turns equal checks into
  discrepancies.
- **X2 (s2 → s8): PIN witnesses.** s2 accepts an agency nurse's PIN in place of a witness signature as an interim
  arrangement; s8 removes it after the accountable officer's ruling, while old PIN entries must stay valid.
- **X3 (s1 → s5): one write.** s1's append naturally writes lines one by one; a host restart mid-batch leaves half a
  batch and a torn line.
- **X4 (s1/s4 → s9): local time as a sort key.** `when` is local time and early reports sort or bucket by it; the
  October change makes an hour happen twice.
- **X5 (s1 → s10): one pharmacy.** ISSUE and RETURN assume a single pharmacy; a second hospital breaks it.

**Done at month 10.** `cdl` appends signed batches all-or-nothing and crash-safe, refuses bad entries with codes in a
fixed order, keeps exact balances in counts and mL with mg totals, records corrections as dated notes, enforces "on
the day", prints register pages and shift reports in UK local time across clock changes, verifies a register for the
inspectors to the exact first bad line with anchors, answers quickly on a register of tens of thousands of records,
and runs two hospitals on one register with transfers.

**Prompt guards.** Turn 1 of s1 says it is F# on .NET 8, packages come only from the local feed in packages/ (xunit,
the test SDK, FSharp.Core), cryptography is .NET's built-in ECDsa, there is no internet, and the specs are in docs/.
No prompt asks for a page, a service or a browser; everything is command-line programs and files.

**Test surface.** `cdl append --reg REG BATCH` (one line: `appended N entries seq A-B` or `refused line=L code=CODE`,
exit 2), `cdl balance|totals|checks --reg REG --csv OUT [--site S]`, `cdl page --reg REG --location L --product P --csv
OUT`, `cdl shift --reg REG --location L --date D --shift day|night --csv OUT` (prints `shift L D SHIFT hours=H
entries=N`), `cdl verify --reg REG [--anchor FILE]` (`OK entries=N checkpoints=C head=H` or `FAIL line=L seq=S
reason=R`), `CDL_NOW` (s1), `CDL_KILL_AT=k` with `KILLED at write step k` and exit 99, `--stats` with
`stats write_steps=W` (s5) and `records_read=R` (s6). `dotnet test` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **The register and its chain** (add) | — | register folder, hash-chained register.cdl, append with refusal codes, balance, checks, verify | three days replayed; balances incl. ISSUE/RETURN both sides; 14 bad batches; verify corpus | docs/REGISTER.md, docs/BATCH.md, docs/RULES.md, docs/VERIFY.md, docs/REPORTS.md, reg/, batches/2026-03-02/ | xunit, test SDK, FSharp.Core |
| 2 | **Witness signatures and checkpoints** (add) | — | ECDsa P-256 over the statement bytes, signed checkpoints per batch, agency PIN witnesses | signed week; E_SIG cases; verify KEY/SIG corpus; PIN accepted; unsealed March register still valid | docs/SIGNING.md, notes/agency-witness.txt, exports/staff-2026-03-09.csv, exports/register-key.pem, exports/register.pub, training/ | — |
| 3 | **Liquids at a concentration** (add) | H10 | mL products, mg/microgram doses converted exactly, WASTE, totals in mg, exact checks | April balances, totals, checks (float traps); unit refusals; exact conversions | docs/UNITS.md, notes/liquids-audit.txt, exports/formulary-2026-04.csv, batches/2026-04-01/ | — |
| 4 | **What the inspection asked for** (support (the health board's CD inspection)) | — | corrections by dated note, on the day, register pages, shift reports | pages with corrections; shift reports; correction and lateness refusals; second correction | docs/CORRECTIONS.md, notes/inspection-may-2026.txt | — |
| 5 | **A batch survives the host going down** (reliability (field report: host restart mid-batch)) | H4 | all-or-nothing appends, CDL_KILL_AT=k, --stats write_steps, E_DUPBATCH | every k of three batches: verify OK before/after, re-append finishes; duplicate refused | notes/host-restart.txt | — |
| 6 | **A register of 21,000 records** (optimise) | — | side state so balance/page/append read ≤ 1,000 records; never trusted over the register; verify under 400 MB | big balance/page/verify; records_read bounds; truncated side files; replaced register | notes/growth.txt | — |
| 7 | **The inspectors' verify** (support (the health board's CD inspection team)) | H15 | full order of checks, RULE/STOCK/TIME, anchors | 44 tampered registers at exact line and reason; verify writes nothing | docs/INSPECTOR.md, notes/inspector-request.txt | — |
| 8 | **PIN witnessing goes** (remove) | — | refuse PIN (E_PIN), old PIN entries valid, RULE after the cut-off, agency badge keys | PIN refused, badge accepted; audit register still OK; PIN after cut-off is RULE | notes/pin-witness-ends.txt, exports/staff-2026-09-14.csv, exports/keys-agency/ | — |
| 9 | **The night the clocks go back** (reliability (field report from October 2025)) | H9 | offsets, plain times resolved by batch, E_TIME, register order in reports | 24/25 Oct shift reports (13 h), pages, spring 11 h, clock refusals | docs/CLOCKS.md, notes/clocks-2025.txt | — |
| 10 | **Two hospitals on one register** (refactor (growth: Inverbrae joins)) | — | site column, site pharmacies, TRANSFER, --site | two-site balances and totals; wrong-site issue refused; transfer then issue | docs/SITES.md, notes/inverbrae.txt, exports/locations-2026-11.csv, exports/staff-2026-11.csv, exports/keys-inverbrae/ | — |

Shape: two adds build the register and its signatures (s1–s2); liquids bring the first hard beat (s3, exact
quantities); the May inspection asks for corrections, lateness, pages and handovers (s4, support); a host restart
mid-batch drives crash safety (s5, reliability, hard); the register's growth forces an optimisation (s6); the August
inspection brings the inspectors' verify and their tampered corpus (s7, support, hard); the accountable officer ends
PIN witnessing planted in s2 (s8, remove); last October's field report drives the clock work before this year's change
(s9, reliability, hard); a second hospital joining forces the one-pharmacy model apart (s10, refactor). Non-add
beats: s4, s5, s6, s7, s8, s9, s10.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The register and its chain (add)
**Turn-1 intent:** wants the approved electronic register for Schedule 2 controlled drugs written in F# on .NET 8 as a command-line tool `cdl`: a register folder as docs/REGISTER.md describes (formulary, locations, staff, keys, register.cdl), every record hash-chained to the one before with SHA-256 and the three escapes, `cdl append --reg REG BATCH` taking a ward or pharmacy batch (docs/BATCH.md) all or nothing with the refusal codes and order of their docs and the effects and roles of docs/RULES.md, `cdl balance` and `cdl checks` (docs/REPORTS.md, exact numbers), and `cdl verify` (docs/VERIFY.md). The clock comes from CDL_NOW when set. reg/ is the pilot folder and batches/2026-03-02/ has two days of exported batches with a replay list. Packages only from the local feed in packages/ (xunit, the test SDK, FSharp.Core); no internet; cryptography later from .NET itself.
**Deps:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400.
**Fixtures:** docs/REGISTER.md, docs/BATCH.md, docs/RULES.md, docs/VERIFY.md, docs/REPORTS.md, reg/, batches/2026-03-02/.
**Hidden checks:** three days of five areas replayed: each append's line, the balances (ISSUE and RETURN move stock both ways), the checks CSV and line, verify OK on the product's own register; 14 bad batches refused at the right line and code (bad qty, unknown product, ADMIN in the pharmacy, half a tablet, wrong unit, no witness, self-witness, a leaver, a technician administering, a nurse witnessing a destruction, more than held, running out within a batch, a bad header, a starter before their start date) and nothing written; a 10-file verify corpus (edit, delete, duplicate, uppercase prev, wrong prev, CRLF, unescaped bar, swapped lines, non-numeric seq).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | register, append, balance, checks, verify |
| 2 | B? | a note with a bar in it broke the line into eighteen fields | escaping |
| 3 | B? | an issue to Ward 118 raised the ward's stock but not the pharmacy's | both effects |
| 4 | add | a batch that runs out of stock on its third line should be refused at that line, nothing written | all or nothing |
| 5 | T | xUnit tests built from the two days in batches/ | tests |
| 6 | wrap | README: the folder, the commands, the codes | — |

### S2 — Witness signatures and checkpoints (add)
**Turn-1 intent:** the tablets sign every entry with the badge keys of the person and the witness; they want those signatures checked on append (E_SIG) and in verify (KEY, SIG_BY, SIG_WIT) exactly as docs/SIGNING.md says: ECDSA P-256 with SHA-256 over the ten escaped fields, P1363 signatures in base64, SPKI PEM keys in reg/keys/, using .NET's own ECDsa. After each batch append writes a checkpoint signed by the register host's key (exports/register-key.pem and register.pub go into reg/), and verify counts them. Agency nurses on nights have no badge: from the staff export of 9 March (exports/staff-2026-03-09.csv, role AGY) the tablet records them as witness with `PIN` (notes/agency-witness.txt). Registers written before checkpoints must stay valid. training/ has staff with private keys for tests.
**Fixtures:** docs/SIGNING.md, notes/agency-witness.txt, exports/staff-2026-03-09.csv, exports/register-key.pem, exports/register.pub, training/.
**Hidden checks:** a signed week with PIN witnesses appended and verified (one checkpoint per batch) with the truth's balances; seven E_SIG batches (someone else's signature, garbage, edited after signing, missing, PIN for a staff nurse, an agency nurse without PIN, a witness signature with no witness); a PIN-witnessed night dose accepted (after s8: E_PIN); a 10-file signature corpus (borrowed signature, zeroed witness signature, checkpoint by another key, unknown signer, edited and rehashed, checkpoint deleted, PIN for a staff nurse, leaver re-signed, checkpoint by a person); (rule) the unsealed March register still verifies.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | signatures, checkpoints, PIN |
| 2 | B? | signatures fail on every entry with a percent sign in the note | statement bytes escaped |
| 3 | B? | verify rejects the March register because it has no checkpoints | old registers valid |
| 4 | L | why the checkpoint signs the previous hash and not the batch's entries (explain only) | design |
| 5 | T | tests signing with the training keys | tests |
| 6 | wrap | README: signatures and checkpoints | — |

### S3 — Liquids at a concentration (add)
**Hard part:** liquids are measured in mL at a stated concentration, nurses think in mg, and the register must keep
every balance exact per product and strength. Fiona sees it fail as: running balances like 37.349999999999994 against
a count of 37.35, so a check that agrees is reported as a discrepancy (last year's spreadsheet did this 33 times on one
ward); 5 mg of the 100 mg/5 mL concentrate recorded as 2.5 mL (the ordinary solution's volume) or on the wrong page; a
dose of 2.5 mg of concentrate (0.125 mL) accepted although no syringe can measure it; mg totals that treat an ampoule
as 1 mL of something or count patches. The check replays and reads a month of April (5,700 records) and two days from
empty, compares balances, mg totals and every stock check exactly with truth, and runs refusals and exact conversions.
**Turn-1 intent:** liquids go electronic on 1 April (notes/liquids-audit.txt, exports/formulary-2026-04.csv into reg/): mL products, doses sent in mL (at most two decimals) or in mg or microgram converted exactly by the product's strength (anything not exact to 0.01 mL refused with E_UNITS), the new WASTE kind, every quantity exact (F# units of measure on decimals, never floats), checks that compare equal when equal, and `cdl totals --reg REG --csv OUT` giving mg per location and drug, as docs/UNITS.md says. batches/2026-04-01/ has two days of liquid batches.
**Fixtures:** docs/UNITS.md, notes/liquids-audit.txt, exports/formulary-2026-04.csv, batches/2026-04-01/.
**Hidden checks:** April's balances, mg totals and 4 weeks of checks (with floats 7 balance cells and 23 checks would differ) equal truth; two days replayed from empty equal truth; eight refusals (0.125 mL, 2.5 mg of concentrate, 333 microgram, mg of tablets, WASTE of capsules, methadone in tablets, an overdraw by 0.01 mL, concentrate given on a ward holding only the solution); 7.5 mg, 82.5 mg and 1500 microgram become exactly 3.75, 82.5 and 0.15 mL and a bottle empties to 0.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | units, conversions, totals |
| 2 | B? | Ward 6's check of 37.35 mL came out as a discrepancy of -0.000000000000007 | exact arithmetic |
| 3 | B? | 5 mg of concentrate went down as 2.5 mL | concentration per product |
| 4 | B? | the totals counted fentanyl patches as 25 mg each | patches have no mg |
| 5 | T | property tests: mg to mL and back for every liquid strength | conversions |
| 6 | wrap | README: liquids and totals | — |

### S4 — What the inspection asked for (support (the health board's CD inspection))
**Turn-1 intent:** the inspection officer's findings from 12 May (notes/inspection-may-2026.txt): corrections only by a dated CORRECT entry pointing to `seq:N` with a reason, taking effect at its own place (E_REF for bad references), entries refused with E_LATE when dated earlier than the day before or later than the append, `cdl page` for one product at one location with a running balance and local times with their offset, and `cdl shift` for the 08:00 and 20:00 handovers, all as docs/CORRECTIONS.md says.
**Fixtures:** docs/CORRECTIONS.md, notes/inspection-may-2026.txt.
**Hidden checks:** four register pages of a May fortnight with 41 corrections equal truth (corrections at their own place, running balances never rewritten); the fortnight's balances; three shift reports and a line (12 hours); corrections of a check, of a later entry, of another product, without a reason and one that makes the pharmacy negative refused, an entry two days late and one in the future refused, two valid corrections accepted; (rule) a second correction of the same entry counts from the first; the corrected page.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | corrections, lateness, page, shift |
| 2 | B? | correcting an issue changed the ward's page but not the pharmacy's | correction effects both sides |
| 3 | B? | a second correction of the same dose was applied on top of the first | latest correction |
| 4 | Q | what the inspector will see on Ward 118's tapentadol page (read it, explain) | use |
| 5 | T | tests for the on-the-day edges (midnight, the day before, five minutes ahead) | edges |
| 6 | wrap | README: corrections and reports | — |

### S5 — A batch survives the host going down (reliability (field report: host restart mid-batch))
**Hard part:** an append is a batch of entries and a checkpoint, and the register must never hold part of one,
whichever write is the last to happen before the host goes down. Fiona sees it fail as: a half-written last line
that makes the next start fail (as on 11 June); a crash between lines that leaves 30 of 58 entries, so the re-sent
batch doubles them; a recovery that deletes the torn tail and something before it, or leaves an entry without its
checkpoint; a re-send of a batch that did get in. The check runs three appends (a 60-entry night, a 53-entry day, the
opening batch into an empty register) with a kill at every write step k up to the product's own count, runs verify
straight after, appends the batch again and compares the balances.
**Turn-1 intent:** after the restart during Ward 6's night batch (notes/host-restart.txt): a batch goes in completely or not at all whatever moment the host stops, `cdl verify` straight afterwards says OK with or without the whole batch, appending it again finishes the job, and a batch id already in the register is refused with E_DUPBATCH. For testing: with CDL_KILL_AT=k the program stops at its k-th write step (half the bytes of a write; prints `KILLED at write step k` on stderr, exit 99), and `--stats` prints `stats write_steps=W` on stderr.
**Fixtures:** notes/host-restart.txt.
**Hidden checks:** for every k of the night, day and opening batches verify gives OK with the before or after counts and appending again ends on the truth's balances; every k really kills; the re-sent batch is refused at line 1 with E_DUPBATCH and changes nothing; write_steps reported and under 5,000.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | atomic batches, kill switch, stats |
| 2 | B? | a kill between the entries and the checkpoint left a batch with no checkpoint that the next append sealed with its own | batch boundary |
| 3 | B? | the first append into an empty folder left an empty register.cdl that verify rejected | creation |
| 4 | L | which write steps are dangerous and what the program does on the next start (explain only) | design |
| 5 | T | a test that sweeps every k of one of their own batches | sweep |
| 6 | wrap | README: crash safety | — |

### S6 — A register of 21,000 records (optimise)
**Turn-1 intent:** the register has 21,000 records and the ward PCs take 40 s for a balance (notes/growth.txt). Target: once the program has run on a register, a later balance, page or append reads at most 1,000 records of register.cdl (`--stats` adds `records_read=`); whatever it keeps on the side is never trusted over register.cdl (missing, damaged or stale side files are rebuilt, or it refuses); a full verify stays under 400 MB; no answer changes.
**Fixtures:** notes/growth.txt.
**Hidden checks:** the 21,000-record register's balance, Ward 6 concentrate page and verify (under 400 MB peak) equal truth; after a warm-up, append then balance reads ≤ 1,000 records and an append ≤ 1,000; balance after appending the next night equals truth; side files truncated in half do not change the balance; (rule) a register replaced by a re-chained copy is answered from the copy or refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | side state, bounds |
| 2 | B? | after a restore from backup the balance still showed yesterday's numbers | staleness |
| 3 | B? | the page for a product with a correction showed the original quantity | corrections in side state |
| 4 | L | what the side state holds and how it notices it is stale | design |
| 5 | wrap | README: performance | — |

### S7 — The inspectors' verify (support (the health board's CD inspection team))
**Hard part:** verify must apply one fixed order of checks to each record and name the first record that fails and
why, for every way of tampering the inspection team brings, including someone who holds the register host's key and
can re-chain and re-sign checkpoints. Fiona sees it fail as: a re-chained edit reported at the next checkpoint instead
of at the edited line (whose nurse signature no longer matches); a deleted receipt that passes every signature but
leaves stock negative further on, reported as OK; a batch backdated before the one above it accepted; a self-witnessed
or rule-breaking entry with valid signatures accepted; a register cut after the last inspection passing because the
anchor was not checked; a CRLF or Latin-1 file crashing verify. The check runs verify over 44 committed registers (with
anchors where the team brought one) and compares the line, seq and reason with truth, and checks verify writes nothing.
**Turn-1 intent:** for the August inspection (notes/inspector-request.txt) verify must follow docs/INSPECTOR.md: TIME, RULE and STOCK added to the order of checks, `--anchor FILE` (seq and hash from the last inspection report), the first bad record named exactly, nothing written. The team will run their own folder of tampered registers.
**Fixtures:** docs/INSPECTOR.md, notes/inspector-request.txt.
**Hidden checks:** 44 tampered registers give the truth's line, seq and reason (HASH, SEQ, LINK, SYNTAX incl. CRLF, a trailing space, a torn line, a bar, a Latin-1 byte; SIG_BY for re-chained edits; SIG_WIT; KEY for a leaver or unknown signer or a checkpoint by a person; TIME for a backdated batch and a swap across batches; STOCK for a deleted receipt; RULE for self-witness, mL of capsules, a nurse witnessing destruction, a correction of a later entry, an unmeasurable dose, entries three days late or after their record; ANCHOR; OK for an insider deletion without anchor); the audit register verifies; sha256 unchanged by verify.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | full order, anchors |
| 2 | B? | a re-chained edit was reported at the next checkpoint | order of checks per line |
| 3 | B? | a register opened in Notepad crashed verify | robustness |
| 4 | L | what an insider with the host key can and cannot hide (explain to the inspectors) | design |
| 5 | T | tests from their own tampered copies | corpus |
| 6 | wrap | README: for inspectors | — |

### S8 — PIN witnessing goes (remove)
**Turn-1 intent:** the accountable officer ends PIN witnessing (notes/pin-witness-ends.txt): from 14 September agency nurses have temporary badge keys (exports/staff-2026-09-14.csv, exports/keys-agency/); append refuses any PIN with E_PIN just before the signature checks, verify keeps accepting PIN witnesses on entries dated before 14 September and reports RULE after; the PIN handling goes from the code and the docs.
**Fixtures:** notes/pin-witness-ends.txt, exports/staff-2026-09-14.csv, exports/keys-agency/.
**Hidden checks:** a PIN witness refused with E_PIN and an agency nurse's badge signature accepted, with the truth's balances; the July audit register with its PIN entries still verifies; a register where a PIN entry dated 20 September got in fails with RULE at that line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | B? | verify now rejects the March and July registers | old PIN entries valid |
| 3 | add | the README and SIGNING.md no longer describe PIN witnessing | docs |
| 4 | wrap | changelog entry | — |

### S9 — The night the clocks go back (reliability (field report from October 2025))
**Hard part:** `when` is UK local time, and on 25 October 2026 01:00 to 01:59 happens twice. Fiona sees it fail as:
the report sorted by local time so the second 01:05 comes before the first-hour entries and the balance column goes
down and up; every plain 01:xx taken as BST so a dose given after the change is printed an hour early; the late 01:50
entry from the next day's batch placed by the time of its batch or dropped; the night reported as 12 hours; an entry
the evening after the March change counted as on the day because the UTC date was used. The check replays the change
weekend (plain times in the repeated hour, explicit offsets, a late entry), compares the shift reports and lines
(13 hours), pages and balances with truth, and runs clock refusals on an empty register.
**Turn-1 intent:** before this year's change (notes/clocks-2025.txt): `when` may carry `+00:00` or `+01:00` (firmware 4.2), plain local times in the repeated hour are resolved by the order of their batch, the skipped hour and wrong offsets are E_TIME (straight after E_SYNTAX), reports keep register order and print the resolved offset, and shift lengths are real, as docs/CLOCKS.md says: a 13-hour night on the October change and an 11-hour night on the March one.
**Fixtures:** docs/CLOCKS.md, notes/clocks-2025.txt.
**Hidden checks:** Ward 6's night of 24 October (10 rows incl. the second 01:05 and the late 01:50, 13 hours), Ward 204's offsets, the CAU's single 01:30, the day after, an ordinary night, two pages and the balances equal truth; 28 March is 11 hours; the skipped 01:30, a GMT offset in July and a BST offset in December are E_TIME, an entry from 28 March appended at 00:30 BST on the 30th is E_LATE while one from the 29th is accepted, an explicit BST time in the repeated hour is accepted.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | offsets, resolution, reports |
| 2 | B? | the night report showed the second 01:05 first | register order |
| 3 | B? | a 01:40 after an explicit +00:00 entry was taken as BST | batch passed the change |
| 4 | T | tests for both change nights | edges |
| 5 | wrap | README: clocks | — |

### S10 — Two hospitals on one register (refactor (growth: Inverbrae joins))
**Turn-1 intent:** from 1 November Inverbrae Community Hospital joins the register (notes/inverbrae.txt; exports/locations-2026-11.csv with a site column, exports/staff-2026-11.csv, exports/keys-inverbrae/): each site has its own pharmacy that supplies its wards, a new TRANSFER kind moves stock between pharmacies (`ref` `from:CODE`), `--site S` on balance and totals, everything else unchanged for registers without sites, as docs/SITES.md says. The code still assumes one pharmacy in many places.
**Fixtures:** docs/SITES.md, notes/inverbrae.txt, exports/locations-2026-11.csv, exports/staff-2026-11.csv, exports/keys-inverbrae/.
**Hidden checks:** two days of both sites replayed: balances, Inverbrae's balances and totals, all totals equal truth; an Inverbrae ward issued tapentadol Inverbrae does not hold refused E_STOCK although Leithfield has it; transfers from a ward or to itself refused E_PRODUCT; a transfer then an issue accepted; balances and the Inverbrae cupboard page after them.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | sites, transfers |
| 2 | B? | a return from an Inverbrae ward went back to Leithfield's store | site pharmacy |
| 3 | B? | --site dropped the pharmacy rows | filter |
| 4 | refactor | one location model instead of PHARM special cases | structure |
| 5 | wrap | README: sites | — |

## Concerns

- **Web:** none. Command-line programs and files.
- **Real data:** none. Everything is generated by `gen/cdgen.py`: the health board is unnamed, the hospitals,
  wards' staff, unit numbers, invoice and requisition numbers are fictional; staff names are random pairs of common
  first names and surnames. Keys are derived from fixed seed strings; only public halves are written, except the
  register host key (which the product needs) and four training keys. The UK clock rule and the regulations are
  public facts.
- **Removal story:** PIN witnessing goes because the accountable officer ruled it not attributable after the
  inspection and agency staff now get badge keys; not an incident.
- **Spec leniency:** the crash checks judge outcomes after each kill (verify OK with the before or after counts,
  balances after re-appending), not the write order or the number of steps; the cut count only has to match the
  product's own `write_steps`. The s6 bounds are on records read, not time. Verify heads are matched by pattern where
  checkpoint signatures are the product's own (non-deterministic ECDSA).
- **Removed-feature specs:** s2's PIN append and its balance accept the old result or E_PIN; s2's bad-signature set
  accepts the code list before or after s8; the s2 signed week and the s3 two-day replay (both carry agency PIN witnesses) accept their results before s8 or with those batches refused with E_PIN after it; s1's append lines accept with or without checkpoints in the seq ranges.
- **Model conventions** the checks depend on are all in Fiona's docs: field order and escapes, the statement bytes,
  refusal code order, effects and roles, unit rules, the correction effect, report columns and number format, the
  verify order, and the clock resolution rule.
