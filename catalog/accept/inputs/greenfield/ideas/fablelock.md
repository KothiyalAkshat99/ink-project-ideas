# fablelock — text adventures that cannot trap their reader (TypeScript on Node, no packages)

**Status:** more50 card #3 · **Domain:** small languages, interactive fiction, proof over all states · **Depth:** 5/5 ·
**Platform:** one command line program in TypeScript; the player is a terminal with a scripted mode; stories, scripts and translations are text files; no network ·
**Hard milestones:** H8@s3, H19@s5, H2@s7, H13@s9

**Persona:** Soraya Benhaddou, 29, she, Rabat (Morocco). Soraya writes dialogue and quests for a studio in Casablanca (invented), three days
at home in Agdal and two on the train. She codes the tools her team is too busy for, mostly TypeScript, and reads her texts aloud on the balcony. On
Thursdays she has a reading group: Latifa, 71, a retired French teacher, Yto, who translates, and Hamza, her neighbour, who breaks things
professionally. She knows exactly what a player should feel and only roughly what she wants to build: she begins with "something like", says "maybe"
twice in a sentence, and three weeks later has moved the ring for the third time and renamed a chapter. Then again she can be suddenly exact, about a comma, a
column, the order of two sentences. She is weak where a writer is: she thinks in the one way through the story that she has in her head, and what happens to a
reader who does it the other way round surprises her every time.

**Why now:** the studio's last game got one review she keeps thinking about: "stuck for two hours, then found out I had sold the key." She wants to write a small
thing of her own where that cannot happen, and a festival in Tangier takes stories that are read on a terminal in the dark.

**Why not something that exists:** there are good free languages for interactive fiction, and some test tools that walk around at random until something
breaks. None of them tells the author "this command, in this place, ruins it, here is the shortest way to see it", for the whole story, or why an ending she wrote can
never come. That is the product here; the language is small on purpose so that this stays possible.

**Place, concretely:** (1) the stories: a bus station in a strike, a souk, the Oudayas in the rain, the boats on the Bouregreg. (2) Karim and the jury write Darija in
Arabic letters, so columns count characters (s3) and stories have to be readable and playable in another language and script (s10). (3) The festival "Contes sans
écran" in Tangier shows stories in Darija, French or Amazigh first, English goes to the corridor (s10).

## Stack

TypeScript run by Node 24 itself (type stripping: no enums, no namespaces, no parameter properties), `node src/fablelock.ts`, tests with `node:test`; no
npm packages, no tsc, no network.

**Hand-written, the core:** a line scanner that knows its columns, the checker, the engine that plays, a search over all situations with what does not matter left
out, fingerprints of chapters, the explanation of an impossible ending.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Node only; files in, text out |
| Assets | PASS | hand-written stories plus six generated ones, below 1 MB |
| Testable | PASS | the papers fix every answer of the player and every line of the reports; a separate engine plays the scripts |
| jade | PASS | node only |

## Product thinking

**Vision.** Write as you like, change it as often as you like, and know tonight whether somebody can get lost in it.

**Who uses it.** Soraya on the train; Karim and Yto, who write chapters and translations; the reading group; a stage in Tangier.

**Core model.** `Story` (places, things, people, facts, `do`s, endings), `Situation` (where everything is and what is so), `Engine` (situation and command to
situation and text), `Mistake` (line, column, code), `Proof` (situations, which still have hope, traps), `Book` (chapters, what goes over), `Words`.

**Planted clashes.**
- **X1 (s1 → s3): the parser believes the file.** It splits lines at spaces and throws the rest away; s3 needs to know where every word stood, and to go on after a mistake.
- **X2 (s2 → s5): the engine changes the world in place and prints while it does.** A proof needs situations that can be compared, kept by the ten thousand, and no output.
- **X3 (s4 → s5 → s8): two hands.** `carry` makes the order of taking matter, gets into the proof, and then goes.
- **X4 (s5 → s7): the proof is one big question.** With chapters, the answer of one depends on what the one before can hand over, not on its text.
- **X5 (s1 → s10): English is in the code.** "You see: " and the names of the commands are constants.

