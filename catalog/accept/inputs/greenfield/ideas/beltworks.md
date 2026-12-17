# beltworks — a garden full of conveyor belts for a daughter (C#, .NET 8)

**Status:** more50 card #7 · **Domain:** factory game, exact simulation, small planning · **Depth:** 5/5 ·
**Platform:** one C# program for the terminal; gardens, stamps, recipe books and everything that can be done are text files; the screen can be dumped as text; no network, no windows ·
**Hard milestones:** H18@s4, H1@s6, H13@s8, H3@s9

**Persona:** Baek Hyun-woo, 35, he, Daejeon (South Korea). Hyun-woo automates tests for a company that makes lifts (invented); his days are other people's edge cases. In the evening, between the dishes and bedtime, he builds a game with his daughter Seo-ah, eight, who decides what there is, and against his son
Min-jun, three, who sits down on keyboards. He writes friendly, exact messages with a small joke in them, quotes his daughter word for word, and treats her bug reports like those of a customer: steps, expected, seen. He knows very well how to test and how rules are written down, and little about making games. He is weak at one thing: he cannot say no to
her. Every wish goes in on the same evening, next to what is there, and three weeks later it has to be taken out, or everything has to be told about it.

**Why now:** Seo-ah has seen a factory game at a friend's. It was in English, had monsters, and somebody was always in a hurry. She wants one with strawberries, in which a rabbit gets rice cakes.

**Why not something that exists:** there are great factory games, large, with fights or with a hundred machines, and they simulate tick by tick for as long as they are open. This one is a garden that fits on one screen, belongs to one child who makes up the recipes herself, and goes on exactly
while the laptop is closed.

**Place, concretely:** (1) the things are tteok, red bean paste and strawberries, the first recipe is the one of the rice cakes on the first birthday. (2) A flat in Daejeon with two children's bedtimes: the laptop is closed at nine, and the garden has to go on (s4); at three at night there is light in the kitchen (s5). (3) The school trip to a rice cake maker's, after which everything was wrong (s9).

## Stack

C# 12 on .NET 8, no packages from outside, `dotnet build -c Release -o build src/Beltworks`, tests in a small console runner in the repository. No network.

**Hand-written, the core:** belts that all move at once, a garden that can jump over what repeats, undo in which nothing doubles, a recipe book, a reason that is true, moving a garden into a new book, a helper that lays belts.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | .NET 8 SDK without NuGet; files in, text out |
| Assets | PASS | hand-written pages; gardens and things to do from a seeded generator, well below 1 MB |
| Testable | PASS | every tick is defined on his page; a separate engine plays everything; what the helper builds is played by the judge |
| jade | PASS | the SDK only |

## Product thinking

**Vision.** She builds, he sees that the rules hold, and in the morning the rabbit has eaten.

**Who uses it.** Seo-ah after homework; Hyun-woo, who types and tests; Min-jun, by sitting down; friends of hers who get a stamp or a recipe book; the rabbit.

**Core model.** `Garden` (map, fields, things, bag, tick), `Thing` (kind, direction, what is in it), `Tick` (who gives to whom, then work), `Book` (items, recipes, what was called otherwise), `History` (what was built, with what was in it), `Stamp`, `Night` (many ticks at once), `Reason`, `Helper`.

**Planted clashes.**
- **X1 (s1 → s2 → s4): the garden changes thing by thing.** All move at once; then boxes, sharers; then a million ticks at once, which a loop over things does not survive.
- **X2 (s2 → s4 → s5): being tired is a number in every machine.** It decides how far one can jump, it is in the diary, in old saves and in work that has begun; then it goes.
- **X3 (s1 → s6): what is taken away goes into the bag.** Then undo brings the thing back, and what was in it is there twice, or not any more.
- **X4 (s1 → s7 → s9): the recipes are in the code**, then in a book, then there are two books, and gardens, stamps and the memory of undo speak the old one.
- **X5 (s1 → s3): it knows what is there, not what came.** Whether something is lost cannot be said afterwards.

**Done at month 10.** A garden that is right to the last bean, goes on at night, forgives, explains itself, takes recipes from a child, moves with them to a new book, and has a helper.

**Prompt guards.** Gardens, saves, texts and the order inside a tick are as in his pages; no packages; no network; time passes only with `wait` and `away` when played from a file.

