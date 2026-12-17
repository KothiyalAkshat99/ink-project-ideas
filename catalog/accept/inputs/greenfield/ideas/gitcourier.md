# gitcourier — git that takes the boat (Go)

**Status:** more50 card #10 · **Domain:** replication without a network, version control, safe writing on bad media · **Depth:** 5/5 ·
**Platform:** one Go program, also under the name `git-remote-courier`, next to an ordinary git; sticks are folders; one terminal screen that can be played from a file of keys · no network, no windows ·
**Hard milestones:** H7@s3, H4@s5, H18@s7, H16@s9

**Persona:** Pita Fonoti, 43, he, Apia (Samoa). Pita looks after the computers of thirty schools on four islands for the Office of Island Schools (invented), alone, with a van and a ferry timetable that he knows by heart. Teachers write the lessons, he keeps them in git, and what is new travels on USB sticks, in shirt pockets, because the schools have a phone and no line.
He is patient in a way that younger people take for slowness: he says what he needs, waits for Friday, and looks at it again. He writes in full sentences, asks one thing at a time, thanks for it, and takes the blame when somebody else has broken something. He has known git for ten years from outside and Go since the winter. He is weak at one thing: **what has been sent has
arrived, for him.** He put it into Sefo's hand himself. That the stick lay in the boat for a month, or that half a letter was on it, he finds out weeks later, from somebody who was too polite to say so.

**Why now:** Reading 3 exists four times. Two schools corrected the same lesson, the stick from Manono came back with an empty file, and nobody can say which island has what.

**Why not something that exists:** `git bundle` puts commits into a file, and then one has to know by heart what the others have already; git-annex and file synchronisers want to see both sides at the same time. gitcourier is made for letters: it remembers what the others have said, passes their news on, and everybody ends with the same commit without ever having met.

**Place, concretely:** (1) Four sticks, a ferry, a bus, a boat on Tuesdays and Fridays and a canoe that waits for the passage in the reef: news go around corners and are weeks old (s3, s7, s10). (2) Sefo hoots, and the stick is pulled out with the light on (s5). (3) The power fails in Apolima, the clock there says 2001, so no date may decide anything (s1). (4) Exams go to all islands a week before,
on sticks that lie on tables; the password is said over the radio (s6).

## Stack

Go 1.27, standard library only, `go build -o bin/ ./cmd/...`, `go test ./...`. The `git` of the machine does packs, merges of trees and repositories. No modules from outside, no network.

**Hand-written, the core:** letters and how they are passed on, joining that gives the same id everywhere, writing that survives the boat, what is missing at somebody whom one can not ask, two formats on one stick, a search through a timetable. Encryption comes from Go's library.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Go without modules; git is on the machine |
| Assets | PASS | hand-written pages and lessons, a git bundle, small sticks written by earlier versions of the reference; below 1 MB |
| Testable | PASS | a tool plays schools, sticks and boats with real repositories; what has to hold (the same commit everywhere, nothing lost, nothing readable) needs no reference |
| jade | PASS | go, git, python3 |

## Product thinking

**Vision.** A teacher puts a stick in, waits for a line, and pulls it out. At the end of term thirty schools have the same lessons, and everybody's corrections are in them.

**Who uses it.** Pita every day; Losa in Manono, who reads what has come and says thank you; teachers who know `visit` and nothing else; a few who know git; Sefo, who carries it; the music school, later.

**Core model.** `Stick` (a folder that may vanish at any step), `Letter` (what one school says, about itself and about others), `News` (the newest word of each school, with its number), `Join` (heads, in an order that everybody has), `Known` (what somebody has said that he has), `Sealed`, `Form` (1, 2, one day 3), `Timetable`.

**Planted clashes.**
- **X1 (s1 → s3): a letter is about its writer.** Then it is about everybody of whom he has heard, and numbers decide who is right.
- **X2 (s1 → s5): the old letter goes when the new one is there.** In which order, nobody asked, until Sefo hooted.
- **X3 (s1 → s7): the whole history is in each letter,** so it does not matter what the others have. With photos it matters, and "sent" is not "has".
- **X4 (s3 → s8): the stick says who was there.** A principal prints it.
- **X5 (s1 → s9): there is one kind of letter and one repository.** Then there are two of each, and a program in Apolima that will never hear of it.

**Done at month 10.** Letters that are whole or not there, small, readable for the old and the new, with everybody's news; lessons that are the same everywhere; an exam that nobody has seen; and an answer to "when will it be there".

**Prompt guards.** Letters, outputs and file names as in his pages; nothing is decided by a date; git does what git can; no own cipher; no network.

