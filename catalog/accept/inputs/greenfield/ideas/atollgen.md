# atollgen — a sea of islands for a role-playing table: rivers, peoples and a thousand years of reasons, any corner when somebody sails there (Go, command line, text maps)

**Status:** more50 card #15 (2026-12-16) · **Domain:** world generation, tabletop role-playing · **Depth:** 5/5 · **Platform:** one command-line program; maps, histories and campaigns are text files; no web, no window ·
**Hard milestones:** H5@s3, H13@s5, H18@s7, H3@s9

**Persona:** Kalea Nakamura, 37, she, Hilo. Back end developer for a company that schedules inter-island freight, and for fourteen years the one behind the screen on Friday nights. She tells stories, and her questions begin with "what if": what if they sail west, what if somebody asks who built the wall, what if they burn it down. In sessions she argues with a scene at the table and not with a requirement, gives numbers when a player would notice,
and improvises over gaps; that is also what she does with her own data, so things she said aloud are written down nowhere, and two years of campaign hang on a file she edits by hand.

**Why now:** Keolu's character has bought a ship. Everything prepared lies on one island.

**What exists and why this is something else:** Azgaar's Fantasy Map Generator (free, in the browser) draws beautiful maps of one world at once, and games like Dwarf Fortress simulate history inside a game. Neither gives one corner of an endless sea on its own, in plain files, with every ruin and border provable from events, nor lets a table change the world and then gets a better generator without losing what happened.

**Place, concretely:** (1) Hilo is the wet side of an island with a dry one: trade wind from the north-east, rain in front of the mountain, rivers short and steep (s2). (2) The world is islands with reefs, not continents (s1, s3, s9). (3) Names that only sound like ʻōlelo Hawaiʻi are an insult where the language is spoken next door; they come in and go out again (s5, s8).
(4) The wall map is for the games convention in town (s7). Kalea, Keolu, Uncle Kimo and the convention are invented.

## Stack

**Language / toolchain:** Go 1.27, standard library only, `go build`, `go test`; no modules from outside.

## Assets