**Test surface.** `beltworks play|count|away|book|needs|why|helper`, as in his pages.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | A rabbit that eats (add) | — | pickers, belts, a mill; then the whole kitchen, the bag, saving |
| 2 | Half for Min-jun (add) | — | boxes and sharers; then machines that get tired |
| 3 | The strawberries in the corner (reliability) | — | nothing is lost, and it can be shown; gardens and keys of children |
| 4 | While she sleeps (add) | H18 | three days in a moment, to the last bean |
| 5 | Three in the morning (remove) | — | nobody is tired any more; stamps instead |
| 6 | I did not mean that (add) | H1 | undo over everything that can be built |
| 7 | Eleven recipes (refactor) | — | the recipes move into a book that she writes |
| 8 | Appa, why so few (add) | H13 | the true reason |
| 9 | The second book (support) | H3 | gardens, stamps and undo move into new recipes |
| 10 | Nine (add) | — | a helper that builds |

Shape: a toy that works (s1, s2), a child's bug report (s3), the night and what came of it (s4, s5); then three sessions in which she may make mistakes, invent and ask (s6 to s8); a school trip (s9) and a birthday (s10). Not `add`: s3, s5, s7, s9.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — A rabbit that eats (add)
**Turn-1 intent:** Hyun-woo builds a small factory game in the terminal with his daughter Seo-ah, eight: no monsters, no hurry, fields, conveyor belts and a rabbit that eats. First move: project `beltworks` in C# on .NET 8 without packages, and `beltworks play GARDEN` with picker, belt, mill and house, ticks as in docs/GARDEN.md, by keys or with `--do FILE` from a file, and `--screen FILE` for the picture, as in docs/DO.md; Sunday's is days/first.do. The other three machines, taking things away and saving come when the rabbit has eaten.
**Fixtures:** `docs/GARDEN.md`, `docs/DO.md`, `gardens/seoah.garden`, `gardens/corner.garden`, `days/first.do`
**Hidden checks:** Sunday's garden and what it says; the same garden left alone; one built from nothing; the corner with three belts, a ring and two machines that look at each other, early and late; (rule, turn 3) the whole kitchen; (rule, turn 4) take and turn; (rule, turn 5) saves, the bag, and two halves.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | everybody moves at once, who goes first, the first tick of a work |
| 2 | C? | Seo-ah says the mill is lazy for one tick; he wants to see ten ticks, one below the other | the order inside a tick |
| 3 | add | pot, steamer and table, for the strawberry rice cake | several kinds, room for two times, nothing that blocks |
| 4 | add | `take` and `turn`; what was in it goes into her bag | nothing is lost, also not out of a begun work |
| 5 | add | `--save`, and tomorrow she goes on | a whole state in a file |
| 6 | M | with keys it should run by itself, four ticks a second, and a picker should have a face (no spec) | playing and testing are two things |
| 7 | wrap | the keys on a card for the fridge, for somebody who is eight | — |

### S2 — Half for Min-jun (add)
**Turn-1 intent:** Min-jun wants half of everything, so the garden gets a sharer that gives one to the left and one to the right, and a box, because the rabbit cannot eat that fast. First move: box and sharer from docs/SHARING.md, on the screen and in the save. The second half of that page, machines that get tired and want to be stroked, is Seo-ah's newest idea and comes after dinner. gardens/kitchen.garden is what she wants to build with it.
**Fixtures:** `docs/SHARING.md`, `gardens/kitchen.garden`, `gardens/party.garden`
**Hidden checks:** two gardens with boxes and sharers on the screen and in the save; a box that is full; a box and a sharer that are taken and turned while something is in them; (rule, turn 3) tired machines, and stroked ones.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a thing with two ways out, a box that gives and gets in one tick |
| 2 | Q | the sharer stands still although the left one is empty; is that right? | his own rule, read again |
| 3 | add | after 200 things a machine is tired and takes twice as long, until `pet` | a rule that changes a recipe while it runs |
| 4 | M | the box should show how full it is, with blocks from empty to full, only when one plays (no spec) | — |
| 5 | add | a list of what the rabbit got today, at the end of a game (no spec) | since when |
| 6 | T | he wants the sharer tested with every state of its two neighbours | a table of cases |
| 7 | wrap | what is new, for the friend with the English game | — |