**Test surface.** `gitcourier send|read|look|open|stick|join|visit|news|clean|seal|unseal|publish|who|forget|wash|plan`, and git with `courier::PATH`.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | A letter from Salelologa (add) | — | send and read; look, tags, a new school |
| 2 | For those who know git (add) | — | the stick as a git remote, fetch and then push |
| 3 | Four sticks, six schools (add) | H7 | news are passed on, all end at one commit; two versions stay; a visit |
| 4 | Losa's screen (add) | — | what came with the stick, to read, and to say thanks |
| 5 | The boat does not wait (reliability) | H4 | pulled out at any moment; no room; cleaning |
| 6 | The exam in June (add) | — | sealed branches, a password per school, opened for all afterwards |
| 7 | Ten minutes at the wharf (optimise) | H18 | only what the others lack, by what they have said |
| 8 | No more visits (remove) | — | names go from sticks and letters; a drawer is washed |
| 9 | Two programs on one stick (support) | H16 | letter 2, several repositories, and the old program |
| 10 | When will it be there (add) | — | the timetable: arrival, knowing, the last moment |

Shape: from one letter to many schools (s1 to s4), the first bad day (s5), an exam (s6), then growth: photos, a wrong idea of his own, others who want to come along (s7 to s9), and last what he has done in his head for years (s10). Not `add`: s5, s7, s8, s9.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — A letter from Salelologa (add)
**Turn-1 intent:** Pita keeps the lessons of the island schools in git, and there is no internet between them, only USB sticks that travel by ferry. He wants `gitcourier`, in Go, so that a school puts its work on a stick and another takes it off. First move: `gitcourier send STICK` and `gitcourier read STICK`, as in "Writing" and "Reading" in docs/LETTER.md; lessons.bundle is his repository. Tags, looking at a stick and setting up a new school are in the same document and come after the first letter has arrived.
**Fixtures:** `docs/LETTER.md`, `lessons.bundle`, `notes/term-1.txt`
**Hidden checks:** his lessons from Apia to Manono; a second round with a clock that says 2001, a branch that is gone, a file that is not theirs; the form of the letters; mistakes; (rule, turn 3) look; (rule, turn 4) tags; (rule, turn 5) a new school.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a file with a pack in it, numbers instead of dates |
| 2 | Q | what does git do here, and what does the program do | — |
| 3 | add | look at a stick on any computer, also without git there | a letter read by its head |
| 4 | add | tags travel too, and nobody's tag is overwritten | two schools, one name |
| 5 | add | a computer in Safotu that has nothing yet: one command | — |
| 6 | T | the round from Apia to Manono and back as a test | — |
| 7 | wrap | four sentences for the teachers, no word of git | — |

### S2 — For those who know git (add)
**Turn-1 intent:** Ioane in Safotu and two others know git well and asked why they should learn other commands for it. Pita thinks they are right. First move: git can read from a stick by itself, `git clone courier::/media/usb`, `git fetch` and `git ls-remote`, with the program that git looks for, as in "Fetching" in docs/REMOTE.md. Writing with `git push`, and a short name for a stick, are in the document too; he would like to see a clone first.
**Fixtures:** `docs/REMOTE.md`
**Hidden checks:** clone, fetch of everything and of one branch, an empty stick, `read` after a fetch; (rule, turn 3) pushes, several at once, rejected, forced, taken away, to another's name; (rule, turn 4) names for sticks.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a conversation with git, line by line |
| 2 | B? | on his computer git says it does not know `courier` | where git looks for a program |
| 3 | add | `git push`: a letter, with what the last one had | a push is not a file copy |
| 4 | add | a name for a stick, in git and in gitcourier | — |
| 5 | C? | Ioane says that force is dangerous. Is it here? | who owns a branch |
| 6 | wrap | one page for the three who know git | — |