**Done at month 10.** Single stories and books; a checker Karim can use alone; proofs with scripts, in seconds after an edit; reasons for what
cannot happen; stories on a stage in three languages.

**Prompt guards.** The texts of the player and the reports are as in her docs, letter by letter; no packages; no network; screens are text and can be scripted.

**Test surface.** `fablelock play STORY|BOOK [--script F] [--keep F] [--lang L]`; `check STORY`; `prove STORY|BOOK [--scripts DIR] [--cache DIR] [--stats]`; `why STORY
ENDING`; `words STORY --lang L`. Started as `node src/fablelock.ts`.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | Something like a story (add) | — | walk through the first draft; then things to carry and endings |
| 2 | The second draft (add) | — | facts, people, things to do; then texts that change |
| 3 | Karim writes in Word (reliability) | H8 | every mistake of a file, at its line and column |
| 4 | Two hands (add) | — | a limit on carrying; then undo, texts for the first visit, kept games |
| 5 | Forty minutes in the souk (add) | H19 | every trap with the shortest way into it |
| 6 | Seven nights (refactor) | — | a book of chapters that hand things over; then proving a book |
| 7 | The train to Casablanca (optimise) | H2 | prove only what an edit touched |
| 8 | Latifa has a bag (remove) | — | the limit on carrying goes; old stories stay readable |
| 9 | I have moved the ring three times (add) | H13 | why an ending can never come |
| 10 | Stories without a screen (support) | — | Darija and French, on the screen and at the prompt |

Shape: two months of drafts, then a co-writer's file that shows how trusting the parser is (s3); the testers give (s4, s5) and the testers take away (s8); the
book grows too big for one file (s6) and for her patience (s7); the plot moves again (s9); then a stage (s10). Not `add`: s3, s6, s7, s8, s10.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Something like a story (add)
**Turn-1 intent:** Soraya wants to write a small game in words for herself, something like a text adventure, and she is not sure yet what the plot is. What she has is a draft, stories/last-bus-1.fab, and a page about how such a file looks. First move: project `fablelock`, TypeScript run directly by Node, no packages, and `fablelock play stories/last-bus-1.fab` lets her walk through it: the Places part of docs/LANGUAGE.md, and docs/PLAY.md for how it looks and answers. `--script FILE` gives the commands from a file. Things to carry and endings will come when she knows what they are.
**Fixtures:** `docs/LANGUAGE.md`, `docs/PLAY.md`, `stories/last-bus-1.fab`
**Hidden checks:** a walk through her draft and one through a story she never saw give the transcript letter by letter; (rule, turn 3) taking, dropping, `things`; (rule, turn 4) endings, and one right at a place.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading the file, places, exits, the transcript |
| 2 | B? | there is a # in one of her texts and the rest of the sentence is gone | comments and quotes |
| 3 | add | maybe things after all: a coin, a ticket; take, drop, `things`, and an exit that is only there with the ticket (Things and Conditions parts) | things, hands, `needs` |
| 4 | add | and it has to be able to end, well or badly, with a last text (Endings part) | endings after every command |
| 5 | M | at the prompt she wants the arrow keys to bring back what she typed (no spec) | comfort in a real terminal |
| 6 | Q | what happens when two endings are right at the same time | the first from the top |
| 7 | wrap | a README for somebody who writes and does not code | — |

