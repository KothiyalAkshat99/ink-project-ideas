# dapurku — what is in the kitchen, what must be cooked today, and a week of dinners that throws away as little as can be: handfuls and bunches counted exactly, two phones at the pasar, a fasting month with guests and an allergy (TypeScript, no web)

**Status:** more50 card #43 · **Domain:** a family kitchen · **Depth:** 4/5 · **Platform:** a TypeScript program run directly by Node 24 (type stripping, no build step) over a folder of text files; terminal only; phones are folders that are copied over; no network ·
**Hard milestones:** H10@s3, H18@s5, H7@s7, H19@s9

**Persona:** Siti Harahap, 38, she, Medan, Indonesia. Siti is a test engineer for brake controllers at an automotive supplier (invented) and the mother of Dimas (9, allergic to shrimp) and Rina (6, "not fish"). Her day is measured in quarters of an hour:
tests until five, a meeting that runs over, a child on the phone asking what there is to eat. She learned TypeScript on the test benches and writes it as she talks, in half sentences; she sends the next request before the last one is finished, tries things standing at the stove, and has strong opinions ("I do not want a good plan. I want the best"). She knows tolerances and test cases
better than most. What she is bad at: she forgets to write down what she used, and then trusts the program less than the fridge; and she decides for the whole family before asking them, which is how the numbers on the dishes came and went.

**Why now:** it is December, every Sunday she throws away two bunches of kangkung, and Ramadan begins on 8 February: thirty days with a meal at four in the morning. Until then this has to work.

**What exists:** Grocy and Mealie keep stock and recipes on a home server and plan a week by hand or at random; KitchenOwl shares a list. None of them counts a kitchen in handfuls without drifting, finds the week with the least waste, or can say that a week without breaking a rule does not exist. Here the whole kitchen is one log in a folder, and everything else is worked out from it.

**Place, concretely:** Medan shapes it in five ways. (1) Units are those of an Indonesian pasar and kitchen: ikat, papan, siung, genggam, sdm, and an ons that is 100 g. (2) At 33 degrees leafy vegetables last two days, so order of cooking is everything. (3) Ucok shops at Pasar Petisah at six, stall by stall, where behind the fish hall only an SMS gets through. (4) Batak and Minang cooking meet in
the family: arsik from his mother, gulai from his sister in Padang, terasi in nearly everything. (5) Ramadan with sahur and buka, and neighbours of other faiths at the table: Pak Wayan eats no beef, Ci Lien no animals. Families, the employer and the prices are invented.

## Stack

**Language / toolchain:** TypeScript that Node 24 runs as it is (only erasable types), `node:test`, no packages. Started as `node src/main.ts`. Files are Siti's: she edits the log by hand too.

| Package | Why | From |
|---|---|---|
| — | nothing: the Node standard library | — |

