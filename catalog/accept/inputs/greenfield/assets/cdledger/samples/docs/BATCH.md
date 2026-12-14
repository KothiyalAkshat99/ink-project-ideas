# Batches from the ward tablets and the pharmacy terminal

Version 1, March 2026.

A batch is a CSV file (RFC 4180 quoting, `\n` line ends). Line 1 is `batch,ID` (ID: letters, digits and `-`, at most
40 characters, unique to the batch). Line 2 is exactly

```
kind,location,product,qty,when,by,witness,patient,ref,note,sig_by,sig_wit
```

and every further line is one entry. Line numbers in messages count from 1 at the `batch,` line, so the first entry
is line 3. A batch is all or nothing: the first refused line refuses the whole batch and nothing is written.
Entries are checked one after the other in file order, each against the register as it would be with the batch's
earlier entries added.

| Field | Format |
|---|---|
| `kind` | RECEIVE, ISSUE, ADMIN, RETURN, DESTROY or CHECK (RULES.md) |
| `location` | a code from locations.csv |
| `product` | a code from formulary.csv |
| `qty` | a number and a unit separated by one space: `2 tab`, `1 amp`, `56 cap`, `1 patch`. Digits with an optional decimal part; no sign, no exponent |
| `when` | UK local time on the ward: `YYYY-MM-DDTHH:MM` |
| `by` | staff id of the person making the entry |
| `witness` | staff id of the second person (RULES.md says when it is required) |
| `patient` | hospital unit number `LG` + 6 digits; required for ADMIN, empty for everything else. We never record CHI numbers here |
| `ref` | free text: invoice, requisition, destruction note number |
| `note` | free text |
| `sig_by`, `sig_wit` | base64 signatures made by the tablet (ignored until the signing work; copied into the register as they are) |

## Refusal codes, in the order they are checked for each line

1. `E_SYNTAX`: wrong number of fields, unknown kind, malformed `qty` or `when` (or a date that does not exist),
   ADMIN without a unit number or another kind with one. Also for a bad line 1 or line 2 (reported as line 1 or 2).
2. `E_PRODUCT`: unknown location or product, or a kind at the wrong kind of location (RULES.md).
3. `E_UNITS`: the quantity's unit is not the product's unit, a count that is not a whole number, or a zero quantity
   (a CHECK may count 0).
4. `E_WITNESS`: a witness required and missing, or the witness is the same person as `by`.
5. `E_STAFF`: `by` or `witness` not in staff.csv, or not in post on the date of `when`.
6. `E_ROLE`: `by`'s role not allowed for the kind, then the witness's role.
7. `E_STOCK`: the entry would take any balance below zero.

The batch line is checked before the entries; for a malformed `batch,` line the message is `refused line=1
code=E_SYNTAX`, for a wrong header line `refused line=2 code=E_SYNTAX`.