### S2 — The second draft (add)
**Turn-1 intent:** the plot has moved: there is a strike now, a woman called Samira who sells tickets, a driver with a glass of tea, and a cat. It is all in stories/last-bus-2.fab, and the program does not know half of the words in it. First move: facts, people and `do`, as docs/RULES.md describes them, so that she can buy the ticket, or try to. The texts that change with the story, the last part of that page, can stay as if they were not there until tomorrow.
**Fixtures:** `docs/RULES.md`, `stories/last-bus-2.fab`
**Hidden checks:** her favourite ending can be played, and the wrong order gives the answers of her page; (rule, turn 3) whole transcripts with changing texts, on her story and on two she never saw.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | facts, people, the first `do` that is possible |
| 2 | C? | she can buy a ticket while there is a strike, is that because there are two of them in the file | the order of `do`s with the same words |
| 3 | add | `text when`: Samira's window, the cat, the engine that starts | conditions on texts, also in endings |
| 4 | M | Nour may move to another chapter; what happens to a `do` whose person is nowhere | `see` and nowhere |
| 5 | add | `fablelock map STORY`: the places and ways as a drawing in letters, to hang over the desk (no spec) | a picture of a story |
| 6 | T | a test that plays the story to each of its endings | scripts as tests |
| 7 | Q | is there a way to write "two of these three" | what the language leaves out |
| 8 | wrap | a page with one example per word | — |

### S3 — Karim writes in Word (reliability)
**Turn-1 intent:** Karim has joined and sent his first piece, stories/karim.fab, typed in Word with curly quotes, half sentences and a place called Épicerie. The program plays what it understood of it, which is the worst answer. Soraya wants what an editor does: `fablelock check FILE` lists every mistake with line, column and a code, exactly as docs/ERRORS.md says, one line per mistake and no echo of it ten lines later, so that Karim can correct a file alone. Everything counted in characters, he also writes in Arabic.
**Fixtures:** `docs/ERRORS.md`, `stories/karim.fab`
**Hard part:** (H8) the parser of s1 takes what it understands and forgets where it stood. Now every word needs its column, in characters and not in what JavaScript calls length, after Arabic, emoji, tabs and an invisible mark at the start of the file; a mistake must not stop the reading, and must not make others: a place with a broken text still exists, what is under an unknown word is not judged, a name may be declared below its use. As she would see it: Karim corrects one line and five vanish, so he trusts none of them; the number points one to the right on every line with a bird in it; a file from Windows has a mistake on line 1 that nobody can see. Checked on four files with 24, 23, 11 and no mistakes: the list of `FILE:LINE:COL: CODE` must be equal, the words behind it are free.
**Hidden checks:** Karim's file; one with Arabic, emoji, tabs, Windows line ends and a byte order mark; one that ends without a line end; a good one from Windows and her own; (rule, turn 4) `play` refuses.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | columns, going on after a mistake, no echoes |
| 2 | C? | line 18 has a bird in it, is the column what his cursor says | characters, not units |
| 3 | M | "did you mean": for a word that is nearly right, say the right one (no spec) | helpful words after the code |
| 4 | support | `play` must not start a story with mistakes, it shows them instead | one reader for both |
| 5 | add | `fablelock tidy FILE`: straight quotes, two spaces, the file as it should look, nothing lost, not even comments (no spec) | writing back what was read |
| 6 | B? | he forgot the title and all lines are red | one mistake, one line |
| 7 | wrap | the codes on one page for Karim | — |

### S4 — Two hands (add)
**Turn-1 intent:** Soraya finds her souk too easy: the player walks through and picks up everything like in a shop without a till. She wants hands, not a bag: the line `carry 3` in a story, as the first part of docs/CARRY.md says, and stories/souk.fab has it already. What does not fit stays, and an action that would fill the hands too much does not happen. The reading group comes on Thursday, so the part for the testers on that page is for after this.
**Fixtures:** `docs/CARRY.md`, `stories/souk.fab`
**Hidden checks:** a walk through the souk with full hands (from s8 on the same walk with a bag is right too); (rule, turn 3) undo; (rule, turn 4) texts for the first visit; (rule, turn 5) a kept game plays again.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | the limit in take and in `do` |
| 2 | Q | does Idriss's key fall on the floor when her hands are full, or does he keep it | an action happens whole or not at all |
| 3 | add | Latifa types the wrong thing and wants it back: `undo`, as often as she likes | earlier situations |
| 4 | add | `text once`, for the smell of a place the first time | what has been seen |
| 5 | add | the group stops at ten o'clock and goes on next week: `--keep FILE`, the evening as a script | commands as the saved game |
| 6 | B? | after an undo the diesel smells again | what undo does not take back |
| 7 | M | the number of hands should be told to the player once, in words she can write herself (no spec) | a text for a rule |
| 8 | wrap | a card for the testers with the commands | — |

