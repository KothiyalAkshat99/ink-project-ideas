# roomswap — rehearsal-room booking checker and broker over iCalendar exports for a music conservatory (Go 1.22, BurntSushi/toml, bbolt from s8, go test, single-binary CLI, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept, product renamed roomswap; the phase-1 rework from a shared web booking page to an admin's CLI over .ics exports is kept) · **Domain:** facilities / scheduling · **Depth:** 3/5 · **Platform:** CLI (single static binary)

**Persona:** Tomasz Wierzba, 39, systems administrator at a mid-size music conservatory. The college's room-booking
system (RBS) exports `.ics` and CSV but knows nothing about shared walls (percussion next to the harp room), the
hall's 45-minute reset after an orchestra, or which groups need step-free access. Coordinators keep asking him to
"sort out the clashes". He writes Go for his other admin tools (LDAP sync, printer quotas) and wants one binary on
the coordinators' shared Linux box. Works with RFC 5545 `.ics`, CSV, TOML config, cron and git.

**Why not an existing tool:** the RBS cannot be extended; calendar apps check overlaps only. He needs the
conservatory's own rules over the exports, allocation and swap search that respect them, and a journal so two
coordinators cannot both get a room.

## Stack

**Language / toolchain:** Go 1.22 (module mode, vendored deps), `go test`. **Dependencies:** s1
`github.com/BurntSushi/toml v1.4.0`; s8 `go.etcd.io/bbolt v1.3.11` for the claim journal. The `.ics` reader is
hand-written (unfolding, escaping, TZID Europe/London with the zone database, UTC `Z` times). The phase-1 optional
bubbletea terminal view is dropped: it would add a TUI dependency that no check can see, and s8 is about the
journal.

**Kept hand-written (the measurable core):** the iCalendar reader/writer, room matching, allocation, clash rules
(overlap, reset, shared wall), hold/cancel handling, swap search, waitlist re-offer, access moves, journal claims,
export diff, per-room export.

**System libraries:** none (static binary). **Vendoring:** `go mod vendor` with the module cache filled before s1 (toml)
and s8 (bbolt); `GOFLAGS=-mod=vendor`, `GOPROXY=off`. **Size:** module cache ≈ 5 MB; data 0.3 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | vendored modules; Go toolchain on jade |
| Run offline | PASS | local files; the claim journal is a local bbolt file |
| Assets obtainable | PASS | generated rooms.toml and RBS-style exports (CRLF, folded lines, escaped commas, VTIMEZONE, TZID and UTC times, TENTATIVE/CANCELLED, METHOD:CANCEL) |
| Testable objectively | PASS | every rule is written in `rooms/BOOKING_RULES.md`; allocation and swaps are deterministic; the race is checked by exit codes of two concurrent processes |
| Size | PASS | 0.3 MB |
| Display | PASS | no GUI |

## Assets

**Where the persona keeps it:** next to the project: `rooms/` (`rooms.toml`, `BOOKING_RULES.md`, `group_needs.csv`),
`exports/` (`week41.ics` … `week45_v2.ics`, `week43_thursday.ics`, `week44_cancel.ics`), `requests/`
(`requests_week41.csv`, `waitlist.csv`, `access_needs.csv`), `notices/access-notice.toml`.
**Local set:** `assets/ranked-shared-rehearsal-space-broker/` (see ASSETS.md).

**Truth:** matching rooms, allocations, clash lists, capacity, confirmed hold, feasible swaps, re-offers, access
moves, affected bookings, per-room export. **Check-only:** `check_inputs/week46_check.ics` (an unseen week with one
reset clash across a UTC event).

## Product thinking

**Vision.** `roomswap validate` every morning from cron, `roomswap allocate` for requests, `roomswap swap` when two
groups want the same room, and claims that never double-book.

**Who uses it and why.** Tomasz runs it; three coordinators use it on a shared box; porters get per-room calendars.

**Core domain model.** Rooms (equipment kinds, capacity, noise class, reset, shared walls, floor) → bookings (UID,
room, time, group, size, categories, status) → rules → requests and waitlist → claims journal → exports.

**Hard technical cores.** RFC 5545 parsing (folding, escaping, TZID vs Z); reset buffers and wall adjacency; a swap
search that re-checks every rule for both parties; ordered waitlist; concurrency with a journal and lock; diffing
exports by UID.

