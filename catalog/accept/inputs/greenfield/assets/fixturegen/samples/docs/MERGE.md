# Merging two convenors' copies

    fg merge --season DIR --base BASE --ours OURS --theirs THEIRS --out MERGED --conflicts CONFLICTS

All three files must have the same games (else exit 2, `error: fixture ID missing from ours|theirs|base`).
A game's placement is (date, start, venue, court, status).

1. For each game: ours = base -> theirs; theirs = base -> ours; ours = theirs -> that; otherwise both changed
   it differently: it stays as in base and gets a conflict row `ID,EDIT,` (empty `with`).
2. Then, on the merged schedule (POSTPONED games ignored), find groups:
   COURT = games on the same date, venue and court that overlap, taken as runs (sorted by start then id, a game
   joins the run when it starts before the latest end so far); TEAM = a team's games on one date (2 or more).
   In every group, each game whose placement differs from base goes back to base and gets a row
   `ID,COURT|TEAM,OTHERS` (OTHERS = the other ids of the group, sorted, space separated). All of a pass's
   reverts happen together; repeat until a pass changes nothing. The same row is written once.
3. MERGED: schedule version 2. CONFLICTS: `id,kind,with`, sorted by id, kind, with. It prints

    merge fixtures=N changed=X conflicts=K

   (X = games whose placement differs from base in MERGED, K = conflict rows).

Swapping ours and theirs must give the same MERGED, the same CONFLICTS and the same line.
