# roomswap assets (ranked-shared-rehearsal-space-broker): Tomasz's rooms/, exports/, requests/, notices/

Everything is generated (own work, CC0). The conservatory, groups and people are fictional; equipment models are
ordinary product names used descriptively. Exports imitate a generic booking system's iCalendar output (CRLF, folded
lines, escaped commas, VTIMEZONE Europe/London, one UTC `Z` event, TENTATIVE/CANCELLED, METHOD:CANCEL).

Regenerate everything (stdlib only, deterministic, < 2 s):
```
python3 -I gen/make_assets.py --out .
```
The reference rules (overlap, reset, shared wall, fit, allocation, swap, re-offer, access, diff) live in the
generator and match `samples/rooms/BOOKING_RULES.md`.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/rooms/rooms.toml`, `BOOKING_RULES.md` | six rooms (equipment, capacity, noise, reset, walls, floor); rules | s1+ | generated | CC0 | 3 KB | make_assets.py |
| `samples/exports/week41.ics`, `samples/requests/requests_week41.csv` | clean week incl. a UTC event; five requests | s2 | generated | CC0 | 25 KB | make_assets.py |
| `samples/exports/week42.ics` | four planted clashes (overlap, 2 × reset, shared wall) | s3 | generated | CC0 | 25 KB | make_assets.py |
| `samples/exports/week43.ics` | 7 TENTATIVE holds, 1 CANCELLED | s4, s10 | generated | CC0 | 25 KB | make_assets.py |
| `samples/exports/week43_thursday.ics`, `samples/rooms/group_needs.csv` | swap day (brass, big band, quartet) | s5 | generated | CC0 | 6 KB | make_assets.py |
| `samples/exports/week44.ics`, `week44_cancel.ics`, `samples/requests/waitlist.csv` | week after the clock change; cancellations; waitlist | s6-s8 | generated | CC0 | 27 KB | make_assets.py |
| `samples/notices/access-notice.toml`, `samples/requests/access_needs.csv` | lift outage; step-free flags | s7 | generated | CC0 | 1 KB | make_assets.py |
| `samples/exports/week45_v1.ics`, `week45_v2.ics` | two exports differing by two tuning windows | s9 | generated | CC0 | 50 KB | make_assets.py |
| `check_inputs/week46_check.ics` | unseen week, one reset clash across a UTC event (check-only) | s3 checks | generated | CC0 | 25 KB | make_assets.py |
| `truth/s1_*.csv` … `truth/s10_export_week43.csv`, `truth/truth.json` | expected room lists, allocations, clashes, capacity, swaps, re-offers, moves, affected, export | s1-s10 | generator | CC0 | 8 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