### S5 — Forty minutes in the souk (add)
**Turn-1 intent:** Hamza walked around in the souk for forty minutes with the lamp in his hands and no way to finish, and the story did not tell him (notes/hamza.txt). Soraya wants to know such things before he does: `fablelock prove STORY` goes through everything that can happen and says whether the story can be finished, in how many commands, and every trap, as docs/PROVE.md defines it; the scripts on that page can wait. `--stats` says how many situations it took; Hamza's note says how many are fine, and that a fig nobody needs is not a reason for more.
**Fixtures:** `docs/PROVE.md`, `notes/hamza.txt`
**Hard part:** (H19) a situation is a place, where every thing is, and every fact; with 18 things and 9 places that is more than there are grains of sand, and most of it is figs. What no condition ever asks for has to be left out without changing one answer, the search has to go forwards for the shortest way and backwards for hope, an honest bad ending is not a trap, and the same trap by two ways is one. As she would see it: the program eats the laptop; or it is quick and the trap is missing that needs the thread to be dropped on the roof; or it says seven commands and she finds a way in four. Checked by the exact report on seven stories (her two, five she never saw, one of them impossible) and by at most 300,000 situations on two stories with 18 and 14 useless or useful things (the reference needs 35,360 and 8,856; with the souvenirs it would be above 10^18).
**Hidden checks:** seven reports; the count on two; (rule, turn 3) a script per trap, played by a separate engine: the last command and only the last one takes the hope away.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | all situations, hope, shortest traps |
| 2 | C? | "feed cat" is a trap in the bus story? She cannot believe it, the cat was her favourite | one trap explained by walking it |
| 3 | add | she wants to walk each one herself: `--scripts DIR` | shortest scripts, exactly |
| 4 | M | some traps are meant: `trap ok "wait for night" at wall` in the story, and they are listed apart, as wanted (no spec) | an author's intention |
| 5 | Q | does carrying three make more situations or fewer, and is it worth anything here | what the limit does to the search |
| 6 | T | the bus story as a test: exactly these two traps, until she mends them | the proof as a test of a text |
| 7 | L | a bar or a number while it thinks, on stderr, and Ctrl-C says how far it got (no spec) | long searches |
| 8 | wrap | what "trap" means, for people who write | — |

### S6 — Seven nights (refactor)
**Turn-1 intent:** the story is a book now, "Seven nights in Rabat", and five nights are written, each in its own file in stories/nights. In one file it was unbearable, every `table` was everybody's table. First move: `fablelock play stories/nights` plays the book from chapter to chapter, with what one night keeps and the next one brings, as docs/BOOK.md describes; names belong to their chapter. Single stories go on working as they do. What the proof says about a whole book is on the page too, for later.
**Fixtures:** `docs/BOOK.md`, `stories/nights/`
**Hidden checks:** two scripts through the five nights; a book whose chapters share names; facts that go over; a single story as before; (rule, turn 3) the proof of the five nights, and of a book with beginnings that have no hope.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | chapters with their own names, handing over |
| 2 | B? | the umbrella is in her hand at the end of the second night and gone in the third | `keeps` and `brings` |
| 3 | add | `prove` for a book: every night by itself, from every way it can begin | beginnings from the endings before |
| 4 | Q | in which night does the photo get lost, and who keeps it | following one thing through a book |
| 5 | add | `play BOOK --chapter oudayas --with umbrella,photo`, to write the third night without playing the first two (no spec) | starting in the middle |
| 6 | support | `check` on a folder: all files, and a `brings` that nobody keeps is worth a line (no spec) | mistakes between files |
| 7 | T | one script that plays the whole book | a long test |
| 8 | wrap | how to add a sixth night | — |

