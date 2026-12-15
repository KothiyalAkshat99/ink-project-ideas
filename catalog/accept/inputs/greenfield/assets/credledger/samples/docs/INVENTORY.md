# The credential inventory (credl) — v1, April 2026

Priya Raman, Application Security, Quillfern (Toronto). Spec for the tool, not for the CI.

## What it is

One folder (`INV`, the inventory) that the tool owns. It remembers every credential we have found in our git
history, where it was found, who owns those places, which services use it, and later what we did about it. The
folder layout and file formats inside `INV` are the tool's business. Two rules about it are not:

1. **No secret is ever written into INV**, in any file, in any form that gives the value back (no plaintext, no
   base64, no reversible encoding). We identify a credential by its id (below) and show people a hint.
2. Every command that changes INV either completes or leaves INV exactly as it was.

## Credential id and hint

- `cred` = the first 16 lower-case hex digits of SHA-256 over the secret's UTF-8 bytes.
- `hint` = the secret's first 4 characters, `...`, its last 4 characters (`pgw_...4uTx`).

The vault team runs the same hash over the values they hold, so their exports join with ours by `cred`.

## Ingesting a gitleaks report

`credl ingest --inv INV --mirror MIRRORS/NAME.git REPORT.json`

- The CI runs gitleaks 8 with our rules (docs/SCAN.md lists them) over each repository's history and keeps the
  JSON report (`--report-format json`): an array of findings. We use `RuleID`, `File`, `StartLine`, `Commit`,
  `Secret`, `Date` (RFC 3339) and `Email`; the other fields are ignored.
- The repository is named after the mirror folder without `.git` (`mirrors/payments-api.git` → `payments-api`).
- A finding is the same finding when repository, `Commit`, `File`, `StartLine`, `RuleID` and credential are the
  same; seen again (in this report or an earlier one) it is a duplicate and changes nothing.
- The whole report is refused (exit 2, nothing changes) when it is not JSON, is not an array, or any finding lacks
  a non-empty string `Secret`, `RuleID` or `File`, an integer `StartLine` ≥ 1, or a parseable `Date`. Say which
  finding (1-based) and why.
- Output, one line on stdout: `ingested N findings (D duplicate), C new credentials` — N findings in the report,
  D of them duplicates, C credentials the inventory did not know before.
- A refusal is one line on stderr starting `refused: `, exit 2.

## Places and owners

A *place* is a (repository, path) where a credential was found. Its owners come from the repository's CODEOWNERS
at the mirror's HEAD, as docs/OWNERS.md says (the path need not exist at HEAD any more).

## Reports

`credl list --inv INV --csv OUT` — one row per credential:

| column | value |
|---|---|
| cred | the id |
| rule | the rule ids it was found under, sorted, `;`-joined |
| hint | as above |
| repos | the repositories of its places, sorted, `;`-joined |
| places | how many distinct places |
| owners | the owners of all its places, sorted, `;`-joined, or `UNOWNED` |
| first_seen | the earliest date we have evidence of it: the finding's `Date`, as a **Toronto** calendar date (America/Toronto, EST/EDT) |

Rows sorted by first_seen, then cred. Sorting of text is ordinal (byte order of UTF-8 / code point order).

`credl findings --inv INV --csv OUT` — `repo,path,line,rule,cred`, distinct rows over everything ingested or
scanned, sorted by repo, path, line, rule, cred.

CSV everywhere: RFC 4180 (comma, `"` quoting when needed), `\n` line ends, a header row.