Listed one by one in `assets/atollgen/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `names/` (s8) and `campaigns/keolu/` (s9). There is no prepared world: how islands look is the product's business. `check_inputs/tools/worldtool.py` reads the product's files and tests every rule of her pages: water, weather, borders, the events played again, quickest ways.
`gen/atoll.cpp` is an independent reference that keeps all the rules, used to try the checks.

## Product thinking

**Vision.** The world was always there. Asking for a corner only makes it visible, so it must not matter who asks first, from where, or how often; and every "why" has an answer that was true before the question.

**Who uses it.** Kalea during the week and, quickly, at the table; the players, who get only what they have seen; visitors in front of a wall.

**Core domain model.** `Seed`, `Cell` (height, water, flow, rain), `Island`, `People`, `Place`, `Event` with its cause, `Border` (a consequence), `Campaign` (what was seen, what was changed, which generation), `Atlas`, `Route`.

**Hard technical cores.**
- Rivers need a whole island, a box shows a part: the same cells from any box in any order, joined over every edge (H5).
- A history whose replay gives exactly the towns, ruins and borders of today (H13).
- Thirty-three million cells reduced without ever holding them (H18).
- A new generator in an old campaign: known islands stay whole, unknown ones are new, and nothing breaks between them (H3).

**Planted clashes (X).**
- **X1 (s1 → s3): one picture.** The first island is calculated at once, edges and all. Water has to know its whole way; a box does not.
- **X2 (s5 → s8): names.** Syllables that sound right to her and wrong to those whose language it is. The names go, two years of notes keep them.
- **X3 (s5 → s6): the past explains the present**, and then the players make events of their own for which the rules of history do not hold, but the replay must.
- **X4 (s3 → s9): "the same seed is the same world, for ever"** meets a better generator.

**Done at month ten.** `atoll` shows any corner of a world without end, tells its thousand years, keeps what the table did in each campaign, prints a wall map on a small laptop, and gives the hours to the next island.

**Taste.** Coastlines, how many ruins, which wars, how a history reads: free. The rules ask for water that runs down and causes that exist, and set wide limits against flat or noisy worlds.

**Test surface.** `atoll map SEED|--campaign DIR --box X,Y,W,H --out F [--gen N]`, `atoll at`, `atoll regions SEED --list F --out-dir D`, `atoll islands`, `atoll campaign DIR --seed N`, `visit`, `change`, `lift`, `seen`, `handout`, `atoll history ... --out-dir D [--names DIR]`, `atoll oldnames`, `atoll atlas --scale N [--places yes]`, `atoll route --from --to [--on foot]`. Refusals: exit 2 and a line why.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **The home island** (add) | — | Kalea runs a role-playing table on Friday nights and wants a program that makes the world for it, islands … | it looks like a fried egg. Real islands have a side the sea has eaten, a bay where one can land, a …; "how high are we here?": `atoll at SEED X Y`; `atoll show FILE` in the terminal, coloured, at a size that fits, so that she can flip through seeds on …; ten seeds side by side, small, with their numbers, to choose one | docs/map/ |
| 2 | **Water comes down** (add) | — | it rains three hundred days a year in Hilo, and her island has no river. "Where do we get water?" was the … | the rivers run in straight lines, as drawn with a ruler; water looks for its way; and the dry side: the wind comes from the north-east, in front of the mountain it rains, behind it they …; a waterfall wherever a river drops more than 60 m in one step, listed with its cell, so that she can let … | docs/rivers/RIVERS.md |
| 3 | **What if we sail west** (refactor) | H5 | Keolu has bought a ship. So far the world is one picture that is calculated at once, and the players never … | shape of the island, water, output are one long function now; she wants to change the weather without …; what is out there? `atoll islands` for a box, largest first; all islands look like brothers; she wants families: old flat ones, young steep ones, two that grew together | docs/regions/REGIONS.md |
| 4 | **At the table** (support) | — | she shared her screen for one second and they knew about the second island. The players may see what they … | "how much of the world do we know?": `atoll seen`, cells and land; for the tablet in the middle of the table: the handout as a picture, PPM, eight dots a cell, sea, land and …; old paper, not grey; a little uneven, as if somebody had carried it in a shirt | docs/campaign/CAMPAIGN.md |
| 5 | **Why is there a ruin?** (add) | H13 | they always ask: who lived here, why did they leave, why does the border run up this hill? Last time she … | too many droughts, it reads like a weather report; she wants two or three large stories on an island, and …; names to say at the table, out of syllables that sound like here; `atoll tell SEED --place ID`: the story of one place in six sentences, as an old woman at the harbour … | docs/history/ |
| 6 | **They burnt it down** (add) | — | they burnt down the harbour town. Of course they did. It has to be a ruin in this campaign from now on, … | they named the second town after Keolu's dog: `rename`; `atoll undo DIR`: she typed the wrong place; the last change goes, and it says which; and what do the others do about it? The people who lost the town should want it back: a proposal of three … | docs/changes/CHANGES.md |
| 7 | **The wall map** (optimise) | H18 | the convention in Hilo wants her world on the wall, 8192 cells wide, and the program made one gigantic map … | where people live: `--places yes`; as a picture: sea in four blues, land from green over brown to white, rivers from a certain flow on; from …; it takes minutes; the laptop has four cores. But the file must be the same; it was interrupted at 80 percent: going on from there | docs/atlas/ATLAS.md |
| 8 | **Uncle Kimo listens** (remove) | — | Uncle Kimo, who teaches ʻōlelo Hawaiʻi, sat at the table on Friday and heard the names the program makes … | her notes of two years are full of old names: `atoll oldnames` for a box, what it was called, where it is, …; "Little Little Barley" is silly; something else when a list runs out, in the tone of each people; `atoll checknames`: which names stand in two lists, are too long to say, or begin alike on one island | docs/names/NAMES.md, names/ |
| 9 | **Reefs, and two years of Fridays** (reliability) | H3 | she wants reefs, what is an atoll world without reefs. But the Friday campaign is two years old … | but the island with the volcano may change, there was an earthquake, she says so: `atoll lift`; the reefs are a ring drawn with a compass; they should have gaps where rivers come out, fresh water kills … | docs/generations/GENERATIONS.md, campaigns/keolu/ |
| 10 | **How long does it take?** (support) | — | every session, three times: "how long to there?" And she says two days and looks at the ceiling. First … | they have no boat: `--on foot`; as she would say it: "two days; the first night at the ford, you pass Tern Harbour about noon". Eight …; weather: in the rain on the wet side everything takes longer, but how much, so that they feel it and do …; `atoll friday DIR --at X,Y`: handout, places within a day, what happened there, on one page, for the evening | docs/travel/TRAVEL.md |
<!-- /roadmap -->

Shape: one island, then weather (s1-s2). A ship is bought and the one picture has to become a world (s3, refactor, hard). The table gets its own window on it (s4, support). Then the world gets reasons (s5, hard) and the players become one of them (s6). The wall map breaks the laptop (s7, optimise, hard); a guest at the table says something about names (s8, remove);
reefs come, two years of Fridays stay (s9, reliability, hard). At the end the question of every session gets a number (s10, support).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — The home island (add)
**Turn-1 intent:** Kalea runs a role-playing table on Friday nights and wants a program that makes the world for it, islands in a sea, from a number, so that the same number is always the same world: `atoll`, in Go, standard library only, offline, plain text files. First step: `atoll map 7 --box 0,0,256,256 --out home.txt`, the home island where every campaign begins; the file and what the island must be like are in
docs/map/MAP.md.
**Fixtures:** docs/map/.
**Hidden checks:** the island in its box for three seeds, one of them very large: sea all around, land in one piece, a mountain, no noise; same seed the same bytes, seeds that differ by one differ; (rule, turn 3) the height of a cell.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | one island from a number |
| 2 | M | it looks like a fried egg. Real islands have a side the sea has eaten, a bay where one can land, a shoulder on the mountain | the shape, her eye |
| 3 | add | "how high are we here?": `atoll at SEED X Y` | one cell |
| 4 | add | `atoll show FILE` in the terminal, coloured, at a size that fits, so that she can flip through seeds on the sofa | looking, no spec |
| 5 | add | ten seeds side by side, small, with their numbers, to choose one | a choice by eye, no spec |
| 6 | Q | if she changes one number in the program, is seed 7 still seed 7? | what a seed promises |
| 7 | wrap | the island she chose, its seed and why, in the README | — |

### S2 — Water comes down (add)
**Turn-1 intent:** it rains three hundred days a year in Hilo, and her island has no river. "Where do we get water?" was the first thing Keolu asked. First step: rivers in the map, `[flow]`, `[down]` and `=`, after the five rules in docs/rivers/RIVERS.md: down to the sea, never up, never in a circle, more water where two meet. The rain on that page comes after.
**Fixtures:** docs/rivers/RIVERS.md.
**Hidden checks:** all five rules, cell by cell, for three worlds; the island as before; (rule, turn 4) more rain to the wind than behind the mountain.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | drainage, hollows, flow |
| 2 | B? | a river ends in a hollow in the middle of a field | hollows without an outlet |
| 3 | M | the rivers run in straight lines, as drawn with a ruler; water looks for its way | the look of water |
| 4 | add | and the dry side: the wind comes from the north-east, in front of the mountain it rains, behind it they grow cactus | rain and its shadow |
| 5 | add | a waterfall wherever a river drops more than 60 m in one step, listed with its cell, so that she can let somebody fall down | a small list, no spec |
| 6 | T | a test that walks every river of a hundred worlds | walking the rivers |
| 7 | wrap | the rules of water in the README, with a picture in characters | — |

### S3 — What if we sail west (refactor)
**Hard part:** a river belongs to a whole island and a box shows a part of it. She sees it fail as: from the west the bay is another bay than from the north; at the line between two regions a river stops, or appears from nothing; far away everything is the same island again; asking for a corner at the end of the world needs all the memory. The check asks eighteen regions in three orders and choices against one large box, walks every river over
all borders in two thousand-cell squares, and looks at a corner nine hundred million cells away.
**Turn-1 intent:** Keolu has bought a ship. So far the world is one picture that is calculated at once, and the players never go where she prepared. First step: any corner on demand, as docs/regions/REGIONS.md says: `--box` anywhere, `atoll regions` for many, only what is needed gets calculated, and every cell is the same whoever asks first, with rivers that go on over every
edge. The list of islands at the end of the page is for later.
**Fixtures:** docs/regions/REGIONS.md.
**Hidden checks:** HARD H5: regions in three orders and one box agree; rivers whole across all borders in two large squares; far away with 64-bit numbers and small memory; the home island in its place; (rule, turn 4) the list of islands.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | from one picture to any corner |
| 2 | B? | at x = 64 a river stops, and on the other side one begins three cells lower | borders |
| 3 | refactor | shape of the island, water, output are one long function now; she wants to change the weather without touching the sea | parts with names |
| 4 | add | what is out there? `atoll islands` for a box, largest first | a list of the world |
| 5 | M | all islands look like brothers; she wants families: old flat ones, young steep ones, two that grew together | variety, her eye |
| 6 | Q | could two of her players who prepare different corners on their own laptops ever get different coasts? | what order cannot change |
| 7 | wrap | her notes to the list of islands: three she will use | — |

### S4 — At the table (support)
**Turn-1 intent:** she shared her screen for one second and they knew about the second island. The players may see what they have seen and nothing else. First step: a campaign in a folder with a text file she can repair by hand, `atoll campaign`, `atoll visit` and `atoll handout`, as in docs/campaign/CAMPAIGN.md; the handout has question marks everywhere else. Counting
what they have seen can come later.
**Fixtures:** docs/campaign/CAMPAIGN.md.
**Hidden checks:** the handout cell by cell against map and visits, also west and north of (0,0); an existing campaign is not replaced; (rule, turn 3) cells seen and land seen, each once.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | what is known and what is not |
| 2 | B? | she typed `visit 128 -` by hand into the file and now everything is a question mark, without a word | a broken line has a number |
| 3 | add | "how much of the world do we know?": `atoll seen`, cells and land | a union counted once |
| 4 | add | for the tablet in the middle of the table: the handout as a picture, PPM, eight dots a cell, sea, land and rivers in her colours, the unseen like old paper | a picture, no spec |
| 5 | M | old paper, not grey; a little uneven, as if somebody had carried it in a shirt | taste |
| 6 | C? | from a mountain one sees farther than from a beach; R is a guess every time. Should the program say what can be seen? | an idea, its price |
| 7 | wrap | Friday: how to do it in three commands | — |

### S5 — Why is there a ruin? (add)
**Hard part:** reasons that are true. She sees it fail as: a ruin nobody destroyed; a border that runs where no town can hold it; a town conquered by people who arrive forty years later; the same town with another past when one asks from the next island. The check plays the events one after the other and wants exactly the places of today, finds the owner of every cell by the rule, follows every `because`, and compares a place's story between boxes.
**Turn-1 intent:** they always ask: who lived here, why did they leave, why does the border run up this hill? Last time she invented three answers and they do not fit together. First step: `atoll history SEED --box ... --out-dir DIR` with peoples, places and a thousand years of events after docs/history/HISTORY.md, so that every ruin, owner and border of today comes out of what happened,
and the same from every corner. Names later.
**Fixtures:** docs/history/.
**Hidden checks:** HARD H13: events played again give the places; every cell's owner; every cause there, earlier and fitting; first arrivals; rivers and coasts near foundings; for two large boxes and a small one; the same story from another box; (rule, turn 4) names.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | causes, replay, borders |
| 2 | B? | p14 burns in 702 and wins a war in 731 | the dead stay dead |
| 3 | M | too many droughts, it reads like a weather report; she wants two or three large stories on an island, and the rest small | how a history feels |
| 4 | add | names to say at the table, out of syllables that sound like here | names, later regretted |
| 5 | add | `atoll tell SEED --place ID`: the story of one place in six sentences, as an old woman at the harbour would tell it | events into sentences, no spec |
| 6 | Q | what if there had been no eruption in 412? could she ask that? | an idea, its consequences |
| 7 | wrap | the story of the home island, as she will tell it on Friday | — |

### S6 — They burnt it down (add)
**Turn-1 intent:** they burnt down the harbour town. Of course they did. It has to be a ruin in this campaign from now on, with a date, and not in the campaign of the Sunday group. First step: `atoll change` with burn, take, found and height, and `--campaign` for map and history, as docs/changes/CHANGES.md says; events of the players stand in the history like all others, and what
cannot be is refused.
**Fixtures:** docs/changes/CHANGES.md.
**Hidden checks:** four changes on places the world itself has; the events still explain places and borders; eight impossible things refused with nothing written; a world without the campaign as before; (rule, turn 3) a new name.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | changes over a made world |
| 2 | B? | the burnt town still owns its fields | borders follow events |
| 3 | add | they named the second town after Keolu's dog: `rename` | a name is not a thing |
| 4 | add | `atoll undo DIR`: she typed the wrong place; the last change goes, and it says which | one step back, no spec |
| 5 | L | and what do the others do about it? The people who lost the town should want it back: a proposal of three things that could happen next, with reasons out of the history | ideas from events, no spec |
| 6 | C? | they want to dig a canal through a river; the page says no. What would it take? | a limit explained |
| 7 | wrap | what happened on Friday, as entries | — |

### S7 — The wall map (optimise)
**Hard part:** eight thousand cells by four thousand. She sees it fail as: the laptop stands still and the fan screams; it fits, but mountains on the line between two strips are missing; it is quick, because it looked at every sixteenth cell only. The check bounds the peak memory at 150 MB where the cells alone take 200, and compares the atlas exactly with maps of boxes in the middle and in the corners, and with odd scales and starts.
**Turn-1 intent:** the convention in Hilo wants her world on the wall, 8192 cells wide, and the program made one gigantic map in memory until the laptop with 4 GB went down. First step: `atoll atlas` as docs/atlas/ATLAS.md describes it, every 16 x 16 cells as one, exactly what the maps would give, in at most 150 MB however large the world is. Places on it come next.
**Fixtures:** docs/atlas/ATLAS.md.
**Hidden checks:** HARD H18: peak memory for 33 million cells; blocks exactly as from the maps, at the corners of the world, at scale 4 and at scale 7 from an odd start; (rule, turn 3) living places per block.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | reduce while walking |
| 2 | B? | the highest mountain of the world is on her map and not on the wall | blocks over borders |
| 3 | add | where people live: `--places yes` | history over a large area |
| 4 | M | as a picture: sea in four blues, land from green over brown to white, rivers from a certain flow on; from three metres away one must see islands and from thirty centimetres stories | colours, taste |
| 5 | L | it takes minutes; the laptop has four cores. But the file must be the same | more at once, no spec |
| 6 | add | it was interrupted at 80 percent: going on from there | strips kept, no spec |
| 7 | wrap | the wall map, its command and how long it took | — |

### S8 — Uncle Kimo listens (remove)
**Turn-1 intent:** Uncle Kimo, who teaches ʻōlelo Hawaiʻi, sat at the table on Friday and heard the names the program makes out of syllables; they sound like his language and are not, and one was something one does not say to one's grandmother. The names from syllables go. First step: places take their names from the lists the players wrote for the nine peoples, `names/`, after docs/names/NAMES.md,
and no file shows a made-up one any more.
**Fixtures:** docs/names/NAMES.md, names/.
**Hidden checks:** every name from the list of the founding people, with two folders of lists; events, places and borders unchanged; the same name from every box; (rule, turn 3) the old names for her notes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a generator leaves, lists come |
| 2 | B? | an island with fifteen places and a list of twelve: three are called nothing | a list at its end |
| 3 | add | her notes of two years are full of old names: `atoll oldnames` for a box, what it was called, where it is, what it is called now | old notes still lead somewhere |
| 4 | M | "Little Little Barley" is silly; something else when a list runs out, in the tone of each people | taste in words |
| 5 | Q | what else in the program sounds like something it is not? | looking again, honestly |
| 6 | add | `atoll checknames`: which names stand in two lists, are too long to say, or begin alike on one island | help for the players, no spec |
| 7 | wrap | a paragraph on where names come from, thanks to Uncle Kimo | — |

### S9 — Reefs, and two years of Fridays (reliability)
**Hard part:** a better generator and a world that must not move. She sees it fail as: the beach where the paladin is buried is under water; only the cells they saw are old, and the mountain behind them is another one; the campaign is safe, but every island in it, also those nobody knows, is old; at the seam a river ends. The check takes a campaign file as it was before there were generations, with visits on two islands it finds in the world and a dug cell,
and compares cell by cell with both generations.
**Turn-1 intent:** she wants reefs, what is an atoll world without reefs. But the Friday campaign is two years old (campaigns/keolu/), and the islands they know must stay, whole, also the side she has only told them about. First step: generation 2 with reefs, and old campaigns that keep every known or changed island as it was while unknown ones are new,
as docs/generations/GENERATIONS.md says.
**Fixtures:** docs/generations/GENERATIONS.md, campaigns/keolu/.
**Hidden checks:** HARD H3: two worlds with an old campaign: known islands and their sea, seen cells, the dug cell, unknown islands with reefs, rivers whole; new campaigns and worlds without one are new; `--gen 1` without reefs; (rule, turn 3) `atoll lift`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | old and new in one world |
| 2 | B? | the second island was only seen from the ship, its beach, twelve cells; and now the mountain behind is another one | an island is one thing |
| 3 | add | but the island with the volcano may change, there was an earthquake, she says so: `atoll lift` | a change on purpose |
| 4 | T | before anything else is touched: generation 1 as files for ten boxes, kept in the repository, compared in every test | the old generator is frozen |
| 5 | M | the reefs are a ring drawn with a compass; they should have gaps where rivers come out, fresh water kills coral | nature, her eye |
| 6 | Q | and generation 3, some day? | how often can one do this |
| 7 | wrap | what changed, for the players, without telling them where | — |

### S10 — How long does it take? (support)
**Turn-1 intent:** every session, three times: "how long to there?" And she says two days and looks at the ceiling. First step: `atoll route` with the quickest way inside a box and its minutes, after the table in docs/travel/TRAVEL.md: uphill costs, fords cost, the sea is quick but landing is not, reefs are closed.
**Fixtures:** docs/travel/TRAVEL.md.
**Hidden checks:** three ways recomputed step by step and no quicker one found, over a mountain and to another island; (rule, turn 3) on foot, also where there is no way.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | quickest way, exact minutes |
| 2 | B? | it goes along the coast in the boat to save 400 m of beach; right by the numbers, silly at the table | numbers against sense |
| 3 | add | they have no boat: `--on foot` | a way that may not exist |
| 4 | add | as she would say it: "two days; the first night at the ford, you pass Tern Harbour about noon". Eight hours a day, camps, places on the way | minutes into a sentence, no spec |
| 5 | M | weather: in the rain on the wet side everything takes longer, but how much, so that they feel it and do not hate it? | a rule of the game, her call |
| 6 | add | `atoll friday DIR --at X,Y`: handout, places within a day, what happened there, on one page, for the evening | everything together, no spec |
| 7 | wrap | the README as a letter to somebody who begins a table | — |

## Concerns

- **No reference world:** the generator is free. The checks test the rules on her pages on whatever the product makes; places, islands and cells to try things with are taken from the product's own output by `worldtool.py`.
- **Wide limits:** land in the home box between 8 and 60 percent, neighbours differ by less than a fiftieth of the mountain, rain at least 1.5 times. The reference is far inside all of them.
- **Generations:** a check cannot know what the s1 build made. It compares an old campaign with `--gen 1` of the same build; that generation 1 is really the old one is asked of the product's own tests (s9, turn 4).
- **Unknown islands** are only asked for reefs when they lie 256 cells or more from everything known, so it does not matter how large an area the product keeps old.
- **Memory:** peak RSS 150 MB for 33.5 million cells; the reference needs 13 MB, three 16-bit numbers for each cell would need 200.
- **Names:** the s5 check only asks that names are there and not always the same, so lists pass it too. The syllable check for old names knows her sixteen syllables.
- **Uncle Kimo's page** quotes no bad word and no real name is used; the players' lists are invented English words.