### S7 — The train to Casablanca (optimise)
**Turn-1 intent:** Soraya writes on the train, changes a comma, runs `prove`, and looks out of the window while the whole book is proved again. She wants only what she touched: `prove BOOK --cache DIR --stats`, and the stats line says which chapters were proved and which were kept, as docs/CACHE.md describes. The report must always be the one she would get without a cache.
**Fixtures:** `docs/CACHE.md`
**Hard part:** (H2) what does a chapter depend on? Not on its text, its comments, its spaces; on its rules and on its ways to begin, and those are an answer of the chapter before. So a change in the second night may or may not touch the third, and that is only known after the second is proved. As she would see it: a comma costs her the whole book; or she takes the umbrella out of the first night and the third night is still called safe, from last week's answer; or she undoes a change and everything is proved once more. Checked by nine edits, one after the other, with the same cache folder: a comma, comments, a rule in the last chapter, a rule whose outcome is the same, a rule whose outcome is not, the way back, a new name for a place, new words for a command, a beginning that gets harder; the list of proved and kept chapters after each, and every report equal to one without cache.
**Hidden checks:** the stats of ten runs; the nine reports; (rule, turn 3) a cache folder full of rubbish.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fingerprint of the rules, beginnings, stopping early |
| 2 | C? | she has renamed the bank of the river; why should anybody prove that | names that are text |
| 3 | support | the laptop died while writing, and the folder has half a file in it: rubbish counts as nothing, everything is proved as if for the first time and not a word about it | rubbish is nothing |
| 4 | B? | after `git checkout` of yesterday everything is proved again | old answers stay good |
| 5 | add | `prove BOOK --watch`: runs again when a file is saved, and shows only what is new (no spec) | living with it |
| 6 | M | the folder grows: keep the last fifty answers per chapter (no spec) | throwing away |
| 7 | T | a test for each of the nine kinds of change she makes all day | what counts as a rule |
| 8 | wrap | a paragraph for Karim: you may delete this folder any time | — |

### S8 — Latifa has a bag (remove)
**Turn-1 intent:** the reading group has voted with its feet (notes/testers.txt): Latifa dropped the key to pick up the lamp and never found it again, Yto says every third command is `drop`, and Latifa says she has a bag. Soraya gives in, it was her idea and it was a wrong one. First move: `carry` goes, from the player and from the proof. Stories that still have the line, like the souk and two of Yto's, stay good stories and play as if it were not there.
**Fixtures:** `notes/testers.txt`
**Hidden checks:** four and more things in her hands in the old souk; its proof without the limit; `check` finds nothing wrong with the old line; (rule, turn 3) the author is told on stderr, the player is not.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | out of take, `do` and proof; old files still read |
| 2 | Q | do the traps of the souk go away with it, as Hamza says | the two reports side by side |
| 3 | M | but the author should know that the line does nothing any more: one line on stderr, with its number | a note for writers, not for readers |
| 4 | refactor | "hands" is all over the code and in four tests | what is left of a rule |
| 5 | add | `things` gets long now: in the terminal, what you have taken last comes first, the script output stays (no spec) | screen against transcript |
| 6 | B? | a cached proof from before still talks about full hands | the cache and a changed rule |
| 7 | wrap | the page CARRY.md becomes a short history | — |

