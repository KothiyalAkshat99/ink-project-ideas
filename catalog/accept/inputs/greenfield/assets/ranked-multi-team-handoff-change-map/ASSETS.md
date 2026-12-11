# handoffdiff assets — Daniel's `charger-handoffs/` folder

Everything is generated, own work (CC0). The product (WB-22 wallbox, CTRL-MB board, DC-60 charger), the company and
every person are fictional; e-mail addresses use the reserved `charger.example` domain. Standards named in the text
(IEC 61851-1, IEC 62955, EN 301 489) and the STM32G474 part are real public references, used as an engineer would.

Regenerate (stdlib Python + the `git` binary, no network):
```
python3 -I gen/handoffs.py --out samples --truth truth --check-inputs check_inputs
```

**How the repo history is made reproducible.** `gen/handoffs.py` keeps the handoff documents as a data model, renders
each commit's Markdown, and writes one `git fast-import` stream with fixed author/committer names, e-mails and
timestamps (`+0000`). Commit ids therefore depend only on content (stable across git versions; truth and the acks
e-mail quote them). Each dated bundle is cut from that repo with exactly the refs it should carry (`git bundle create
--all` on a throwaway bare clone, `pack.threads=1`). Bundle *bytes* also depend on the git version's pack writer:
built and hashed with **git 2.53.0** (two full runs byte-identical). On another git version re-check with
`git bundle verify` + `git ls-remote <bundle>`; the commit ids in `truth/checks.json` must match.

| File | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/charger-handoffs/handoff-docs-2026-03-30.bundle` | the handoff repo as of 30 Mar: `main` c01–c08 (README, teams.yaml, `handoffs/board-rev-c.md` hw→fw+lab with A-001..A-004 and C-001..C-014, `handoffs/fw-rc3.md` fw→lab F-101..F-110 saved with CRLF and `fw_version: 3.10` unquoted, a copy-me `C-000` example inside a 4-backtick fence, two evidence PDFs + the hw-internal review minutes), tag `rev-c-handoff-v1` | s1, s2 | generated | CC0 | 15 KB | handoffs.py |
| `samples/charger-handoffs/acks-from-leads-2026-03-30.txt` | Daniel's note of what each lead said they read: firmware `b917b17` (c06), lab `3a69cfcf0` (c03), hardware at the tag | s2 → later | generated | CC0 | <1 KB | handoffs.py |
| `samples/charger-handoffs/handoff-docs-2026-04-07.bundle` | + c09–c14: C-009 due 27 Mar → 3 Apr; Tomás's rewrap of C-003/C-011/A-001 and C-006 moved (no field change); C-007 19200 8E1; C-004 folded into C-012; A-002 J4 pinout `holds` → `changed`; C-015 new; an `all` note on C-005 and a `hw-internal` note on C-010; teams.yaml gets `audiences`; F-107 5 s | s3–s6 | generated | CC0 | 19 KB | handoffs.py |
| `samples/charger-handoffs/jira/HWFW-handoff-questions-2026-04-07.csv` | Jira CSV export (CRLF, repeated `Labels` column, `dd/MMM/yy h:mm AM` dates, quoted text with commas): 8 issues with `handoff:<id>` labels; HWFW-224 has two handoff labels, HWFW-222 points at the removed C-004, HWFW-229 has none; statuses To Do / In Progress / Done / Won't Do | s5, s10 | generated | CC0 | 2 KB | handoffs.py |
| `samples/charger-handoffs/handoff-docs-2026-04-14.bundle` | + c15 (C-009 retitled, rewrap at 88) and four branches from c15: `hw/rev-c-dates` (C-010 → 17 Apr, C-009 done, C-015 → 24 Apr), `dosei/meter-wording` (C-007 wording, C-008 owner; his editor wrote YAML block lists and rewrapped at 100, so a plain `git merge` with rev-c-dates conflicts), `hw/j4-due` (C-012 → 17 Apr, C-013 owner Ruth, C-006 done), `fw/j4-due` (C-012 → 24 Apr, same C-013 owner, C-006 deleted) | s5 (update), s7, s8 | generated | CC0 | 24 KB | handoffs.py |
| `samples/charger-handoffs/merge-rules-daniel.md` | Daniel's field-merge rules (ancestor compare, both-changed = conflict kept, delete vs modify = conflict, whitespace-only scope is equal) | s7, s8 | generated | CC0 | 1 KB | handoffs.py |
| `samples/charger-handoffs/handoff-docs-2026-04-28.bundle` | + c16–c19 on main: the field merge of rev-c-dates + meter wording, J4 sheet 4 **v2** (PE/PP swapped) with C-012 due 24 Apr and C-006 done (c17), the meter register map renamed with identical bytes (c18), `handoffs/lab-precompliance.md` lab→hw+fw L-201..L-204 (c19); branches kept | s9, s10 | generated | CC0 | 29 KB | handoffs.py |
| `samples/charger-handoffs/archive/charger-handoffs-2023-2026.bundle` | 2023-06..2026-02 archive: 24 handoffs, 1,900 single-edit commits (due shifts, scope edits, status, owner, rewraps, new commitments) by six people | s10 (L turn, timing) | generated, seed 2611 | CC0 | 3.9 MB | handoffs.py |
| `check_inputs/dc60-handoffs.bundle` | hidden check-time repo (never staged): DC-60 power-stage draft with C-101 twice (lines 13 and 32) and an unclosed `due: [` on line 27; DC-60 firmware handoff with a depends_on cycle F-201→F-203→F-202→F-201, an unknown `X-999`, and A-101 changed in the last commit | s1 hunt, s4 hunt | generated | CC0 | 2 KB | handoffs.py |
| `truth/checks.json` | commit ids per step, per-team field diffs (s3, s10), impact sets (s4, s10), question counts (s5), merge results and conflicts (s7, s8), evidence blob ids + sha256 of both sheet-4 PDFs (s9), archive ids and counts, hidden-bundle line numbers; `spec.*` short lists named by the specs | all | reference model in handoffs.py | — | 21 KB | handoffs.py |

Totals: samples 4.0 MB in 8 files (the bundles carry the evidence PDFs: one-page vector PDFs written by the
generator, no timestamps); check_inputs 2 KB; truth 21 KB; generator 60 KB. Everything committed (largest file
3.9 MB < 5 MB).

**Self-checks in the generator:** every rendered snapshot is re-parsed by an independent reference parser and must give
back every field (block-style YAML lists, quoted note text, CRLF, the 4-backtick fence with `C-000` ignored); the s7
pair is merged with plain `git merge` in a scratch clone and must conflict (recorded as `s7.git_textual_conflict`).

**Truth semantics (stated so the checks stay fair).** A team's view = handoffs whose `to` names it (its own handoffs
too for `list --team`), minus items and notes whose `audience` excludes it (teams.yaml: `hw-internal: [hw]`).
Diff = per id, fields whose value differs between the team's ack and HEAD; scope compared whitespace-normalised;
layout (wrap width, YAML flow vs block list, block order) is never a change. Impact = commitments the team receives
that depend (transitively) on an assumption that changed, was added or removed since the ack; the due-slip rule adds
dependents of commitments whose `due` moved. Merge = field-level three-way against the merge base.

**Gaps:** commit timestamps are UTC; Jira text is English only; the archive's prose is word-salad from a fixed
vocabulary (only timing and exit code are checked on it; counts are in truth for reference).