**Done at month 10.** Rooms, allocation, validation, holds, swaps, cancellations, access, safe claims, change
impact and per-room exports, with a README for the coordinators.

**Prompt guards.**
- Turn 1 of s1 says where `rooms/` and `exports/` are; `BOOKING_RULES.md` holds the rules.
- No prompt asks to fetch anything; modules are vendored.
- Q turns ask for an explanation only.

**Product over months:** rooms → allocate → reset/walls (clash) → holds (clash) → swaps → waitlist → access → journal
(clash) → change impact → export.

**Planted clashes (X):**
- **X1 (s2 → s3): a booking blocks only its own room and time.** Allocation in s2 checks overlaps in one room. The
  rules add reset minutes after each booking and loud bookings blocking rooms that share a wall; "free" becomes a
  rule over neighbours and buffers.
- **X2 (s2 → s4): every event in the export is a booking.** Week 43 has TENTATIVE holds (block, counted apart) and a
  CANCELLED event (blocks nothing); s6 adds a METHOD:CANCEL file.
- **X3 (s2 → s8): roomswap is the only writer.** Two coordinators run `claim` at once; read-check-write without a
  lock gives both the room. Claims go through an append-only journal (bbolt) with a transaction.

**Fixtures:** see Assets; generator `gen/make_assets.py` (seeded, stdlib) with the reference rules inside.

**Test surface (guessed in `reference_adapter.py`; the model invents the real CLI):** `roomswap rooms --config F
--needs K [--quiet]`, `allocate --ics W --requests R`, `validate W`, `capacity W`, `confirm --uid U -o OUT`, `swap
--uid U --needs N`, `reoffer --cancel C --waitlist L`, `access --notice N --access A`, `claim --journal J --room R
--start T --minutes M`, `diff OLD NEW`, `export --dir D`. `go test ./...` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Rooms file** (add) | coordinators want room clashes sorted out and the booking system cannot; first list the rooms that match a need | piano+quiet == R2, R4 (digital piano is keyboard); drum kit; two needs | rooms/rooms.toml, rooms/BOOKING_RULES.md | start, B?, Q, add, add, T, wrap | BurntSushi/toml v1.4.0 vendored |
| 2 | **Allocate requests** (add) | pick a free room that fits for each request in the week's export | allocations == truth; the 13:00Z masterclass blocks Room 2 at 14:00; nothing fits → empty | exports/week41.ics, requests/requests_week41.csv | start, B?, M, add next best times, Q, add fairness over the week, T, wrap | none new |
| 3 | **Reset buffers and shared walls** (add, **X1**) | validate the week: every pair that overlaps or leaves no reset time, with the reason | clashes == truth (overlap, 2 × reset, shared_wall); unseen week; allocations unchanged | exports/week42.ics | start, X, add shared walls, B?, add ways out of a clash, Q, T, wrap | none new |
| 4 | **Holds** (support, **X2**) | held and confirmed minutes per room, side by side | capacity == truth; cancelled ignored; confirmed status written | exports/week43.ics | start, X, add confirm a hold, B?, add old holds, T, wrap | none new |
| 5 | **Swap proposal** (add) | the bookings a group can swap with so that every rule holds for both | feasible partners == truth; none for the quartet, explained | exports/week43_thursday.ics, rooms/group_needs.csv | start, B?, add why not, M, add swaps of three, add swap carried out, Q, T, wrap | none new |
| 6 | **Cancellations** (add) | which slots become free when a rehearsal is cancelled | re-offers == truth; week after the clock change has no false clashes | exports/week44.ics, exports/week44_cancel.ics, requests/waitlist.csv | start, B?, add re-offer to the waiting list, M, add offers with an answer, Q, T, wrap | none new |
| 7 | **Access** (add) | lift out: which step-free groups have to move, and where to | moves == truth (some to R4, some impossible); re-offers unchanged | notices/access-notice.toml, requests/access_needs.csv | start, B?, M, add room for those who cannot move, Q, add notice for each group, T, wrap | none new |
| 8 | **Two coordinators** (reliability, **X3**) | claims through a journal, so the second one fails cleanly | race exit codes "0 n"; second claim fails with a message; validation unchanged | none new | start, X, B?, add list and release, L, add claims that did not survive a new export, T, wrap | bbolt v1.3.11 vendored |
| 9 | **Maintenance window diff** (add) | which bookings the new piano-tuning windows affect | affected == truth (reset edges); identical exports → nothing | exports/week45_v1.ics, exports/week45_v2.ics | start, B?, add new rooms for the affected, M, Q, add any change between two exports, T, wrap | none new |
| 10 | **Room plan export** (add) | the confirmed week as one .ics per room for the porters | per-room UIDs == truth (no holds or cancellations); capacity unchanged; tests | none new | start, B?, add unresolved requests, Q, add door sheets, T, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Rooms file (add)
**Turn-1 intent:** Tomasz is building `roomswap`, a single Go binary for the coordinators' shared Linux box: they keep
asking him to sort out clashes over rehearsal rooms, and the college's booking system exports calendars but knows
nothing about shared walls, the hall's reset time or which groups need step-free access. It starts with the rooms
themselves: here is `rooms/rooms.toml` with the six practice rooms, and `roomswap rooms --needs piano --quiet` should
list the ones that match. The toml module is vendored; no internet.