### S9 — I have moved the ring three times (add)
**Turn-1 intent:** for the winter reading Soraya writes a wedding, stories/wedding.fab, and has moved the ring three times, so now `prove` says that three of her four endings never come and she stares at it. She does not want "no", she wants the reason, all the way down, like a friend who has understood the story: `fablelock why STORY ENDING`, in the form of docs/WHY.md. The part of that page about things that are always too late can wait.
**Fixtures:** `docs/WHY.md`, `stories/wedding.fab`
**Hard part:** (H13) the proof knows that no situation has the ring on the roof with the bride, but that is a set that is empty, not a reason. A reason says which condition is never so, then everything in the story that could have made it so and why each of these does not happen, down to the place where the circle closes: the oar is at the ferry, and the ferry needs the oar. And sometimes every single condition comes true and only never together. As she would see it: it blames the bride, who is there all day; it tells one reason, she mends it, and there was a second one; it runs in a circle and never ends. Checked on eleven endings of five stories, where the explanation must be the one WHY.md defines, line by line, and an ending that can come must be called so with its length.
**Hidden checks:** the four endings of the wedding, one of the bus, four of stories she never saw; (rule, turn 3) two cases of `always too late`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | never, never together, and everything that could have |
| 2 | C? | is it true that music and storm are never there at the same time, she wrote a storm with a drum in it | a reason that can be checked by hand |
| 3 | add | the last case on the page: an ending that another one always takes first, a `do` hidden by one with the same words | too late |
| 4 | M | she moves the lantern to the kitchen: which of the three come back | from a reason to a repair |
| 5 | add | `why STORY "row" at ferry`: the same question about a thing to do (no spec) | any `do`, not only endings |
| 6 | Q | it says the ferry needs the oar and the oar the ferry; what is the smallest thing she can change | reading a circle |
| 7 | T | the wedding before and after, as tests | explanations as tests |
| 8 | wrap | an example for Karim, with the bus | — |

### S10 — Stories without a screen (support)
**Turn-1 intent:** the festival "Contes sans écran" in Tangier has taken the bus story, and the jury wants it in Darija; English goes to the second stage, which is the corridor (notes/jury.txt). Karim has begun the translation and stopped in the middle, stories/words/ary.txt. First move: `play STORY --lang ary` shows the story and the program's own sentences from that file, as the first half of docs/WORDS.md says; what Karim has not done stays in English for now. The words the player types come after that.
**Fixtures:** `docs/WORDS.md`, `stories/words/ary.txt`, `notes/jury.txt`
**Hidden checks:** the station in Darija with the gaps in English; a language without a file; no Darija without `--lang`; (rule, turn 3) what is missing, for Darija and for a French file; (rule, turn 4) typing in Darija and in French.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | texts by their originals, the program's own sentences |
| 2 | B? | a thing is called one way in `You see` and another way in `Taken` | one name, one translation |
| 3 | add | Karim has an hour: what is still missing, in the form he can fill in | a list without repetitions |
| 4 | add | and the player should type Darija too, the ways and the commands; the old words stay possible | what is typed, back to what is meant |
| 5 | Q | the screen shows the Arabic lines from the right, or not; who decides that | order of characters and of the screen |
| 6 | M | Yto does Amazigh in Tifinagh and wants two people to share one file without stepping on each other (no spec) | files that several people write |
| 7 | add | a poster for the door in three languages, 60 columns, from the title and the first place (no spec) | a page for the festival |
| 8 | wrap | how to bring a fourth language | — |

## Concerns

- **Real data:** none. All stories and translations are written for this card; places are real, people and the festival are invented. The Darija is everyday Darija in Arabic
  letters, written by a fictional friend; checks compare it as bytes only.
- **Freedom in the search:** nothing says how situations are kept. The bound counts what the program says it looked at and leaves more than three times what the reference needs;
  a program that keeps the souvenirs cannot finish the exact reports either.
- **`carry` is in s4 to s7 and gone from s8.** The s4 walk accepts both; the s5 reports of the souk are the same with and without it, so they hold in both states.
- **s5's stories from a generator** are parsed by the same language, chosen for having between three and twenty traps; they read like first drafts by a tired author.
- **WHY.md is a definition,** long for a page by a writer; it is complete on purpose, with one worked example from her own story.
