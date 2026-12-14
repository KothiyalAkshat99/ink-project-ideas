# cdl verify for inspectors

Version 7, August 2026.

The board's CD inspection team and the CD accountable officer use `cdl verify` on a copy of a register. It must name
the first bad record exactly: they read the register up to it by hand.

`cdl verify --reg REG [--anchor FILE]`. The anchor file is one line `seq=N hash=H`, copied from the last checkpoint
on the previous inspection report.

Each record, in file order, is checked in this order; the first failure stops verify:

| # | Reason | Fails when |
|---|---|---|
| 1 | SYNTAX | VERIFY.md |
| 2 | SEQ | VERIFY.md |
| 3 | LINK | VERIFY.md |
| 4 | HASH | VERIFY.md |
| 5 | TIME | `at` is earlier than the previous record's `at` |
| 6 | KEY | SIGNING.md |
| 7 | SIG_BY | SIGNING.md |
| 8 | SIG_WIT | SIGNING.md |
| 9 | RULE | an entry that append would have refused for any reason other than E_STAFF, E_SIG and E_STOCK (judging E_LATE against the record's own `at`, and E_REF against the records before it); a checkpoint with any field filled other than seq, at, kind, by, sig_by, batch, prev, hash |
| 10 | STOCK | the entry takes a balance below zero, applying the register in order |

Then, if `--anchor` is given: when the record whose seq is N has passed its checks, its hash must be H (else
`ANCHOR` on that line). If the register ends before seq N: `FAIL line=<number of lines + 1> seq=- reason=ANCHOR`.

Output unchanged: `OK entries=N checkpoints=C head=H` or `FAIL line=L seq=S reason=R`. Verify never writes anything.

Someone with the register host's key can rewrite the chain and re-sign checkpoints. They still cannot sign as a nurse,
cannot make stock appear from nowhere, and cannot change what the last inspection anchored; that is what KEY, the two
SIG checks, RULE, STOCK and ANCHOR are for.