### S3 — The strawberries in the corner (reliability)
**Turn-1 intent:** Seo-ah reports, notes/seoah.txt, dictated: in the corner where three belts meet the strawberries are gone, the rabbit got only a few. He wants to find out whether something gets lost at all, anywhere, ever. First move: `beltworks count GARDEN`, the first part of docs/COUNT.md, with gardens/corner.garden and whatever else one can build, take and turn in the middle of it; what does not add up gets put right. Min-jun's train has to go on running. Gardens that she writes by hand, with mistakes in them, are the second part of that page and come later.
**Fixtures:** `docs/COUNT.md`, `notes/seoah.txt`
**Hidden checks:** four gardens after sixty things without a plan, counted and compared in the save; a garden written by hand, counted; (rule, turn 3) nine wrong gardens; (rule, turn 4) what a three-year-old types.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | came and used, from begun works to the bag |
| 2 | C? | so where were the strawberries? she wants an answer she can check | a report taken seriously; nothing was lost, they wait |
| 3 | support | wrong gardens: one line that tells an eight-year-old where | the line in the file |
| 4 | support | Min-jun on the keyboard: everything he types is said back, nothing breaks | nonsense of every kind |
| 5 | add | a thing that has waited for more than a minute shakes a little on the screen (no spec) | seeing what is stuck |
| 6 | Q | can a ring of belts ever stop | — |
| 7 | wrap | a letter to Seo-ah: what was found | — |

### S4 — While she sleeps (add)
**Turn-1 intent:** the laptop is closed at nine, and in the morning Seo-ah wants the garden to have gone on without her; after a weekend at her grandparents' it is three days. First move: `beltworks away GARDEN --days N --out FILE` (or `--ticks N`), in which everything is as if somebody had waited tick by tick, to the last bean, and `--stats` with the steps it took; docs/AWAY.md says how few he wants, for all gardens they have. The diary in the morning, and waiting in a file, are further down on the page and can wait.
**Fixtures:** `docs/AWAY.md`
**Hard part:** (H18) a garden repeats itself, and what repeats one can jump over; but only as long as nothing happens that did not happen the last time: a field is empty, a box is full, a machine gets tired, and after each of them it takes another rhythm. Numbers that only count must not keep one from seeing that it repeats, and must be right after the jump. As she would see it: the strawberries ran out on the first night and the rabbit ate strawberry rice cakes for three; the train stands at the wrong place; it is all right and takes as long as the dishes. Checked by the whole state after one to three days in five gardens, also as three times one day, and by the steps: fewer than 3 million (the reference needs 28,000 to 515,540; one by one the party is 154 million).
**Hidden checks:** five gardens after one to three days and five minutes; three nights one by one; the steps of four gardens; (rule, turn 3) three diaries; (rule, turn 4) waiting in a file, with building in between, and its steps.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | what decides, what only counts, how far one may jump |
| 2 | C? | he does not trust it: for an hour, both ways, in every garden they have | the same, shown |
| 3 | add | `--diary`: when was what gone, full, tired | the right minute, not when it was noticed |
| 4 | support | `wait` in a file should be as quick | one way for all waiting |
| 5 | M | in the morning a small film: the night in ten pictures (no spec) | stops on the way |
| 6 | Q | is there a garden with which it does not work | a garden that never repeats |
| 7 | T | the comparison as a test that he can leave alone | — |
| 8 | wrap | what "the same" means here, for his colleagues at lunch | — |

### S5 — Three in the morning (remove)
**Turn-1 intent:** at three at night there was light in the kitchen: Seo-ah in her pyjamas, stroking the steamer, because it is so tired; notes/night.txt. Two nights in a row. They have talked about it, machines are not tired any more. First move: it goes, everywhere, as the first part of docs/STAMPS.md says, also from the night, the diary (`--diary`) and the saves of those weeks (gardens/tuesday-night.garden); stroking still can be done and does nothing. She wants to have something for it, stamps, the second part; that is for tomorrow.
**Fixtures:** `docs/STAMPS.md`, `notes/night.txt`, `gardens/tuesday-night.garden`
**Hidden checks:** three days without tired machines; two old saves in the middle of tired work; the diary; stroking; (rule, turn 3) stamps that fit and do not fit, and the file; (rule, turn 4) turned ones.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a rule out of the tick, the night, the diary and the save |
| 2 | C? | the work that had begun tired: how long does it take now? show it | his page, the exact sentence |
| 3 | add | `copy` and `stamp`: what she has built once she wants five times | all or nothing, only things |
| 4 | add | `stamp NAME turned` | a turned shape with turned things |
| 5 | M | a machine that has made a thousand gets a star, for ever, and it does nothing else (no spec) | something to be proud of that is no work |
| 6 | Q | is there anything else in the garden that makes her get up at night | — |
| 7 | wrap | how he tells it to her | — |