**Deps before this session:** github.com/BurntSushi/toml v1.4.0 (vendored).

**Hidden checks:** piano + quiet == R2, R4 (rule: digital/stage pianos are keyboards); drum-kit rooms; (R_needs; rule, turn 4) two needs at once. `go test` passes.

**Stretch:** `--json` output [same rooms as the plain list].

**Fixtures:** rooms/rooms.toml, rooms/BOOKING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | TOML, matching |
| 2 | B? (fallback Q) | Room 6's digital piano is offered | kinds |
| 3 | Q | why TOML and not CSV (explain only) | — |
| 4 | add | several needs at once, such as a PA and a piano: only rooms that have all of them (R_needs) | matching |
| 5 | add | `--floor 0`, only the ground-floor rooms, for a group that needs step-free access | floor filter (no spec) |
| 6 | T | table tests | tests |
| 7 | wrap | README | — |

### S2 — Allocate requests (add)
**Turn-1 intent:** coordinators send Tomasz lists of groups that still need a room, and he goes through the calendar
by eye. Here is this week's RBS export (`exports/week41.ics`) and the requests (`requests/requests_week41.csv`). For
each request `roomswap` should name a room that is free at that time and has what the group needs, and leave it open
when there is none.

**Deps before this session:** none new.

**Hidden checks:** allocations == truth; (rule) the masterclass logged as 13:00Z blocks Room 2 at 14:00 local; (rule)
smallest room; a request nothing fits stays empty.