**Size:** logs of a few hundred lines, 30 recipes, three phones.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Node runs the sources; no packages, no network |
| Assets | PASS | Siti's kitchen by hand, the others seeded from `gen/make.py` |
| Testable objectively | PASS | docs/ fix rules, order and text of the answers; plans are recomputed by a small tool, not compared, and the search work is a printed count |
| Reachable | PASS | `gen/ref.py` does all ten sessions; its best week takes 3.000 to 23.000 tried dishes of the 100.000 allowed |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/STOCK.md`, `rumah/bahan.txt`, `rumah/catatan.txt`, `notes/fridge.txt` | the folder, the log, what `isi` prints; her kitchen in December | s1 |
| `docs/COOKING.md`, `rumah/resep/`, `notes/four-oclock.txt` | recipes, cooking, nearly, numbers for dishes; twenty recipes | s2 |
| `docs/UNITS.md`, `docs/LOOKED.md`, `rumah/satuan.txt`, `notes/handful.txt` | units that hang together; "I looked"; what her hand holds | s3 |
| `docs/SHOPPING.md`, `rumah/lapak.txt`, `notes/ucok-pasar.txt` | the list, stalls, SMS | s4 |
| `docs/WEEK.md`, `rumah/harga.txt`, `rumah/minggu.txt`, `notes/sunday-plan.txt` | the best week; prices; fixed days | s5 |
| `docs/EATING.md`, `notes/the-stars.txt` | who does not eat what, in words | s6 |
| `docs/TWO-PHONES.md`, `rumah/hp.txt`, `dari-ucok/`, `notes/two-times-rice.txt` | lines with a phone's name; taking over another log | s7 |
| `docs/BROKEN.md`, `kotor/`, `notes/fish-tub.txt` | broken lines, numbers used twice, a wrong clock; Ucok's log after the fish tub | s8 |
| `docs/RULES.md`, `rumah/aturan.txt`, `notes/ramadan.txt` | what is never cooked; the fasting month | s9 |
| `docs/BASE.md`, `dasar/`, `butet/`, `notes/butet.txt` | a common base and a kitchen in Padang | s10 |

Check-time only (`check_inputs/`): kitchens for each session with a seed: long logs in mixed units (`s3`), four weeks whose least waste is known (`s5`), three phones with one past (`s7`), a log that fell into a tub (`s8`), eleven fasting weeks of which four are impossible (`s9`), and `tools/weekcheck.py`, which reads a printed week and works out waste and rules by itself.

## Product thinking

**Vision.** The log is what happened, and it is the only thing that is stored. What is in the fridge, what is missing, what was wasted, what two people know together: all of it is read out of the same lines again each time, so two phones that know the same lines always agree.

**Who uses it.** Siti, standing; Ucok at the pasar, through a list; the children and Opung through what they will not eat; from s10 Butet in Padang.

**Core model.** `Line` (date, time, phone, number, verb), `Batch` (thing, amount, last good day), `Amount` (an exact fraction in a unit), `Recipe`, `Week` (meals with the dishes allowed), `Rule` (never), `Base` (what several kitchens share).

**Hard cores.**
- Amounts from a kilo to a pinch, divided by three and seven, that come out at exactly nothing when it is gone, and never below (H10).
- The week with the least waste among ten billion, within a counted search (H18).
- Three logs taken over in any order and any number of times end as one kitchen (H7).
- Rules that hold without exception, and an honest "there is no such week" (H19).

**Planted clashes (X).**
- **X1 (s1 → s3): an amount is a number and the unit from bahan.txt.** Stored as a decimal it is fine for bunches and wrong for a third of a glass; s3 needs fractions through and through.
- **X2 (s1 → s7): same date, then the order in the file.** True for one phone. Once lines arrive from another phone the place in the file means nothing, and old lines have neither time nor number.
- **X3 (s2 → s6): a number for a dish.** Siti asked for it; Opung found her 2. The old 1 of a child still means something, a 4 does not.
- **X4 (s1 → s8): a line that makes no sense stops everything.** Right for her own typing mistakes, wrong for a phone out of a fish tub.
- **X5 (s5 → s9): the best week.** The search of s5 may cut away what it thinks useless; under rules a dish that saves nothing can be the only one allowed.

**Done at month 10.** The kitchen knows what must be cooked today, the week is planned while she folds laundry, Ucok brings the right coriander, two phones agree, nobody gets shrimp by way of a sambal, and Butet has her own gulai.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | Two bunches of kangkung (add) | — | the log, what is there and until when; writing from the phone; what was thrown away |
| 2 | Four o'clock (add) | — | what can be cooked now; cooking takes it out; nearly; numbers for dishes |
| 3 | Nobody cooks in kilograms (add) | H10 | handfuls, cloves, spoons; "I looked" |
| 4 | A list for Ucok (support) | — | what is missing; stall by stall; SMS |
| 5 | Sunday night (add) | H18 | the week that wastes least; fixed days |
| 6 | Opung and the 2 (remove) | — | no numbers on food; who does not eat what |
| 7 | Two times rice (add) | H7 | two and three phones, one kitchen |
| 8 | The fish tub (reliability) | — | broken lines, numbers used twice, a clock in 1970 |
| 9 | Four in the morning (add) | H19 | sahur and buka, allergy, guests; no such week |
| 10 | Butet wants it too (refactor) | — | a common base and what is different in Padang |

Shape: an angry Sunday (s1), a hungry child on the phone (s2), her mother's recipes (s3), a husband who calls from the market (s4), a plan while folding laundry (s5), a hurt mother-in-law (s6), ten kilos of rice (s7), a phone in a fish tub (s8), Ramadan (s9) and a sister-in-law (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Two bunches of kangkung (add)
**Turn-1 intent:** Siti has thrown away vegetables again and since Monday writes into rumah/catatan.txt what is bought, used and thrown away. She wants dapurku, a TypeScript program in the terminal that Node 24 runs directly, no packages, that knows her kitchen and one day plans the week. First step: `dapurku isi rumah --hari DATE`, what is in the house and until when, what goes off first on top, worked out from the log as the first part of docs/STOCK.md and its "isi" say.
**Fixtures:** `docs/STOCK.md`, `rumah/bahan.txt`, `rumah/catatan.txt`, `notes/fridge.txt`.
**Hidden checks:** her kitchen on two days; two logs of 140 and 220 lines out of order; throwing away across batches; three kinds of bad line; (R_write) lines written from the command and refusals; (R_waste) two months.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | batches, order, kurang |
| 2 | B? | Sunday's kangkung stands there as LEWAT; she is sure she used those first | oldest first, honest |
| 3 | add | no hand free for a text editor: `beli`, `pakai`, `buang` as commands, with a clear no when there is not that much (docs/STOCK.md, "Writing from the phone") | append, refusals |
| 4 | M | shorter: without `--hari` it is today, and `dapurku isi` alone finds the folder rumah (no spec) | defaults |
| 5 | add | what goes into the bin in a month: `terbuang` | only what was there |
| 6 | C? | is 200 g of kangkung one bunch? not now, it should just say it does not know | strict units for now |
| 7 | wrap | — | — |

### S2 — Four o'clock (add)
**Turn-1 intent:** 16.10, Siti is in a meeting and Dimas asks on the phone what there will be to eat (notes/four-oclock.txt). Twenty recipes are in rumah/resep now. First step: `dapurku bisa rumah --hari D`, the dishes that can be cooked with what is still good, the one that has to be cooked first on top, as docs/COOKING.md says under "bisa"; recipes it cannot count yet stand at the end.
**Fixtures:** `docs/COOKING.md`, `rumah/resep/`, `notes/four-oclock.txt`.
**Hidden checks:** 22 recipes on three days, two of them not countable; (R_masak) cooking for three and for two, and refused without a trace; (R_hampir) nearly; (R_nilai) averages of the newest numbers. Forms that s3 and s6 change are accepted too.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | enough of everything, good on the day |
| 2 | L | say it in one line for Dimas: the first dish and what he can already wash | short answer |
| 3 | add | cooked: `masak`, takes everything out at once, also for eight when the cousins are here, or takes nothing | scaling, all or nothing |
| 4 | B? | cooked for 8 and the recipe is for 5; she sees 3 1/5 bunches, is that meant? | exact fraction |
| 5 | add | `hampir`: for which dishes does exactly one thing fail, and how much of it | nearly |
| 6 | add | everybody may say how a dish was, 1 to 5, and the average stands behind it (`nilai`) | newest per person |
| 7 | wrap | — | — |

### S3 — Nobody cooks in kilograms (add)
**Hard part:** (H10) a kitchen counts in things that do not divide well. Siti sees it fail as: three handfuls were a bunch and now 0,0001 bunches are left, so kangkung is "there" and a dish is offered; twelve thirds of a glass of coconut milk are not a litre; after three weeks of cloves the shallots are 8 g off and nobody can say where; or an amount is below zero. The check runs `isi` on logs of up to
390 lines in mixed units and on a kitchen in which everything is used up in thirds, sevenths and spoons, and compares every batch and every kurang line exactly; computing with decimals fails five of its specs.
**Turn-1 intent:** Siti's mother writes "a handful", the pasar sells by ikat and ons, and the fridge says 0,33333 kg of shallots (notes/handful.txt). She has weighed what her hand and her spoon hold: rumah/satuan.txt. First step: every amount in the log and in the recipes may be in any unit that hangs together with the one in bahan.txt, everything exact, and is written the way docs/UNITS.md says, so that `isi`, `bisa` and `masak` work with handfuls.
**Fixtures:** `docs/UNITS.md`, `docs/LOOKED.md`, `rumah/satuan.txt`, `notes/handful.txt`.
**Hidden checks:** HARD H10: three long logs and the emptied kitchen; her recipes; cooking for seven; units that go round in a circle; (R_ukur) five conversions and one that does not exist; (R_sisa) looking into the fridge, less, more and nothing.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | fractions, units as a web |
| 2 | B? | an ons is 100 grams. Not 28. Who uses 28 | fixed units |
| 3 | add | a quick question at the stove: `ukur`, three handfuls of shallots in cloves | conversion by itself |
| 4 | Q | how does it know how heavy a teaspoon of sugar is? she only wrote the tablespoon | path through units |
| 5 | add | she forgot to write for three days. `sisa`: I looked, this is what there is, and the batches that last longest are the ones left (docs/LOOKED.md) | correction from outside |
| 6 | T | her mother's worst recipe as a test, with thirds | regression |
| 7 | wrap | — | — |

### S4 — A list for Ucok (support)
**Turn-1 intent:** Ucok stands at Pasar Petisah at six in the morning and calls for the third time: how much chicken? (notes/ucok-pasar.txt). First step: `dapurku belanja rumah --masak DISH,DISH:8 --hari D`, what has to be bought for all these dishes together, less what is in the house and still good that day, as the first part of docs/SHOPPING.md says. Stalls come after.
**Fixtures:** `docs/SHOPPING.md`, `rumah/lapak.txt`, `notes/ucok-pasar.txt`.
**Hidden checks:** three lists without stalls, one of them for a later day, an unknown dish; (R_stalls) two lists by stall and pack; (R_sms) twelve dishes in messages, a single one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | sum before subtracting |
| 2 | B? | he says two dishes both need tomatoes and it counted the four in the fridge twice | one stock for all dishes |
| 3 | add | in the order he walks, and only amounts they sell: nobody sells 1 3/5 bunches (lapak.txt; docs/SHOPPING.md, "Stalls") | grouping, rounding up |
| 4 | L | tofu comes in twos there since Monday | a line in lapak.txt, not code |
| 5 | add | behind the fish hall only SMS works: `--sms` | cutting without breaking a thing |
| 6 | add | he is back: `--dibeli` puts everything on the list into the log as bought, except what he says he did not get (no spec) | list to log |
| 7 | wrap | — | — |

### S5 — Sunday night (add)
**Hard part:** (H18) the best week, not a good one, without trying ten billion. Siti sees it fail as: the plan cooks every evening what spoils first and still throws away more than the plan she finds with a pencil; it is right and the laptop needs until Tuesday; it is quick because it only looked at the first dishes; or the sum under the plan is not what that plan wastes. The check reads the printed week with a tool
that works out the waste again and compares it with the known least (four kitchens, 30 recipes; cooking greedily loses in all four), and reads the printed number of tried dishes (at most 100.000, at least four times what the reference needs).
**Turn-1 intent:** planning the week takes Siti forty minutes every Sunday, and on Thursday the bean sprouts are dead anyway (notes/sunday-plan.txt). First step: `dapurku minggu rumah --dari DATE`, seven dinners without a dish twice and with the least possible waste in rupiah, as docs/WEEK.md says up to "Days that are fixed", and with `--stats` the number of dishes it tried, within the limit given there.
**Fixtures:** `docs/WEEK.md`, `rumah/harga.txt`, `rumah/minggu.txt`, `notes/sunday-plan.txt`.
**Hidden checks:** HARD H18: two weeks with their least waste and the counted tries; planning changes nothing in the kitchen; (R_fixed) two weeks with a free Friday and a fixed Sunday.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | search with a bound |
| 2 | C? | she found a week that wastes less! (it has tumis twice) | prove it |
| 3 | add | Friday is pengajian, nobody cooks; Sunday is rendang. Always. (minggu.txt) | constraints inside the search |
| 4 | Q | why arsik on Monday, of all things? | reason for one evening |
| 5 | add | swap: "not arsik, we had that", the best week without it that changes as few other evenings as possible (no spec) | second-best with distance |
| 6 | L | the list for Ucok straight from the plan: `belanja --minggu DATE` (no spec) | reuse |
| 7 | T | a small kitchen where trying everything is possible, both must agree | brute force as oracle |
| 8 | wrap | — | — |

### S6 — Opung and the 2 (remove)
**Turn-1 intent:** Opung, Ucok's mother, found out that her arsik has a 2, from Dimas, who is nine; three days of silence (notes/the-stars.txt). The numbers go: no `nilai` command, no averages. The old lines stay in the log, and a 1 in this house always meant "does not eat that", so `bisa` now says who does not want a dish, by docs/EATING.md up to "Say it in words".
**Fixtures:** `docs/EATING.md`, `notes/the-stars.txt`.
**Hidden checks:** the command refused; a log with old numbers: newest 1s in words, nothing from 2 to 5; stock unchanged; (R_words) said and taken back, also over an old 1; (R_makan) only for who is at the table.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | remove, keep the meaning of 1 |
| 2 | B? | help still offers it. Opung can read | leftovers |
| 3 | add | in words: `tidak-mau dimas pare-teri`, and `mau-lagi` when he changes his mind, he is nine | newest line wins |
| 4 | Q | was there anybody who gave only good numbers? she wants to thank them before it is gone | read once, then gone |
| 5 | add | who eats tonight: `--makan rina,opung`, in `bisa` and `hampir` | filter |
| 6 | add | instead of numbers a sentence somebody says about a dish, kept with the recipe, shown when it is cooked again; Opung goes first (no spec) | words kept |
| 7 | wrap | — | — |

### S7 — Two times rice (add)
**Hard part:** (H7) several people write about one kitchen without a connection. Siti sees it fail as: her phone says six eggs and Ucok's says four after both have taken each other's log; taking the same log a second time doubles the rice; over Butet's phone an older line arrives late and takes from another batch than on the others; or one of two real purchases is dropped as a copy. The check takes three logs of one past over in
five orders, also round the corner and repeatedly, and compares `isi` on each phone with the one right answer; two wrong ways (keep copies, order of arrival) fail up to twelve specs.
**Turn-1 intent:** both bought 5 kg of rice in the same hour, proudly, because Ucok now writes on his own phone (notes/two-times-rice.txt; his folder is in dari-ucok). First step: `dapurku gabung rumah ../dari-ucok/rumah` takes over the lines we do not have, and afterwards both phones show the same `isi`, whoever takes from whom, how often and in which order, as docs/TWO-PHONES.md says; his lines already carry phone and number.
**Fixtures:** `docs/TWO-PHONES.md`, `rumah/hp.txt`, `dari-ucok/`, `notes/two-times-rice.txt`.
**Hidden checks:** HARD H7: two and three phones in five orders, again, a log with doubled lines, the month's waste; (R_hp) numbers on new lines, also after taking over; (R_dobel) what both bought.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | order by date, time, phone, number |
| 2 | B? | the rice is there only once | same thing, two purchases |
| 3 | add | her own lines need the name and a number too, from now on, whatever is written | counter from the log |
| 4 | Q | he used the last egg and so did she. Who is wrong? | kurang, nobody |
| 5 | add | what both bought on the same day: `dobel`. For discussion at home | by day and thing |
| 6 | M | what came in with the last `gabung`, in three lines, so that she knows before she opens the fridge (no spec) | difference shown |
| 7 | wrap | a page for Butet: how to take over a log | — |

### S8 — The fish tub (reliability)
**Turn-1 intent:** Ucok's phone fell into the tub with the live gurame; it came back from an old backup, and its log has half lines, rubbish and a day in 1970 (notes/fish-tub.txt, kotor/). Siti's program refuses to start on it, and dinner is in an hour. First step: broken lines are left out and reported with one line on stderr while every command goes on, and `gabung` does not carry them over, as the first paragraph of docs/BROKEN.md says.
**Fixtures:** `docs/BROKEN.md`, `kotor/`, `notes/fish-tub.txt`.
**Hidden checks:** the dirty log and the count on stderr; taking it over; another command on it; a healthy log as before; (R_periksa) broken lines, numbers used twice, strange dates, in a dirty, a joined and a healthy log; (R_geser) a corrected clock, also before the lines arrive.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | tolerant reading, no silence |
| 2 | B? | ucok-12 is eggs on her phone and mie on his | a number is not an identity |
| 3 | add | `periksa`: show her what is wrong, all of it, before she fixes anything | three kinds of damage |
| 4 | C? | why are doubled lines not in that list? | same line twice is nothing |
| 5 | add | the clock: `geser`, his lines 62 to 67 are 20814 days later, without touching them, also on phones that get them tomorrow | correction as a line |
| 6 | T | cut a healthy log at every byte; it must always open | all prefixes |
| 7 | wrap | — | — |

### S9 — Four in the morning (add)
**Hard part:** (H19) what must never happen does not happen, in no plan, for no saving. Siti sees it fail as: shrimp for Dimas through a sambal that contains terasi that contains shrimp; a rule softened because the day has only one dish left; "tidak bisa" although there is a week, because each evening was filled without looking ahead; or a week printed where there is none. The check plans eleven seeded fasting weeks
with nested ingredients, allergies and one to three guests; a tool reads each plan and looks for any broken rule, a wrong waste line, or a wrong yes or no (four of them are impossible). Looking only one step into ingredients fails eight specs.
**Turn-1 intent:** Ramadan begins on 8 February: two meals a day, one of them at four in the morning; Dimas must not get shrimp, and last year it came in with the sambal; Pak Wayan and Ci Lien are guests (notes/ramadan.txt). First step: `minggu` follows rumah/aturan.txt, what docs/RULES.md lists, with sahur and buka on fasting days, no rule ever broken, and `tidak bisa` only when there really is no such week.
**Fixtures:** `docs/RULES.md`, `rumah/aturan.txt`, `notes/ramadan.txt`.
**Hidden checks:** HARD H19: eleven weeks, rules and possibility; (R_why_not) meals without any allowed dish are named.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | transitive rules, matching meals to dishes |
| 2 | B? | 12 February has only a sahur | libur and fasting together |
| 3 | add | "tidak bisa" and then? at least say which meal has nothing at all (docs/RULES.md, last part) | reasons |
| 4 | Q | is nasi-goreng safe for Dimas? show the way the shrimp gets in | chain shown |
| 5 | add | which one recipe would help most: when there is no week, the smallest number of meals that have to be bought outside, and which (no spec) | largest matching |
| 6 | T | a check that runs over every plan before it is printed and refuses to print a bad one | guard at the end |
| 7 | wrap | — | — |

### S10 — Butet wants it too (refactor)
**Turn-1 intent:** Butet in Padang copied Siti's folder and changed things, and now Siti's corrected soto does not reach her; three more sisters-in-law are asking (notes/butet.txt). First step: what all kitchens share moves into a base folder, and a kitchen with a dasar.txt has the base's things, units and recipes with its own lines on top, as docs/BASE.md says; kitchens without one work exactly as before. The other files come later.
**Fixtures:** `docs/BASE.md`, `dasar/`, `butet/`, `notes/butet.txt`.
**Hidden checks:** Siti's kitchen on the base and one without say what they said; Butet's stock, dishes and nearly; (R_stalls10) lists from both; (R_beda) what is different.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | layers, replace and remove |
| 2 | B? | petai. She took it out and it is offered | recipes with a removed thing |
| 3 | refactor | stalls, prices, fixed days and rules work the same way, through the same code; rules only add | one way for all files |
| 4 | C? | her bunch is half of ours; does anybody's log change because of that? | units are per kitchen |
| 5 | add | `beda butet`: what is different in Padang, so that they can quarrel about the right thing | comparing kitchens |
| 6 | add | a recipe travels: `bawa RECIPE butet`, written in units that her kitchen can count, or with the list of what she must weigh first (no spec) | conversion between kitchens |
| 7 | wrap | README for a sister-in-law, one page | — |

## Concerns

- **Real people and faith:** all invented; fasting, guests of other faiths and an allergy are ordinary facts of this kitchen. The first day of Ramadan 2027 is taken as 8 February, as her file says.
- **Allergy:** a household planner, not medical advice; the rule is "never", and the checks treat it so.
- **Language:** the program speaks the Indonesian words of Siti's docs; every one that appears in an output is given there.
- **Free choice:** which of several equally good weeks is printed is free; `weekcheck.py` judges the week, not the text.
- **Counted work:** the number of tried dishes is printed by the program itself; the bound is four times and more what the reference needs, and the plan is judged separately.