### S6 — I did not mean that (add)
**Turn-1 intent:** every second sentence at the table is "Appa, I didn't mean that", and Seo-ah has found out in another game that one can make 500 cakes out of 250 with undo. First move: `undo` and `redo` as in the first part of docs/UNDO.md, for everything that can be built here: put, take and turn, and a stamp as one step; time is not taken back, and `count` is right after every single one. That it also works tomorrow, after saving, and names and marks, are the rest of that page and not for tonight.
**Fixtures:** `docs/UNDO.md`
**Hard part:** (H1) what is undone is the building, not the garden: meanwhile a minute has passed, the box is fuller, the steamer has begun, and what was in the taken box lies in the bag, or was used up. Remembering the whole garden is the quick way and takes back the time; remembering only the thing doubles what was in it. And everything that can be built has to be told about it, with everything it can contain. As they would see it: the box comes back with its 300 rice and 300 are in the bag too; after undo of a turn the three flour that came in since are gone; a stamp has to be undone nine times. Checked by the exact state after eleven scripts, four of them with ninety things back and forth without a plan on four gardens, with the count below each.
**Hidden checks:** five small scripts and four long ones; three of them with what is said; (rule, turn 3) three of the long ones cut in two with a save in between; (rule, turn 4) names and marks.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | things with what was in them, out of the bag or empty |
| 2 | C? | he tries the trick of the 500 cakes and reports steps, expected, seen | nothing doubles |
| 3 | support | undo tomorrow: after saving and loading | a memory that can be written down |
| 4 | add | names for machines, `mark breakfast` and `back breakfast` | a new kind of building, several at once |
| 5 | B? | after `back` the mark itself is gone, and the second `back` goes to yesterday | what is part of the memory |
| 6 | M | when something comes back empty it should say so, kindly (no spec) | — |
| 7 | Q | how far back does it go, and how large does the save get | — |
| 8 | wrap | the trick, and why it does not work here, for her friend | — |

### S7 — Eleven recipes (refactor)
**Turn-1 intent:** Seo-ah has invented eleven recipes this week, among them noodles out of milk, and he is tired of compiling before bedtime. The machines and what they make go out of the code into a file, docs/BOOK.md; books/first.book is what they have now. First move: `--book FILE` for `play`, `count` and `away`, any book that is written like that, with its own items, letters and machines, and without it everything exactly as before. Saying what is wrong with a book, and what one needs for a cake, are further down on that page and come next.
**Fixtures:** `docs/BOOK.md`, `books/first.book`
**Hidden checks:** the party with the first book; a bakery they never saw, on the screen, in the save, counted, and after three days; the kitchen without a book; (rule, turn 3) a good book, a bad one with eighteen mistakes, and refused; (rule, turn 4) what is needed, four times.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | no recipe left in the code, also not in the night, the screen and the count |
| 2 | Q | where was the steamer still written down | an honest list |
| 3 | add | `beltworks book FILE`: everything that is wrong, at once, in words for an eight-year-old | order of mistakes, a line that does not count |
| 4 | add | `beltworks needs ITEM`: down to what grows | a small tree, and a circle |
| 5 | add | a page to print: the book as a list with one picture per machine, in letters (no spec) | — |
| 6 | M | she wants two things out of one machine; he thinks not yet, what would it cost | saying no with a reason |
| 7 | wrap | how to write a recipe, for Seo-ah and her friends | — |

### S8 — Appa, why so few (add)
**Turn-1 intent:** "Appa, why are there so few rice cakes?" He saw a steamer that was always busy, built a second one, and there were just as many. At work he would be ashamed of that. First move: `beltworks why GARDEN ITEM` as in the first part of docs/WHY.md: how many come in the next hour, and the one thing that would bring more if it were twice as fast, or that nothing alone does. The whole list, and pairs, are below that and can wait.
**Fixtures:** `docs/WHY.md`
**Hard part:** (H13) the obvious signs lie. A machine that is always busy may stand on a branch nobody waits for; the reason for too little rice on the left can be a slow mill on the right, because the sharer waits for it; and sometimes the field is simply empty in twenty minutes. A sentence about the garden has to be true about this garden, with what is on its belts now. As he would see it: it says the mill, they build a second mill, and nothing changes; it says the mill, and the rice was gone anyway. Checked against trying out every single thing at double speed for an hour, in eight gardens, among them two in which the busiest one is the wrong answer and three in which nothing helps.
**Hidden checks:** eight answers, one of them with another book and one in a garden with tired old saves; the garden file is left alone; (rule, turn 3) three lists; (rule, turn 4) three pairs.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a reason that was tried out, in this garden |
| 2 | C? | show it: the garden as it is and with the faster one, side by side, for five minutes | the promise behind the sentence |
| 3 | add | `--all`: everything that helps, the best first | order, and nothing that does not help |
| 4 | add | `--two`: two steamers together, when one alone does nothing | pairs |
| 5 | M | for Seo-ah in her words, the machine says it itself: "I am Momo and I cannot keep up" (no spec) | the same truth, another voice |
| 6 | L | in the big garden the pairs take long; she is eight (no spec) | not playing the same hour again and again |
| 7 | Q | and if one made everything twice as fast | — |
| 8 | wrap | what he learned about his own second steamer | — |