**Fixtures:** exports/week41.ics, requests/requests_week41.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ICS, free and fitting rooms |
| 2 | B? (fallback Q: what the export's time zones mean; explain only) | the Tuesday chamber group lands in Room 2 on top of the visiting artist's masterclass | an event in UTC |
| 3 | M | the hall goes to a trio while the chamber room is empty: take the smallest room that fits, and the lowest id when two are equal, as rule 4 of `rooms/BOOKING_RULES.md` says (R_smallest) | preference |
| 4 | add | "nothing free" is no answer for a coordinator: for a request left open show what was missing (equipment, size or time), and the nearest times that day and the next at which a fitting room is free (no spec) | alternatives |
| 5 | T | table tests | tests |
| 6 | wrap | README | — |

### S3 — Reset buffers and shared walls (add, X1)
**Turn-1 intent:** the college's system happily books the choir into the hall the minute the orchestra stops, while
the chairs are still out. Rooms need a reset time after every booking; it is rule 1 in `rooms/BOOKING_RULES.md`. Check
the week in `exports/week42.ics` and list every pair of bookings that clash, with the reason.

**Deps before this session:** none new.

**Hidden checks:** (rule) clashes == truth; (rule) the percussion/harp wall clash; an unseen check-time week; s2
allocations unchanged.

**Fixtures:** exports/week42.ics; check-time `check_inputs/week46_check.ics`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | overlaps, reset |
| 2 | B? (fallback Q: why the hall needs 45 minutes; explain only) | two bookings that only touch in a room without reset time are listed | edge of the interval |
| 3 | add | the harp class next door to the percussion rehearsal: rule 2 of the same file, a loud booking and any other on the two sides of a shared wall (R_wall) | shared walls |
| 4 | add | a list of clashes is only half the work: for each one the smallest change that would solve it, another free room at the same time or a shift by some minutes, checked against all the rules so that it makes no new clash (no spec) | ways out |
| 5 | T | tests with a small week of his own | tests |
| 6 | wrap | README | — |

### S4 — Holds (support, X2)
**Turn-1 intent:** coordinators put provisional holds into the calendar as TENTATIVE events, and nobody can see how
much of a room is really booked. For `exports/week43.ics` Tomasz wants the confirmed and the held minutes of each room
side by side. The clash list, with its reset times and shared walls, stays as it is.

**Deps before this session:** none new.

**Hidden checks:** (rule) capacity == truth (cancelled ignored); (R_confirm; rule, turn 3) confirming w43-0005 writes STATUS:CONFIRMED;
validation unchanged.

**Fixtures:** exports/week43.ics.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | status |
| 2 | B? (fallback M: a total line for the whole house) | the cancelled rehearsal still takes up minutes | CANCELLED |
| 3 | add | let him confirm a hold by its id: the calendar file is written again with that event confirmed and everything else untouched (R_confirm) | write-back |
| 4 | add | holds are put in and forgotten: a list of the holds of a week with who holds what, which confirmed bookings or requests they stand in the way of, and which of them clash with each other, so he knows whom to ring first (no spec) | holds to chase |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S5 — Swap proposal (add)
**Turn-1 intent:** on Thursday the brass ensemble sits in Room 2 but wants the hall, and the big band has the hall.
Could they swap, or could brass swap with somebody else? For a booking, `roomswap` should find the bookings it can
change places with so that every rule still holds for both groups. What each group needs is in
`rooms/group_needs.csv`, the day in `exports/week43_thursday.ics`.

**Deps before this session:** none new.

**Hidden checks:** (rule) brass partners == truth; (rule) the quartet has none and the tool says so.

**Fixtures:** exports/week43_thursday.ics, rooms/group_needs.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | feasible swaps |
| 2 | B? (fallback M: the best swap first) | brass is offered a swap that puts the other group in a room without its equipment | both sides |
| 3 | add | for the string quartet it prints nothing and the coordinator thinks it is broken: say for each possible partner which rule stands in the way and for whom (R_why) | explanation |
| 4 | add | when both coordinators agree he wants it done: write the export with the two bookings exchanged, refuse if the week has changed in between, and print a short message for each group with the old and the new room (no spec) | swap carried out |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S6 — Cancellations (add)
**Turn-1 intent:** rehearsals get cancelled (`exports/week44_cancel.ics`), and the empty room is noticed the day
after. Put the cancellations into the week (`exports/week44.ics`) and show which slots become free, in which room,
from when to when, with the reset time taken into account. The waiting list comes after that.

**Deps before this session:** none new.

**Hidden checks:** (R_order; rule, turn 3) re-offers == truth (first request that fits inside the slot); the week after the clocks
change validates clean.

**Fixtures:** exports/week44.ics, exports/week44_cancel.ics, requests/waitlist.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | freed slots |
| 2 | B? (fallback Q: what happens in the night the clocks go back; explain only) | the Monday after the clock change everything is an hour off | October time change |
| 3 | add | now the waiting list (`requests/waitlist.csv`): a freed slot goes to the first request in it, in the order of the file, that fits inside the slot (R_order) | re-offers |
| 4 | add | an offer is not a yes: offers are kept in a file, a group accepts or declines, a declined slot goes to the next one in the list, and he sees which offers are still open for how long (no spec) | offers with an answer |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S7 — Access (add)
**Turn-1 intent:** the lift to floor 2 is out this week (`notices/access-notice.toml`), and some groups cannot use the
stairs (`requests/access_needs.csv`). Which of their bookings in week 44 have to move, and to which room on the ground
floor? Other groups stay where they are, and the re-offers to the waiting list come out as before.

**Deps before this session:** none new.

**Hidden checks:** (rule) moves == truth (allocation rule; impossible moves left empty); re-offers unchanged.

**Fixtures:** notices/access-notice.toml, requests/access_needs.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | access moves |
| 2 | B? (fallback Q: what the notice's dates cover; explain only) | a booking after the lift is repaired is moved as well | period of the notice |
| 3 | add | for two of the bookings there is no free ground-floor room at that time: for each, find a booking down there whose group can take the stairs and could go upstairs instead, with all rules kept for both, and propose the exchange (no spec) | making room |
| 4 | add | people have to know: one message per group concerned with the old and new room, the dates and the reason, a list for the porters, and the same once more for moving back when the notice ends (no spec) | notices, moving back |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S8 — Two coordinators (reliability, X3)
**Turn-1 intent:** two coordinators ran `roomswap` at the same moment on the shared box, and both got Room 4 on
Thursday evening. A claim has to be safe: whoever comes second gets a clear no that names the holder. Tomasz wants the
claims in a journal on disk; bbolt is vendored now.

**Deps before this session:** go.etcd.io/bbolt v1.3.11 (vendored).

**Hidden checks:** (rule) two concurrent claims → exit codes 0 and non-zero; a repeated claim fails with a message;
validation unchanged.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | lock, journal |
| 2 | B? (fallback L: how long a claim waits for the lock) | after a killed run every claim hangs | stale lock |
| 3 | add | claims must be visible and end some day: list them by room or person, release one's own with a reason, and see the history of a slot, who claimed and released it and when (no spec) | list, release, history |
| 4 | add | on Monday a new export comes from the college: which claims are in it as bookings now, which are still only ours, and which the college has given to somebody else, so that he can settle those first (no spec) | claims against a new export |
| 5 | T | tests, with two processes at once | tests |
| 6 | wrap | README | — |

### S9 — Maintenance window diff (add)
**Turn-1 intent:** facilities have put piano tuning into week 45, and nobody told the groups. Compare the export from
before (`exports/week45_v1.ics`) with the new one (`exports/week45_v2.ics`) and show which groups' bookings are
affected by the new windows.

**Deps before this session:** none new.

**Hidden checks:** (rule) affected == truth including reset edges; comparing a file with itself reports nothing.

**Fixtures:** exports/week45_v1.ics, exports/week45_v2.ics.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | diff, affected bookings |
| 2 | B? (fallback M: sorted by day for the phone calls) | the wind quintet ends just before the tuner comes and is not on the list | reset at the edges |
| 3 | add | and where do they go? For each affected group a proposal that keeps all the rules: another room at the same time first, else the nearest time that day, and no room given away twice among the proposals (no spec) | proposals |
| 4 | add | exports change every few days: a summary of everything that differs between two of them, new, gone, moved in time or room, hold turned into booking, and for each change whether it makes a new clash (no spec) | all changes |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S10 — Room plan export (add)
**Turn-1 intent:** the porters unlock the rooms and need to know who is coming, on their phones, without the holds
that may never happen. Export the confirmed bookings of a week as one calendar file (.ics) per room.

**Deps before this session:** none new.

**Hidden checks:** (rule) per-room UIDs == truth (confirmed only); capacity unchanged; tests pass.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | per-room calendars |
| 2 | B? (fallback M: the group's needs in the description of each event) | a phone shows the bookings an hour early | time zone in the files |
| 3 | add | for the weekly meeting a CSV of what is still unresolved: requests without a room, holds not confirmed, clashes and groups on the waiting list, each with the reason and who has to act (no spec) | open matters |
| 4 | add | and paper on the doors: a page per room and day to print, with the bookings, the reset breaks and the free stretches, large enough to read in the corridor, and only the pages that changed when the week is exported again (no spec) | door sheets |
| 5 | T | tests | tests |
| 6 | wrap | the README for the coordinators | — |

## Concerns

- **Overlap with the facility maintenance planner** (shutdownboard) is avoided: that card plans plant outages and
  isolations, this one rooms and people.
- **Time zones:** fixtures use Europe/London with one UTC event and a week after the October change; nothing else.
- **Race check** runs two processes from a shell; a product without a lock fails it nondeterministically, which is
  the point; a product with a lock passes every time.
- **Persona** is technical (sysadmin who writes Go); the conservatory, groups and people are fictional.