### S3 — Four sticks, six schools (add)
**Turn-1 intent:** a third school has begun, and Reading 3 exists four times. The sticks go around as people travel: Apia hears of Manono from Salelologa, weeks later, and a stick may bring news that are older than what one has. First move: "Passing on" and "Joining" in docs/SCHOOLS.md, so that after enough journeys, whatever their order, all have the same `main`, the same commit. When two have changed the same line, `join` says so for now; how both stay, and one command for teachers who do not want three, stand further down and come next.
**Fixtures:** `docs/SCHOOLS.md`
**Hard part:** (H7) nobody sees all. Two schools join the same two heads at the same time on two islands, and if their commits are not the same to the last byte, the next stick brings them together as two new ones, and so on. Old news arrive after new ones, by another way; a join of joins must not depend on who began; and a computer that died comes back under its old name with number 1. As he would see it: the histories grow by six joins a week, and nobody has written anything; Manono has Apia's lesson from March again; what Safotu wrote after the new computer came is nowhere. Checked by four terms with three to five schools, up to 110 random visits, lost sticks: at the end one commit everywhere, with every commit and every line that anybody wrote, and not many more joins than work; by two ferries that cross four times; and by a school whose computer dies.
**Hidden checks:** news over two corners and older ones after newer ones; three schools that join; ferries that cross; work that is not committed; a dead computer; four random terms; (rule, turn 3) both versions, two random terms in which all change the same line; (rule, turn 4) a visit, with names.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | an order that everybody has, without asking anybody |
| 2 | C? | Ioane says git makes other ids for the same merge on each computer. How can this work? | what an id is made of |
| 3 | add | two versions of a place both stay, as files that a teacher can open | no marks, no one who decides |
| 4 | add | `visit`, and on the stick who was there and when | three steps in one, and a list |
| 5 | M | Mele wants Apia's version to win always. No, he would not like that himself (no spec) | — |
| 6 | Q | after how many journeys does everybody have it | — |
| 7 | T | a term with random journeys as a test | — |
| 8 | wrap | a picture of who heard what from whom, for the wall in his office | — |

### S4 — Losa's screen (add)
**Turn-1 intent:** Losa teaches in Manono and has to see what came with the stick, and `git log` is not for her. First move: `gitcourier news`, a screen with the list of what is new and a commit with its files, as in "The list" in docs/NEWS.md, where `--keys FILE` plays keys from a file and prints the last screen, so that he can try it without sitting there. Opening a lesson to read it, and saying thank you so that it arrives, are the two other parts, and Losa has asked for them too.
**Fixtures:** `docs/NEWS.md`
**Hidden checks:** a list longer than the screen, names and titles that are too long, new and not new the next day, nothing at all; after joining; (rule, turn 3) files, a picture, one that is gone; (rule, turn 4) thanks over two islands.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a list in 72 columns, and what one has seen |
| 2 | M | newest first, or first those she has not read? newest first, she says (no spec) | — |
| 3 | add | open a lesson and read it | a file as it was then, long lines |
| 4 | add | thanks, in her own words, to somebody three islands away | something small that travels like the rest |
| 5 | B? | Losa sees a lesson that she has written herself, with a star | it has been thanked for |
| 6 | support | it should also be usable on the old screen in Apolima: 24 lines, no colours (no spec) | — |
| 7 | wrap | the keys on a card that can be put next to the keyboard | — |

### S5 — The boat does not wait (reliability)
**Turn-1 intent:** Sefo hooted, Losa pulled the stick out, and in Apia there was a letter with 0 bytes and the old one was gone: three weeks of work that nobody saw, notes/boat.txt. sticks/manono-wharf is that stick. They will go on pulling it out. First move: "A letter is whole or it is not there" in docs/PULLED.md, for everything that writes on a stick or reads from it, with `COURIER_PULL` to try it at each step. A stick without room, and cleaning up what is left on old ones, are in there too, for afterwards.
**Fixtures:** `docs/PULLED.md`, `notes/boat.txt`, `sticks/manono-wharf/courier/apia.1.letter`, `sticks/manono-wharf/courier/manono.8.letter`, `sticks/manono-wharf/courier/safotu.1.letter`
**Hard part:** (H4) there is no moment at which two files change together, and on such a stick a name may be there without what is in it. The old letter protects until the new one is complete, so both have to lie there for a moment; the number is used as soon as somebody could have seen it; the repository must not know more than the stick; and whoever reads has to know for each letter whether it is whole, not only whether git likes the pack. As he would see it: the stick from Manono has nothing of Manono on it; one broken letter, and nobody can read the other five; two different letters with number 8 on two islands. Checked by pulling the stick out at the first, second, third ... thing until it goes through, three times with other sticks and sizes, each time also with the last file cut in half: another school finds the old or the new letter, the rest of the stick is untouched, the same command works afterwards, and no number is used twice.
**Hidden checks:** pulled at every step, with an old letter, without, with a large one, and then another stick with something new; git push; a letter with 0 bytes, with one wrong byte, files that are no letters; (rule, turn 3) no room; (rule, turn 4) cleaning.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | an order of steps in which nothing is ever missing |
| 2 | Q | the light on the stick was still on; what would help her to see when it is finished | an honest answer about caches |
| 3 | support | an old stick full of music: say it before anything is written | — |
| 4 | add | `clean`, for what is left | what may be thrown away, and what is the only one |
| 5 | C? | "each step", how many are that for her letter? show the list | — |
| 6 | T | all steps as a test, quick enough to run every time | — |
| 7 | wrap | what he tells Losa; it was not her | — |

