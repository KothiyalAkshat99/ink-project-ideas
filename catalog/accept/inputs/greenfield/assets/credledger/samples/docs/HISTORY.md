# Scanning history — v1 (June 2026)

`credl scan --inv INV --mirrors DIR --history [--stats]` scans every commit reachable from any ref of each mirror
(everything under refs/, loose or in packed-refs; annotated tags peeled), not only HEAD. Objects in a pack that no
ref reaches (left by force-pushes) are not part of history and are not scanned.

- Each commit's whole tree counts, with the same rules, limits and `credl:allow` as docs/SCAN.md; the log is not
  written for history scans.
- A history finding is `(repo, path, line, rule, cred)` for every path at which any commit holds a blob with that
  secret on that line; the same blob at two paths gives two findings, wherever it was read first.
- first_seen of a credential found here: the earliest committer date (Toronto date) of a commit holding it.
- Output line: `scanned R repositories, C commits: F findings` — C counts each repository's reachable commits
  (a commit shared by two forks counts in both), F distinct findings of this run.

`--stats` adds one line on stderr: `stats commits=C trees=T blobs=B` where T and B are the tree and blob objects whose
content credl actually read through `git cat-file --batch` in this run (a blob skipped as too_large by size is not
read).
