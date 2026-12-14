# The register folder and register.cdl

Fiona Lennox, pharmacy systems, Leithfield General Hospital. Version 1, March 2026.

This is the approved electronic register for Schedule 2 controlled drugs (and the drugs the board's CD policy says we
record as if they were). It replaces the bound books on the five pilot areas. The Misuse of Drugs Regulations 2001
(regs 19 and 20, which apply in Scotland) allow a computerised register as long as every entry is attributable, cannot
be altered, and is made on the day (or, if that is not reasonably practicable, the next day). Corrections are made by
a dated note, never by changing or deleting an entry. Everything below exists to make that true and checkable.

## Folder

A register lives in one folder (called REG below):

| Path | What |
|---|---|
| `formulary.csv` | the CD products we hold: `code,drug,strength,form,unit,schedule` |
| `locations.csv` | `code,name,kind` (kind `pharmacy` or `ward`) |
| `staff.csv` | `id,name,role,valid_from,valid_to` (dates in UK local date; empty valid_to = still in post) |
| `keys/<id>.pub` | each staff member's public key (from their badge; used from the signing work) |
| `register.cdl` | the register itself (created by the first append) |

Nothing else in the folder belongs to the register. The program may keep its own files in the folder but the
register file is the only record: anything else can be deleted at any time and must be rebuilt from it.

## register.cdl

UTF-8 text, one record per line, every line ends with `\n` (no `\r`). A record has 17 fields separated by `|`:

```
seq|at|kind|location|product|qty|when|by|witness|patient|ref|note|sig_by|sig_wit|batch|prev|hash
```

| Field | Meaning |
|---|---|
| `seq` | 1, 2, 3, ... in file order, no gaps |
| `at` | when the register host wrote the record, UTC, `YYYY-MM-DDTHH:MM:SSZ` |
| `kind` ... `note` | the entry exactly as the ward tablet or pharmacy terminal sent it (see BATCH.md) |
| `sig_by`, `sig_wit` | the signatures the tablet sent with it (checked from the signing work; stored as sent) |
| `batch` | the id of the batch the entry came in |
| `prev` | the `hash` of the previous record (64 `0` for the first) |
| `hash` | lower-case hex SHA-256 of the UTF-8 bytes of the line up to, not including, the last `|` |

The ten fields `kind` to `note` are written with three escapes so that they can never break the line:
`%` as `%25`, `|` as `%7C`, line feed as `%0A`, carriage return as `%0D`. Nothing else is escaped. The other fields
never contain those characters.

All records of one append get the same `at`. Records are never rewritten: an append only adds lines at the end.

## Clock

Normally `at` is the host's clock. When the environment variable `CDL_NOW` is set (same format as `at`) the program
uses that instead. All tests and all replays of old batches set it.

UK local time is GMT, and BST (GMT+1) from 01:00 UTC on the last Sunday of March to 01:00 UTC on the last Sunday of
October. Do not rely on the machine's time zone settings or tz database: use this rule. A `when` in a batch is UK local
time as the nurse saw it on the ward clock.

## Commands

```
cdl append --reg REG BATCH.csv        # one line on stdout: `appended N entries seq A-B` (exit 0)
                                      #                  or `refused line=L code=CODE` (exit 2, nothing written)
cdl balance --reg REG --csv OUT       # REPORTS.md
cdl checks --reg REG --csv OUT        # REPORTS.md; prints `checks=N discrepancies=D`
cdl verify --reg REG                  # VERIFY.md; one line on stdout, exit 0 when OK, 1 when not
```

In `appended N entries seq A-B`, N counts the batch's entries and A-B are the seq numbers they got.