### S6 — The exam in June (add)
**Turn-1 intent:** the June exam has to be on all islands a week before, and nobody may read it; last year a stick with it lay in the ferry's café. First move: `seal` and `unseal` for a branch with one password, "Sealing" in docs/EXAM.md: what is sealed leaves the house only encrypted, with what Go's library has, and other schools carry it on without being able to look. A password for each school, and how the exam becomes an ordinary branch after the day, are the two other sections; the first trial is next Tuesday with one.
**Fixtures:** `docs/EXAM.md`
**Hidden checks:** nothing of the exam in any object of any letter, not its titles either; wrong and right password; passed on by a school that has opened it; changed after sealing, sealed twice; (rule, turn 3) one password each; (rule, turn 4) published.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | what must not travel, in every letter from now on |
| 2 | Q | somebody finds the stick and has all weekend and a fast computer | what a password is worth |
| 3 | add | a password for each school, the exam only once in the letter | one key, many doors |
| 4 | add | after the day: open for all, and the sealed one goes | — |
| 5 | C? | show him that it is not in there; he does not read code for this | a proof one can look at |
| 6 | M | the password should be in Samoan and easy to say over a bad radio: his business, four words (no spec) | — |
| 7 | wrap | what the principals have to do on the day, in five lines | — |

### S7 — Ten minutes at the wharf (optimise)
**Turn-1 intent:** teachers have put photos into the lessons, each letter has 60 MB now, and the computer in Apolima needs twenty minutes for one while the boat stays for ten. First move: a letter has only what is missing at those for whom it is, as in "Only what is missing" in docs/ROOM.md, with `--to`, `--whole`, and the size that he has written there. What somebody has is what he has said, and it may have come around two corners three weeks ago. A table of who knows what, and Falealupo, which has been closed since the cyclone, come after that.
**Fixtures:** `docs/ROOM.md`
**Hard part:** (H18) the other side can not be asked, it can not even be looked at. What one has put on a stick says nothing; what somebody had in March he still has; and his word may be in the letter of a third one. A letter for two schools builds on what both have, and a school of which nobody has heard gets one it can not use, and has to say so in peace. As he would see it: the blue stick fell into the water, and since then Manono can not read anything; for one corrected word all photos travel again, because the news came by Salelologa and not from Manono; the new school gets an error in English from git. Checked in bytes against what `git pack-objects --thin` makes of exactly what is missing, at most three times that and 2000 bytes: after one journey, with news over a third school, for two schools at once; after a lost stick; and by another random term in which nothing may be missing at the end.
**Hidden checks:** seven letters by size, one for a school that has read and not joined; a lost stick; a new school that is unknown, hears, answers; a random term with small letters; pulled out once more; (rule, turn 3) who; (rule, turn 4) forgotten, and back.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | to know what somebody has, from what he has said |
| 2 | C? | he gave the letter to Sefo himself, so why send it again? | sent is not arrived |
| 3 | add | `who`: each school, how far behind, by its own word | — |
| 4 | add | `forget`: one that is silent holds up everybody | a word that also has to travel |
| 5 | Q | how small is it for Apolima now, in bytes and in minutes | measured on his lessons |
| 6 | L | the first letter to a new school stays large: can it be two sticks? not now (no spec) | — |
| 7 | T | the lost stick as a test | — |
| 8 | wrap | when to use `--whole`, in one sentence | — |

### S8 — No more visits (remove)
**Turn-1 intent:** the principal in Safotu printed the list of visits from the stick and hung it on the staff room door, with two marked as late; since then nobody there puts the stick in, notes/principal.txt. It was Pita's own idea. First move: "Gone" in docs/VISITS.md: `visit` and `send` write no names and no times of people on a stick any more, in no file and in no letter, and what is there from before is not shown and not passed on. The drawer with nineteen old sticks, and a way to see where a stick has been without anybody's name, are for when nothing new is written.
**Fixtures:** `docs/VISITS.md`, `notes/principal.txt`, `sticks/from-the-drawer/courier/visits.txt`, `sticks/from-the-drawer/courier/apia.4.letter`, `sticks/from-the-drawer/courier/manono.4.letter`, `sticks/from-the-drawer/courier/safotu.4.letter`
**Hidden checks:** visits, letters and news without names, the old file away; news that came with names go on without; (rule, turn 3) sticks washed, the letters whole and the same to the byte otherwise; (rule, turn 4) ways without names.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | everywhere a name has got to in five months |
| 2 | Q | the names of those who wrote the lessons are in git; is that the same thing | a difference he has to explain |
| 3 | add | wash the drawer | changing a letter and leaving it right |
| 4 | add | `look --ways`: schools and numbers | what he really wanted to know |
| 5 | M | delete it from the old program's memory too? it does not reach that far (no spec) | — |
| 6 | wrap | a letter to the teachers in Safotu, short, he signs it | — |

