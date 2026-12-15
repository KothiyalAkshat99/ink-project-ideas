# ranked-shared-rehearsal-space-broker rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_kinds | s1 | Turn 2 (B?): digital and stage pianos are kind keyboard, not piano (comment in rooms.toml). | s1.piano_quiet |
| R_needs | s1 | Turn 4: several needs at once list only the rooms that have all of them. | s1.two_needs |
| R_smallest | s2 | Turn 3 (M): smallest room that fits, then lowest id (BOOKING_RULES.md rule 4). | s2.allocations |
| R_utc | s2 | Turn 2 (B?): one event is in UTC (ends in Z); 13:00Z is 14:00 in October. | s2.utc_event |
| R_reset | s3 | Turn 1: the next booking needs the room's reset minutes after the previous one (hall 45). | s3.validate |
| R_wall | s3 | Turn 3: a loud booking may not overlap any booking in a room sharing its wall. | s3.validate, s3.wall |
| R_status | s4 | Turn 1: TENTATIVE = hold (blocks, counted apart), CANCELLED blocks nothing. | s4.capacity |
| R_confirm | s4 | Turn 3: confirm a hold by its id; the event is written back as CONFIRMED. | s4.confirm |
| R_both | s5 | Turn 1: a swap must keep every rule for both bookings (equipment from group_needs.csv, capacity, reset, walls). | s5.brass_swaps |
| R_why | s5 | Turn 3: when no swap exists, say why instead of printing nothing. | s5.no_swap_explained |
| R_order | s6 | Turn 3: each freed slot goes to the first waiting request (file order) that fits inside it. | s6.reoffers |
| R_step_free | s7 | Turn 1: during the notice, groups flagged step-free only get floor-0 rooms; moves follow the normal allocation rule. | s7.moves |
| R_journal | s8 | Turn 1: claims go through an append-only journal with a lock; the second claim fails with a message naming the holder. | s8.race |
| R_reset_edge | s9 | Turn 2 (B?): a booking ending just before the tuning, or starting inside the reset after it, is affected too. | s9.affected |
| R_confirmed_only | s10 | Turn 1: only confirmed bookings go into the per-room calendars; holds and cancellations stay out. | s10.export |

Specs per session: s1 4, s2 3, s3 4, s4 3, s5 3, s6 2, s7 2, s8 3, s9 2, s10 3
