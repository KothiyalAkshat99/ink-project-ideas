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
| 1 | **Rooms file** (add) | `roomswap rooms --needs piano --quiet` lists the matches from rooms.toml | piano+quiet == R2, R4 (digital piano is keyboard); drum kit; two needs | rooms/rooms.toml, rooms/BOOKING_RULES.md | start, B?, Q, add, T, wrap | BurntSushi/toml v1.4.0 vendored |
| 2 | **Allocate requests** (add) | pick a free room that fits for each request in the week's export | allocations == truth; the 13:00Z masterclass blocks Room 2 at 14:00; nothing fits → empty | exports/week41.ics, requests/requests_week41.csv | start, B?, M, Q, T, wrap | none new |
| 3 | **Reset buffers and shared walls** (add, **X1**) | validate the week and list every clash with its reason | clashes == truth (overlap, 2 × reset, shared_wall); unseen week; allocations unchanged | exports/week42.ics | start, X, B?, Q, T, wrap | none new |
| 4 | **Holds** (support, **X2**) | TENTATIVE holds counted apart; confirm a hold | capacity == truth; cancelled ignored; confirmed status written | exports/week43.ics | start, X, B?, add, T, wrap | none new |
| 5 | **Swap proposal** (add) | brass and the big band both want the hall: find swaps or say why not | feasible partners == truth; none for the quartet, explained | exports/week43_thursday.ics, rooms/group_needs.csv | start, B?, M, Q, T, wrap | none new |
| 6 | **Cancellations** (add) | free cancelled slots and re-offer them to the waitlist in order | re-offers == truth; week after the clock change has no false clashes | exports/week44.ics, exports/week44_cancel.ics, requests/waitlist.csv | start, B?, M, Q, T, wrap | none new |
| 7 | **Access** (add) | lift out: step-free groups only on the ground floor | moves == truth (some to R4, some impossible); re-offers unchanged | notices/access-notice.toml, requests/access_needs.csv | start, B?, M, Q, T, wrap | none new |
| 8 | **Two coordinators** (reliability, **X3**) | both got Room 4: claims through a journal so the second fails cleanly | race exit codes "0 n"; second claim fails with a message; validation unchanged | none new | start, X, B?, L, T, wrap | bbolt v1.3.11 vendored |
| 9 | **Maintenance window diff** (add) | which bookings the new piano-tuning windows affect | affected == truth (reset edges); identical exports → nothing | exports/week45_v1.ics, exports/week45_v2.ics | start, B?, M, Q, T, wrap | none new |
| 10 | **Room plan export** (add) | confirmed week as .ics per room plus README for coordinators | per-room UIDs == truth (no holds or cancellations); capacity unchanged; tests | none new | start, B?, Q, T, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Rooms file (add)
**Turn-1 intent:** wants a Go CLI `roomswap` for the coordinators' box. First: here is `rooms/rooms.toml` with the six
practice rooms; `roomswap rooms --needs piano --quiet` should list the matches. The toml module is vendored.

**Deps before this session:** github.com/BurntSushi/toml v1.4.0 (vendored).

**Hidden checks:** piano + quiet == R2, R4 (rule: digital/stage pianos are keyboards); drum-kit rooms; two needs at
once. `go test` passes.

**Stretch:** `--floor 0` filter [only ground-floor rooms].

**Fixtures:** rooms/rooms.toml, rooms/BOOKING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | TOML, matching |
| 2 | B? (fallback Q) | Room 6's digital piano is offered | kinds |
| 3 | Q | why TOML and not CSV (explain only) | — |
| 4 | add | several needs at once | matching |
| 5 | T | table tests | tests |
| 6 | wrap | README | — |

### S2 — Allocate requests (add)
**Turn-1 intent:** this week's RBS export (`exports/week41.ics`) and the requests (`requests/requests_week41.csv`): for
each request pick a room that is free and fits (smallest that fits, then lowest id).

**Deps before this session:** none new.

**Hidden checks:** allocations == truth; (rule) the masterclass logged as 13:00Z blocks Room 2 at 14:00 local; (rule)
smallest room; a request nothing fits stays empty.

