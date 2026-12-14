# Tracing a credential through history — v1 (June 2026)

`credl trace --inv INV --cred ID --csv OUT` after a history scan (docs/HISTORY.md) lists where and when the credential
entered and left each place. Unknown id (not in the inventory) → `refused: unknown credential ID`, exit 2.

For every repository and every commit C reachable from its refs, and every path p:
- `added` at C when C holds the credential at p and **no** parent of C does (a root commit has no parents);
- `removed` at C when C does not hold it at p and **at least one** parent does.

"Holds at p" = the blob at p in C's tree has the secret on a scanned line (same rules, limits and `credl:allow` as
the scan). A merge that brings in a branch's secret is not an `added` (its second parent had it); a rename is a
`removed` at the old path and an `added` at the new one in the same commit; a revert that brings it back is a new
`added`.

Columns `repo,commit,date,author,path,line,event`:
- commit = full id; date = the committer date in Toronto local time, ISO 8601 with its offset
  (`2024-03-10T10:30:00-04:00`); author = the author e-mail;
- line = the first line holding it: in C for `added`, in the first parent (in parent order) that held it for
  `removed`.

Sorted by repo, then committer time, then commit id, then path, then event. Forks share commits: each repository
gets its own rows.