### S9 — Two programs on one stick (support)
**Turn-1 intent:** the music school wants to come along with its songs, so a stick has to carry several repositories, and that needs a new kind of letter. But the program travels with the same ferry, and Apolima will have the old one until August. First move: letters 2 for those who can read them and letters 1 for those who can not, side by side, as in "Letter 2" and "The old program" in docs/TWO.md; sticks/february is one from before. Looking, cleaning and washing with more than one repository, and letters of a kind that does not exist yet, come when Apolima can read its letters.
**Fixtures:** `docs/TWO.md`, `sticks/february/courier/apia.2.letter`, `sticks/february/courier/manono.2.letter`, `sticks/february/courier/safotu.2.letter`, `sticks/february/courier/visits.txt`
**Hard part:** (H16) the old program can not be told anything; it sees one folder, one kind of first line, and silence. So the new one has to know of everybody what they can read, from news that are weeks old, and write for the weakest of those for whom it writes; there are two places for one school's letter, and only one of them may be filled; and letters of four ages are still under way, without sums, without `has`, with names. As he would see it: Apolima says "no letters", and the stick is full; after the first new school all others get nothing; two letters of Manono, and the older one is read; a letter from February is broken. Checked with sticks written by the program as it was after s1, s3, s5 and s7; by a reader that only knows the old documents, before and after Apolima has been heard of; and with the stick pulled out between the two places.
**Hidden checks:** four old sticks, read, joined and answered; both kinds on one stick; what is known from news; pulled; (rule, turn 3) songs, posters, look, clean; (rule, turn 4) a letter 3.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | a format that depends on who will read it |
| 2 | Q | when can letter 1 go for good | when the last one has spoken, and how he sees it |
| 3 | add | the songs, the nurses' posters, and commands that see all | a name in front of everything that had none |
| 4 | support | a letter from tomorrow: say it, leave it, go on | what he would have liked the old one to do |
| 5 | B? | Apolima has the new program since Monday, and still gets letter 1 | nobody has heard of it yet |
| 6 | T | a stick from February in the repository, as a test | — |
| 7 | wrap | a label for the sticks: what is on them, for whom | — |

### S10 — When will it be there (add)
**Turn-1 intent:** principals ask Pita when something will be there, and he works it out in his head, with the ferry, the bus, Sefo and the canoe, and forgets the holidays. First move: `gitcourier plan FILE --from apia --at TIME`, "When does it arrive" in docs/FERRY.md, with notes/ferry.txt: for each school the moment and the way. When he himself can know that it has arrived, and the last moment at which an exam has to be ready, are the other two questions in the document, and he asks them in that order too.
**Fixtures:** `docs/FERRY.md`, `notes/ferry.txt`
**Hidden checks:** his timetable around Independence Day and three others, with trips over midnight, days off and several ways at once; (rule, turn 3) when it is known; (rule, turn 4) by when.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | the earliest arrival, with waiting, and the shortest way among equals |
| 2 | B? | for Apolima it says the tenth; he would have said the third | Sefo does not go on the holiday either, and the canoe waits a week |
| 3 | add | and when do I know? | a letter back, by any way |
| 4 | add | and until when can Mele still write? | the same question from behind |
| 5 | M | the canoe does not go when the wind comes from the north; he puts that in by hand (no spec) | — |
| 6 | support | print June for the wall, all schools, each day (no spec) | — |
| 7 | T | the ferry around the holiday as a test | — |
| 8 | wrap | he thanks; what would be next, if there were a next winter | — |

## Concerns

- Everything exact (letters, joins, outputs, screens) is in his pages. Where a program may be right in another way (how a pack is made, how often it joins on the way), the checks look at what has to hold, not at bytes.
- The random terms start many git processes; they take a minute or so.
- AES-GCM and the rounds of PBKDF2 are in the document, but the checks only see that nothing is readable, that a wrong password does not open, and that two seals differ. The reference uses a stand-in, because Python's library has no AES.
- Sticks are folders here. What a real USB stick does when it is pulled out is imitated: everything after a moment is missing, or the last file is cut.
