# hushmesh — notes between phones without any network, carried by whoever passes, the same evening on every phone, sealed for the group, and closed to the one who had to leave (Go, no web)

**Status:** more50 card #46 · **Domain:** mountain rescue, messages without a net · **Depth:** 4/5 · **Platform:** one Go binary, a phone is a folder, links are files; terminal, plain text; no radio, no internet ·
**Hard milestones:** H7@s3, H22@s5, H15@s7, H16@s9

**Persona:** Naseem Baloch, 25, they, Quetta, Pakistan. Naseem writes network code for a small provider (invented) that loses its masts every winter, and is with a volunteer rescue team that goes up when the Bolan and Ziarat roads close. They write like on a bad radio: five words, full stop. Safety first, always, also when it is slower. They know protocols well and distrust cleverness in cryptography ("if
you feel clever, stop"). Their weak spot is people: they build what would have helped last night, and notice only afterwards what it does to the one who was asleep; and they forget that not everybody reads English.

**Why now:** snow since Thursday, no signal above Kuchlak, two teams that knew everything and never at the same time.

**What exists:** Briar and Meshtastic are good and need a phone's radio or bought hardware; Signal needs a server; Secure Scuttlebutt (MIT) carries logs by any way but has no closed groups that lose a member. Nothing small enough to read in an evening carries sealed notes on a USB stick, gives everybody the same order in spite of wrong clocks, and still talks to last winter's program.

**Place, concretely:** Quetta shapes it in five ways. (1) Passes close and masts die for days, so messages travel with drivers and shepherds. (2) Meetings are two trucks at a crossing with two minutes. (3) People read Urdu, Pashto, Balochi and Hazaragi, some do not read; bytes and lines must hold that. (4) Word travels by cousins, so whoever carries must not read. (5) A hut at 2900 metres keeps its old phone until
March. Teams, people and events are invented; nothing here is advice for real rescues.

## Stack

**Language / toolchain:** Go 1.27, standard library (`crypto/ed25519`, `crypto/ecdh`, `crypto/hkdf`, `crypto/aes`, `crypto/cipher`, `compress/flate`), `go test`. One binary `hushmesh`.

| Package | Why | From |
|---|---|---|
| — | nothing: the Go standard library has every primitive that docs/WIRE.md names | — |

**Size:** a phone holds a few thousand messages; a stick is at most some megabytes.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | phones are folders, links are files |
| Assets | PASS | keys, sticks and evenings are made from a seed by a reference program |
| Testable objectively | PASS | the wire is fixed to the byte, so a second program (`onlooker.py`) can read what the product writes, with any key one gives it |
| Reachable | PASS | `gen/ref.py` does all ten sessions in pure Python |
| Cryptography | PASS | ordinary constructions only: signed envelopes, one random key per epoch, sealed to each member by X25519 + HKDF + AES-GCM; no ratchet, no invention; docs/WIRE.md says everything |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/START.md`, `docs/WIRE.md`, `notes/start.txt` | commands; keys, stick, envelope (and, for later, key letters) | s1 |
| `docs/GROUPS.md`, `cards/`, `notes/shepherd.txt` | closed groups; three cards | s2 |
| `docs/ORDER.md`, `evening/`, `notes/evening.txt` | one order for all; three phones of one evening with their keys | s3 |
| `docs/SMALL.md`, `winter.hm`, `notes/crossing.txt` | only what the other does not have; 200 old messages | s4 |
| `docs/OUT.md`, `notes/tariq.txt` | removing and adding | s5 |
| `docs/QUIET.md`, `notes/seen.txt` | nobody sees who has seen it | s6 |
| `docs/HOSTILE.md`, `strange/`, `notes/stick.txt` | what a phone refuses; two sticks that were not ours | s7 |
| `docs/TONGUES.md`, `urdu.txt`, `notes/words.txt` | phrases out of the code; Zarmina's Urdu | s8 |
| `docs/V2.md`, `haji/`, `notes/haji.txt` | places, version 2, old phones; Haji sahib's card and stick | s9 |
| `docs/HANDOVER.md`, `notes/helicopter.txt` | the sheet | s10 |

Check-time only (`check_inputs/`): keys of nine invented people, scenes (small scripts of phones that meet) and their sticks per session, `tools/hmwire.py` (the wire in plain Python) and `tools/onlooker.py`, which prints everything that somebody with a given key, or with none, can read from a pile of sticks.

## Product thinking

**Vision.** A message is a signed thing that anybody may carry and only the right people can open; a phone is the set of things it has; everything shown is worked out from that set, so the way it came does not matter.

**Who uses it.** Naseem and Zarmina in two teams, Gul in the gully, the shepherd who carries, Haji sahib with the old phone, Abdul Wali who drives, a doctor with gloves.

**Core model.** `Envelope` (bytes, signature, id), `Phone` (the set, in order of arrival), `Letter` (an epoch: key, roster, who went), `Group` (the founder's chain of letters), `Story` (messages in causal order), `Know` (what a phone has), `Stick`.

**Hard cores.**
- One history on every phone, whoever carried what in whichever order and whatever the clocks say (H7).
- Somebody is out and cannot read on, while others learn it late and still count (H22).
- Forged, cut, replayed and endless sticks that change nothing (H15).
- New things that an old program still reads, and a group that turns back when an old phone comes in (H16).

**Planted clashes (X).**
- **X1 (s1 → s3): sorted by time.** Natural for two phones, and wrong as soon as Gul's clock is 40 minutes behind.
- **X2 (s1 → s6): who has seen it.** Asked for in the first night; it becomes a list of who did not get up.
- **X3 (s1, s2 → s4, s7): carry everything, take everything.** What makes the relay work makes the stick too big and the phone easy to fill.
- **X4 (s2 → s5): whoever has the key is in.** A key cannot be taken back; only the next one can be withheld.
- **X5 (s4 → s9): smaller is better.** Packed messages are exactly those that Haji sahib's phone drops.

**Done at month 10.** Two teams tell the same evening, a meeting of two minutes is enough, Tariq carries what he cannot read, a stranger's stick is a line of numbers, the words are Urdu where they should be, the oldest phone in the hut sees where the gully is, and the doctor has one sheet.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | Notes that travel with people (add) | — | phones, sticks, signed open messages; who has seen; help |
| 2 | Only us (add) | — | groups with a sealed key, carriers who cannot read |
| 3 | One evening, three stories (add) | H7 | one order for all; corrections; needs and who goes |
| 4 | Two minutes at the crossing (optimise) | — | only what is missing; what goes first |
| 5 | Tariq (add) | H22 | removing, adding, late news |
| 6 | Gul (remove) | — | nobody sees who has seen it |
| 7 | A stick that was not ours (reliability) | H15 | what is refused, how much a stranger may fill |
| 8 | Abdul Wali reads Urdu (refactor) | — | phrases out of the code |
| 9 | The phone at 2900 metres (support) | H16 | places, version 2, old phones |
| 10 | One sheet (add) | — | the page for the doctor |

Shape: a closed road (s1), a shepherd's cousin (s2), three phones on a table (s3), a crossing (s4), a betrayal (s5), a good man who leaves (s6), an attack or a joke (s7), a driver (s8), an old man with an old phone (s9), sixty seconds of helicopter (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Notes that travel with people (add)
**Turn-1 intent:** Naseem is with a rescue team near Quetta where the masts die in the snow; they want hushmesh, a Go command line program with only the standard library, that lets notes travel between phones without a net, carried by whoever passes. First step: phones as folders and open messages, `start`, `say`, `carry`, `take`, `read` as the first part of docs/START.md says, with keys, stick and open envelopes exactly as in docs/WIRE.md.
**Fixtures:** `docs/START.md`, `docs/WIRE.md`, `notes/start.txt`.
**Hidden checks:** two phones; a relay with Urdu and Pashto; what is refused; a stick written by another program, and another program that reads this one's; (R_seen) who has read what (after s6: the refusal); (R_help) help and calm.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | signed envelopes, a set of things, relay |
| 2 | Q | can the driver change a note on the way? | what a signature does and does not |
| 3 | add | they need to know who has read "road closed" before the trucks leave: `seen` | receipts that travel |
| 4 | add | a call for help drowns between tea and diesel: `help` on top until somebody says calm | state from messages |
| 5 | B? | the same note from two drivers; is it there twice? | identity of things |
| 6 | M | `read --last 5`, the screen is small (no spec) | — |
| 7 | wrap | README, one page, for Zarmina | — |

### S2 — Only us (add)
**Turn-1 intent:** the shepherd carried the stick, and by evening his cousin had told all of Ziarat whose son is lost (notes/shepherd.txt). First step: groups: `card`, `found`, `--to`, `held`, as docs/GROUPS.md says up to the part about words, with the key letter of docs/WIRE.md, so that everybody carries everything and only members read it.
**Fixtures:** `docs/GROUPS.md`, `cards/`, `notes/shepherd.txt`.
**Hidden checks:** a group through a carrier; what the carrier holds; an onlooker with a member's key, and with the shepherd's; a group written by another program with a message under a false name, in two orders; the card; (R_words) the digits.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | key letter, sealed bodies, roster |
| 2 | Q | what can the cousin still see from outside? | metadata, honestly |
| 3 | add | a card came by a stranger: is that really Zarmina's? five groups of digits to read aloud | fingerprints |
| 4 | T | the bytes of docs/WIRE.md, each with a test that fails when one moves | format tests |
| 5 | add | a card as a square of blocks on the screen that a second phone's camera could read one day: at least draw the text of the card as a grid that a person can type over without mistakes, with a check digit per row (no spec) | text transfer by hand |
| 6 | wrap | — | — |

### S3 — One evening, three stories (add)
**Hard part:** (H7) messages that anybody carries in any order end as one and the same story everywhere, and an answer never stands above what it answers. Naseem sees it fail as: "thanks" stands above "I bring the rope", because Gul's clock is 40 minutes behind; Zarmina's phone shows another order than Gul's, because it got the sticks in another order; or everything after one lost note waits for
ever. The check gives two evenings of three and four phones, cut into sticks in three different orders with repeats, to three phones and compares what each shows; one evening has holes; one is played live with clocks that are wrong. Sorting by clock fails seven of these specs, sorting by arrival eight.
**Turn-1 intent:** at the hut three phones showed three evenings, and team B walked back for a rope that was there (notes/evening.txt, evening/). First step: one story for all, as the first part of docs/ORDER.md says: `after` in every new message, the order of `read`, the mark where something is missing.
**Fixtures:** `docs/ORDER.md`, `evening/`, `notes/evening.txt`.
**Hidden checks:** HARD H7: two evenings on three phones each, a live one, one with holes, old open messages; (R_fix) corrections, also a forged one; (R_needs) needs with two who go; an evening with everything.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | causal order, deterministic ties |
| 2 | B? | the top line of evening/ is from 17:34 and the third from 18:05, is that right? | explaining order |
| 3 | add | "road opne": `fix`, in the place of the old text, and only for one's own | edits in a story |
| 4 | add | who brings the rope: `need`, `go`, `needs`, also when two go without knowing | conflict made visible |
| 5 | Q | Gul's clock is wrong by a year. What happens? | limits of time |
| 6 | T | any order of sticks, any cut, a thousand times, one story | property test |
| 7 | wrap | — | — |

### S4 — Two minutes at the crossing (optimise)
**Turn-1 intent:** at the crossing the stick still held a megabyte of last winter and the trucks had to go before the call for help was through (notes/crossing.txt, winter.hm). First step: `know`, and `carry --for`, so that a stick has exactly what the other phone does not have, within the size of docs/SMALL.md; `--max` comes later.
**Fixtures:** `docs/SMALL.md`, `winter.hm`, `notes/crossing.txt`.
**Hidden checks:** two phones that know most of the same 330 things, both ways and once more; a new phone; a wrong file; (R_max) four sizes, and size together with what she has.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | set difference by id |
| 2 | Q | 20 bytes for each: what would less cost? | filters and false yes |
| 3 | add | the link breaks after 4000 bytes anyway: `--max`, and the important things first | priority under a size |
| 4 | optimise | `take` is slow on an old phone: where does the time go | measuring, checking once |
| 5 | add | one command for a meeting: `meet A B`, for two folders, both ways, says what went where (no spec) | both directions |
| 6 | reliability | the stick is pulled out in the middle: what is whole is taken | partial files |
| 7 | wrap | — | — |

### S5 — Tariq (add)
**Hard part:** (H22) who is removed reads nothing that is written with the new key, although others learn of it late and although he carries everything himself. Naseem sees it fail as: Tariq's phone says "you were removed" and the key is in it all the same; the new key is made from the old one; Gul, who does not know yet, writes with the old key and his note from the gully is thrown away; or Tariq
writes on and the others see him. The check plays the removal with products' phones, gives an onlooker Tariq's private key and every stick that was ever carried, and prints what he can read (exactly the old notes and Gul's late one); it does the same for a carrier and for a member, looks for repeated nonces, fresh keys and epoch keys, and compares what every phone shows. Writing with the old key fails five of these specs, handing out the same key four.
**Turn-1 intent:** Tariq sells positions to the TV people; he goes out today, while Gul sits in the east gully and will not hear of it before tomorrow (notes/tariq.txt). First step: `remove`, one removal in a group, as docs/OUT.md says: a new key letter, what Tariq sees, what the others see of Gul's late notes and of Tariq's.
**Fixtures:** `docs/OUT.md`, `notes/tariq.txt`.
**Hidden checks:** HARD H22: what Tariq can read, what the others see, what other programs read, who may remove; (R_twice) two removals with late notes from both sides; (R_add) Hina comes, and goes again.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | new epoch, late writers, removed writers |
| 2 | Q | what does Tariq still have, for ever? | honesty about old keys |
| 3 | B? | then Zarmina leaves too, and notes from the first removal have the wrong mark | chains of letters |
| 4 | add | Hina comes: new key, and nothing from before is missing for her | adding |
| 5 | T | an onlooker in the tests, with the key of everybody who is out | attacker's view |
| 6 | add | before a removal, a plain list on the screen: who will not hear of it at once (nobody saw anything from them for a day), and a question to say yes to (no spec) | consequences first |
| 7 | wrap | — | — |

### S6 — Gul (remove)
**Turn-1 intent:** Gul read "need 1 more for the gully" at 02:10 after 19 hours outside, slept, and at 06:00 everybody could see that he had seen it; he gave back his radio (notes/seen.txt). `seen` goes, and reading writes nothing any more, as docs/QUIET.md says; old phones keep sending these things and they are only carried.
**Fixtures:** `docs/QUIET.md`, `notes/seen.txt`.
**Hidden checks:** the command refused; nothing new on a stick after reading; old ones taken, carried, not shown, not counted.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removing a feature that still arrives |
| 2 | Q | does anything else say who was awake? | looking for the same leak elsewhere |
| 3 | add | a way to be sure without naming: "somebody has it", shown when any member of the group has the note, without who (decide how, or say why it cannot be done honestly) (no spec) | design with a limit |
| 4 | support | one line for the teams on what changed and why, without Gul's name | tone |
| 5 | add | quiet hours: between two times `read` shows only help, the rest in the morning, and the phone tells nobody (a file in the phone's folder) (no spec) | local setting |
| 6 | refactor | kinds of messages are one table and not four ifs | structure |
| 7 | wrap | — | — |

### S7 — A stick that was not ours (reliability)
**Hard part:** (H15) sticks made to do harm are taken without harm: forged, changed, replayed, cut, endless. Naseem sees it fail as: "ROAD OPEN" under Zarmina's name; a stranger's letter that makes him the founder; one bad envelope and the 30 good ones behind it are lost; a length of four billion that eats the memory; nine thousand notes and no room for the team. The check takes a stick with
23 wrong things of as many kinds, the same mixed among good ones with a lying length at the end, three letters by people who are not the founder and a second group of the same name, seven files of rubbish, eighteen megabytes of it within 256 MB, and 1,200 signed notes of 25 strangers; it compares the counts and what is shown. Believing signatures unchecked fails two specs, believing everything five.
**Turn-1 intent:** somebody put a stick on the truck that was not ours; the phone was dead for an hour and then said "ROAD OPEN" nine thousand times, and it was not (notes/stick.txt, strange/). First step: `take` refuses and counts what is wrong by the rules of docs/HOSTILE.md, and never stops, grows or believes; the limits for floods come after.
**Fixtures:** `docs/HOSTILE.md`, `strange/`, `notes/stick.txt`.
**Hidden checks:** HARD H15: 23 wrong things alone and mixed, false founders, rubbish, memory; (R_flood) strangers' limits, and sealed things whose key comes later.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | validation at the edge, bounded reading |
| 2 | Q | who could have made strange/, and what did they know? | reading an attack |
| 3 | reliability | strangers may fill only so much, and what waits sealed is checked when its key comes | quotas, late checks |
| 4 | T | every byte of a good stick changed once | mutation |
| 5 | add | `hushmesh strangers`: who wrote to us that nobody knows, how many, since when, and `forget` for one of them (no spec) | inspection and cleanup |
| 6 | L | refused things: one line each with a reason, when asked for | diagnostics |
| 7 | wrap | — | — |

### S8 — Abdul Wali reads Urdu (refactor)
**Turn-1 intent:** the best driver on the Loralai road reads Urdu and asked Naseem letter by letter what the English in brackets means; Zarmina has written urdu.txt, and the words are in forty places of the code (notes/words.txt). First step: all phrases come from one place and `words.txt` in the phone's folder replaces them, as the first part of docs/TONGUES.md says; without a file nothing changes.
**Fixtures:** `docs/TONGUES.md`, `urdu.txt`, `notes/words.txt`.
**Hidden checks:** an evening in English as before, and in Urdu; removals in Urdu; a file with only some phrases; (R_file) wrong files, and a file on the command line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one table of phrases, placeholders |
| 2 | B? | the line with an Urdu phrase and an English name jumps on the screen | direction of text, what a program can do |
| 3 | reliability | Zarmina's file had a typo and the phone sent the note anyway: name the line first, do nothing; and `--words` for trying | validate before acting |
| 4 | add | his mother knows the pictures: a picture of ASCII signs, at most five lines, for help, road closed, fuel and tea, chosen by a word in a file she can extend (no spec) | content by table |
| 5 | M | numbers in Urdu digits when the file says so, dates stay (no spec) | — |
| 6 | Q | which phrases still come from Go itself? | errors from below |
| 7 | wrap | — | — |

### S9 — The phone at 2900 metres (support)
**Hard part:** (H16) old and new programs in one group: what matters reaches the old one, and the new one uses the new way only where nobody is left behind. Naseem sees it fail as: the new field is only in the new place and Haji sahib reads "hut, 4 people" without where; new phones show the place twice; messages go out packed and his phone drops them silently; or he is added to a new group and it goes
on in version 2. The check reads the product's sticks with an onlooker that is as old as Haji's program and with a new one, plays a group with an old member, one with only new ones, one that an old phone joins, the group of last winter, and things from a version that does not exist yet. A program that always writes version 2 and one that leaves the place out of the text both fail.
**Turn-1 intent:** places with a note, because a gully has no name or four; and Haji sahib's phone has last winter's program until March and must still see where (notes/haji.txt, haji/). First step: `--place` on `say` and `help`, for groups in which somebody has an old card, so version 1 only, and unknown later versions carried on, as docs/V2.md says.
**Fixtures:** `docs/V2.md`, `haji/`, `notes/haji.txt`.
**Hidden checks:** HARD H16: an old program on the new sticks, new phones, last winter's group, the future, wrong places; (R_v2) a group of new phones, and Haji who comes in; (R_renew) his new phone, the newest places.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | compatible additions, forward carrying |
| 2 | Q | how does the program know what Haji's phone can? | capabilities in the roster |
| 3 | optimise | where all are new, pack it: version 2, and back to version 1 the moment an old phone is in | negotiated version |
| 4 | add | in March he gets a new phone: `renew`; and `places`, where everybody was last | change of a member |
| 5 | T | last winter's program, kept in the tests as a reader | old client as a fixture |
| 6 | add | how far and which way: for each place the distance in metres and one of eight directions from my own last one (no spec) | small geometry |
| 7 | wrap | — | — |

### S10 — One sheet (add)
**Turn-1 intent:** the helicopter stood sixty seconds, the doctor asked what they had, and she cannot use a phone with gloves; the truck has a receipt printer, 64 letters wide (notes/helicopter.txt). First step: `hushmesh sheet`, one page of who needs what and where, as docs/HANDOVER.md says, for one day and lines that fit.
**Fixtures:** `docs/HANDOVER.md`, `notes/helicopter.txt`.
**Hidden checks:** a whole day, one hour of it, an empty time and no group; (R_night) long lines in two scripts, a night over midnight.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a view from the story |
| 2 | L | the doctor reads only the top third | order of parts |
| 3 | B? | Urdu runs off the paper, and after midnight nobody knows which day 00:10 is | width in characters, dates |
| 4 | Q | may a sheet with positions lie in a helicopter? | who reads paper |
| 5 | add | who carried what: for one note the phones it can have come by, worked out from what each phone here holds; only for the team's own folders, for the talk after the rescue (no spec) | reasoning over sets |
| 6 | refactor | `read`, `needs`, `places` and `sheet` use one story and not four | one model |
| 7 | wrap | README: what it protects from, what it does not, in ten lines | honesty |

## Concerns

- **Cryptography:** only the standard library, only ordinary constructions, all bytes given. The card claims no forward secrecy and no hiding of who writes to whom, and the README in s10 says so. It is a project for learning and for an invented team, not a product for people in danger; Naseem says that too.
- **Real rescues:** no advice; the events are invented.
- **Interop by bytes:** `hmwire.py` is a second, independent implementation in slow plain Python for tests only.
- **Random bytes:** ids and nonces of live scenes differ between runs; nothing shown depends on them.
- **Later changes:** the `seen` spec of s1 accepts the refusal from s6 on, the `card` spec of s2 the new card from s9 on.