**Fixtures:** exports/week41.ics, requests/requests_week41.csv.

### S3 — Reset buffers and shared walls (add, X1)
**Turn-1 intent:** back-to-back bookings ignore reset time and noisy neighbours; validate `exports/week42.ics` and
list every clash with the reason (rules 1-2 in `BOOKING_RULES.md`).

**Deps before this session:** none new.

**Hidden checks:** (rule) clashes == truth; (rule) the percussion/harp wall clash; an unseen check-time week; s2
allocations unchanged.

**Fixtures:** exports/week42.ics; check-time `check_inputs/week46_check.ics`.

### S4 — Holds (support, X2)
**Turn-1 intent:** coordinators put provisional holds in as TENTATIVE events; report held and confirmed minutes per
room separately and let him confirm a hold.

**Deps before this session:** none new.

**Hidden checks:** (rule) capacity == truth (cancelled ignored); confirming w43-0005 writes STATUS:CONFIRMED;
validation unchanged.

**Fixtures:** exports/week43.ics.

### S5 — Swap proposal (add)
**Turn-1 intent:** on Thursday the brass ensemble sits in Room 2 but wants the hall, which the big band has. Find
swaps that keep every rule for both groups (needs in `rooms/group_needs.csv`), or say why there is none.

**Deps before this session:** none new.

**Hidden checks:** (rule) brass partners == truth; (rule) the quartet has none and the tool says so.

**Fixtures:** exports/week43_thursday.ics, rooms/group_needs.csv.

### S6 — Cancellations (add)
**Turn-1 intent:** when a rehearsal is cancelled (`exports/week44_cancel.ics`), free the slot and re-offer it to the
waiting list (`requests/waitlist.csv`) in order.

**Deps before this session:** none new.

**Hidden checks:** (rule) re-offers == truth (first request that fits inside the slot); the week after the clocks
change validates clean.

**Fixtures:** exports/week44.ics, exports/week44_cancel.ics, requests/waitlist.csv.

### S7 — Access (add)
**Turn-1 intent:** the lift to floor 2 is out this week (`notices/access-notice.toml`); groups flagged as needing
step-free access (`requests/access_needs.csv`) must only get ground-floor rooms.

**Deps before this session:** none new.

**Hidden checks:** (rule) moves == truth (allocation rule; impossible moves left empty); re-offers unchanged.

**Fixtures:** notices/access-notice.toml, requests/access_needs.csv.

### S8 — Two coordinators (reliability, X3)
**Turn-1 intent:** two coordinators ran roomswap at once and both got Room 4; make claims go through a journal so the
second claim fails cleanly. bbolt is now vendored.

**Deps before this session:** go.etcd.io/bbolt v1.3.11 (vendored).

**Hidden checks:** (rule) two concurrent claims → exit codes 0 and non-zero; a repeated claim fails with a message;
validation unchanged.

**Fixtures:** none new.

### S9 — Maintenance window diff (add)
**Turn-1 intent:** facilities added piano-tuning windows; show which groups' bookings are affected between the two
exports.

**Deps before this session:** none new.

**Hidden checks:** (rule) affected == truth including reset edges; comparing a file with itself reports nothing.

**Fixtures:** exports/week45_v1.ics, exports/week45_v2.ics.

### S10 — Room plan export (add)
**Turn-1 intent:** export the confirmed week as one .ics per room for the porters plus a CSV of unresolved requests,
and write the README for the coordinators.

**Deps before this session:** none new.

**Hidden checks:** (rule) per-room UIDs == truth (confirmed only); capacity unchanged; tests pass.

**Fixtures:** none new.

## Concerns

- **Overlap with the facility maintenance planner** (shutdownboard) is avoided: that card plans plant outages and
  isolations, this one rooms and people.
- **Time zones:** fixtures use Europe/London with one UTC event and a week after the October change; nothing else.
- **Race check** runs two processes from a shell; a product without a lock fails it nondeterministically, which is
  the point; a product with a lock passes every time.
- **Persona** is technical (sysadmin who writes Go); the conservatory, groups and people are fictional.
