# credl's own scan — v1 (May 2026)

Why: gitleaks runs in CI for 180 of our 300 repositories (notes/coverage.txt). credl scans the mirrors itself so
the inventory does not depend on who set up CI. Scanning is secondary: findings go into the same inventory.

## Command

`credl scan --inv INV --mirror MIRRORS/NAME.git [--log LOG.csv]` scans one mirror;
`credl scan --inv INV --mirrors DIR [--log LOG.csv]` scans every `*.git` folder directly inside DIR, in name order.

It reads the mirror only through `git cat-file --batch` / `--batch-check` (and `git for-each-ref` if you like); it
never checks anything out and never writes into a mirror. v1 scans the tree of HEAD (the branch HEAD points to).
A HEAD that points to a branch that does not exist yet (an empty repository) has nothing to scan.

Output, one line on stdout: `scanned R repositories: F findings, S skipped` — F distinct
`(repo,path,line,rule,cred)` found in this run, S rows written to the log. With `--log` the log is a CSV
`repo,path,reason` sorted by repo, path, reason. Findings join the inventory (places, owners as in
docs/INVENTORY.md; first_seen of a credential seen only here is the HEAD commit's committer date, Toronto date).

## Rules

Each rule is applied to each line (regular expressions, .NET and PCRE agree on these; `\b` is a word boundary):

| rule | pattern | the secret is |
|---|---|---|
| pgw-live-key | `\bpgw_live_[0-9A-Za-z]{28}\b` | the match |
| pgw-test-key | `\bpgw_test_[0-9A-Za-z]{28}\b` | the match |
| hook-signing-secret | `\bqhs_[0-9A-Za-z]{40}\b` | the match |
| svc-token | `\bqsvc\.[A-Za-z0-9_-]{16}\.[A-Za-z0-9_-]{32}\b` | the match |
| ledgerdb-password | `\bLEDGERDB_PASSWORD[ \t]*[=:][ \t]*"?([A-Za-z0-9!#%+.,;@^_~-]{12,64})"?` | group 1 |

Every match counts (two keys on one line are two findings). The gateway, hook and service-token formats are our own
internal services' (the training mirrors' values all contain FAKE/Fake; they are not real keys).

Lines: a blob is split at `\n`; a `\r` at the end of a line is dropped; line numbers start at 1. Each line is
decoded as UTF-8, invalid bytes becoming U+FFFD. A line containing `credl:allow` is not reported (developers mark
sandbox keys in tests that way).

## Limits (the mirrors are not all friendly; the forensics team's quarantine/ has examples)

Nothing below may crash the scan, hang it, or stop it from scanning the rest of the repository and the other
repositories. What is not scanned goes into the log with one reason:

| reason | when | path in the log |
|---|---|---|
| too_large | a blob over 2 MiB (2,097,152 bytes); its content is not read | the file |
| binary | a NUL byte in the first 8,000 bytes | the file |
| long_line | a line over 10,000 bytes (after dropping `\r`); that line is not matched, the rest of the file is | the file (once) |
| symlink | mode 120000; never followed, its target never scanned | the entry |
| submodule | mode 160000 (a commit of another repository) | the entry |
| bad_name | an entry named ``, `.`, `..`, `.git` in any case, or containing `\` or NUL; neither it nor anything below it is scanned | the entry |
| too_deep | a directory that would be the 21st directory level; nothing below it is scanned (a file under 20 directories is fine) | that directory |
| missing | a tree entry, or the branch HEAD names, whose object is not in the mirror | the entry (or the ref, e.g. `refs/heads/main`) |

Paths in every CSV: names joined by `/`; printable ASCII (except `\`) and valid UTF-8 letters as they are; every
other byte (control characters such as a newline, `\`, bytes that are not valid UTF-8) as `\xNN` with upper-case hex.
So a file named `prod` + newline + `.env` is `prod\x0A.env`.