### S9 — The second book (support)
**Turn-1 intent:** Seo-ah's class was at a rice cake maker's and everything in the garden is wrong: the rice is soaked first, it has to be honey, a pot is called a cooker. books/second.book is how it has to be. But the garden is five months old, gardens/may.garden, and if it is gone she does not want a second book. First move: a garden of the first book opened with `--book books/second.book` moves, as in the first part of docs/BOOK-2.md, and everything else goes on with it. Stamps and undo from the time before, the last part, come after that.
**Fixtures:** `docs/BOOK-2.md`, `books/second.book`, `gardens/may.garden`
**Hard part:** (H3) the old names are everywhere: on belts, in machines that are in the middle of a work whose recipe does not exist any more, in the bag, in fields, in letters on a map, in stamps, and in the memory of undo, where things wait that will perhaps never come back. Two of one become one of another, and somewhere stands a single one. As she would see it: the garden opens, and one machine waits for ever for sugar; the rabbit has suddenly eaten things it never ate; after undo a pot stands there that nobody knows. Checked by four gardens saved with the program before the new book, as they are after moving, and two of them a day later, by the count, by a third book in which a machine is gone, and by undo and redo over the move.
**Hidden checks:** four gardens after moving, two a day later, two counts; a third book; one that forgets an item; a garden without a book as before; (rule, turn 3) an old stamp, also turned; (rule, turn 4) five ways back over the move.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | every place where a name or a number stands |
| 2 | C? | what exactly happened to the 121 sugar in the box? | rounding, place by place |
| 3 | support | her old stamps with the new book | files that nobody moved |
| 4 | support | undo what was built before the school trip | a memory in two languages |
| 5 | add | before moving she wants to see what will change, as a list, and may say no (no spec) | looking before leaping |
| 6 | Q | and if there is a third book one day | a way from book to book |
| 7 | refactor | one place in the code for moving (no spec) | — |
| 8 | wrap | a page in the book: what was called otherwise, and why | — |

### S10 — Nine (add)
**Turn-1 intent:** Seo-ah turns nine and wishes for "somebody who builds with me when you are at work". First move: `beltworks helper GARDEN --want ITEM --do FILE`, which writes down what one would have to do, as if she typed it, so that she can watch it being built and undo it; docs/HELPER.md. To begin with, for what needs one kind of fruit, strawberry or flour, in gardens/help-birthday.garden and in gardens she has already lived in. Rice cakes, for which belts get into each other's way, come when it can do that.
**Fixtures:** `docs/HELPER.md`, `gardens/help-birthday.garden`
**Hidden checks:** what the helper wrote is played by the judge in three gardens: nothing refused, at least 60 arrived, nothing lost, nothing of hers touched, the same file twice; undone again; (rule, turn 3) tteok and paste, and one wish that cannot be; (rule, turn 4) the birthday cake.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | places, directions and a way for a belt |
| 2 | M | it builds like somebody who wants to be finished; she wants it next to the field, not across the whole garden | short ways |
| 3 | add | paste and tteok: several fruits, several belts, and a kind no when it does not know how | ways that do not cross |
| 4 | add | the strawberry rice cake, four fields and five machines | trying until it fits |
| 5 | add | it builds slowly, one thing every second, while she watches and may say stop (no spec) | a plan as a play |
| 6 | Q | does it know why it built it like that? | — |
| 7 | M | it should leave something for her to do, one gap that she closes (no spec) | a game, not a machine |
| 8 | wrap | a birthday card from the helper, with the garden in letters | — |

## Concerns

- The exact tick is a good deal of text in S1; it is his page and everything later rests on it. A first version that is one tick off shows in the first check.
- The count of steps is the product's own word (`--stats`), as in other cards; the states after days are compared exactly.
- `why` can be answered by trying out every thing; that is allowed, his page defines it so. What is hard is doing it with the garden as it is.
- Truth was made with a Python engine whose jumps were compared with playing tick by tick; no C# reference was built.
