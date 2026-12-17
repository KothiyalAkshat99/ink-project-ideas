# magpie — finds anything in twenty years of her own notes (Go, standard library, terminal)

**Status:** more50 #24 · **Domain:** search, personal archives · **Platform:** Go command line and terminal; no network, no windows · **Hard milestones:**
H14@s3, H4@s5, H17@s7, H18@s9

**Persona:** Anahit Petrosyan, 57, she, Yerevan. Twenty-six years a journalist, first on a typewriter with Cyrillic letters, then through the winters without power, then for a
paper that closed; at fifty she learned to program from her nephew's books and now maintains other people's websites for money and her own past for herself. She thinks in stories:
every request begins with who said it and what was on the table. She never remembers a file name, always a detail. She is exact about people and what she promised them, generous about
everything else, and weak where programs meet bad luck: that something could stop halfway, or leave a copy in a place she forgot, occurs to her afterwards.

**Why this tool:** there are twenty years of notes in three languages, in Armenian, Cyrillic and, from the years of the first telephones, Armenian in Latin letters. `grep` finds what one
typed and she does not remember what she typed. The search on her laptop finds nothing Armenian with endings, and it keeps its own copies of everything where she cannot look.

**What exists:** Recoll (GPL) and ripgrep (MIT) search files, Bleve (Apache 2.0) is an index library in Go. None makes Երևան, Ереван and Yerevan one word by rules she can read and change, and none
can promise a source that nothing of his is left on the disk, which she can check with grep.

## Stack

Go 1.27, standard library: `unicode`, `encoding/binary`, `crypto/sha256`, `os`, `sort`, `testing`. Hand-written: the old letter sets, the keys, the index files and their updates, the question
language, the screen. No `golang.org/x`, nothing fetched.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | go only |
| Assets | PASS | 298 notes, two sets of disks and a small second folder by a seeded script; the newspaper is made when needed |
| Testable | PASS | points, order and the screen are fixed by her pages; a second program stops the index at every step, greps the store and counts bytes read |
| Reachable | PASS | `gen/refmagpie.py` with a plain store of five files passes every check; nine deliberate mistakes are caught (list under Concerns) |
| Size | PASS | under 1 MB; a check with 20,000 pieces takes about 15 s in Python |

## Assets

See `assets/magpie/ASSETS.md`. Her folder: `docs/` (one page per topic, they arrive with their session), `notes/` (by year), then `floppies/`, `keys/`.

## Product thinking

**Vision.** She types what she remembers, in the letters that are on the keyboard, and the story is there; and what she promised to forget is gone.

**Core model.** `Note` (path, title, date, source, text), `Key` (what a word is compared by), `Store` (files she can grep; one complete state at any time), `Question` (words, phrases, years,
source, folder), `Result` (points, order), `Forgotten` (fingerprints, no names).

**Planted clashes.**
- **X1 (s1 → s3):** words are compared as written; now one word has four spellings, and "begins with" has to hold for keys.
- **X2 (s1 → s5):** the store is written in place, because nobody thinks of stopping in the middle.
- **X3 (s4 → s7):** `recent` keeps three lines of each answer, which she asked for, and that is the drawer a forgotten source is still in.
- **X4 (s5 → s7):** an unchanged note is taken over from the old store; a forgotten one must not be, and the reason may not say whose it was.
- **X5 (s5 → s9):** one file that is read whole was the easy way to be safe; with twenty thousand pieces it is the slow way.

**Done at month 10.** Every note she has, found by any spelling, in her notes and the newspaper together, after any crash, with nothing left of those who asked.

**Prompt guards.** Go standard library only, no internet. No page, no window, nothing that keeps running in the background. The store stays readable with grep.

**Test surface.** `magpie index NOTES --store S`; `find --store S [--store S2] QUERY [--limit N --stats]`; `recent` (s4 to s6); `browse --store S [--keys F --dump F]`; `forget|remember --store S --source NAME`;
`like --store S NOTE [--limit N]`. `MAGPIE_STOP_AT=k` (exit 75).

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Mher and the bread** (add) | — | Anahit was a journalist in Yerevan for twenty-six years and has all her notes as text files, in Armenian, Russian and English. She remembers stories, never file names: there was a Mher, and something with bread. She wants a small program in Go, standard library only, called `magpie`, that she can ask. First thing: `magpie index notes --store store` and then `magpie find --store store "Մհեր հացը"`. What a word is, how the points are counted and what is printed stands in docs/FIND.md. | excerpts; near words | `docs/FIND.md`, `notes/1993/mher-hats.txt`, `notes/lists/questions.txt` |
| 2 | **The floppy disks** (support) | — | her nephew found a drive that still reads floppy disks, and on three of them are notes from 1994 to 1999, thirty-six in all. In the editor they are rows of little boxes: one set from the Russian typing pool, one from the office with Windows, one in the Armenian letters of a program nobody remembers. She has put a `letters.txt` next to each. docs/OLDLETTERS.md says what can stand in it and has the Armenian table. `magpie index floppies` should read them as what they are; the files themselves stay as they are. | guessing a letter set by what it yields; careful conversion | `docs/OLDLETTERS.md`, `floppies/disk-1`, `floppies/disk-2`, `floppies/disk-3` |
| 3 | **One word, four ways to write it** (add) | H14 | there is a message from Tamar, from the summer of 2003, about the village, the apricots and the Khachatryans, and she could not find it. Of course not: the phone had no Armenian letters, so it says Jrvezh and not Ջրվեժ, and Vardan wrote about a Хачатрян. She does not remember how she spelled anything, so every spelling has to find all of them. She sat down and wrote the rules, docs/LETTERS.md, step by step; `find` should go by these keys from now on, the rule about longer words included. | her own equals; explaining a match; judging the rules | `docs/LETTERS.md`, `notes/2003/sms-from-tamar.txt`, `notes/2003/vardan-mina.txt` |
| 4 | **Asking better** (add) | — | "Երևան" finds sixty notes and she sits there scrolling. What she remembers is more than words: Nina said exactly "хлеб по карточкам", and it was that winter, after November and before the spring. docs/QUERY.md has the little language she would like for `find`. First the phrase in quotes and the years and months with two dots, alone or together with words; the rest of that page after she has used it for a day. | exclusion; fields; notes over time; a list that is kept | `docs/QUERY.md`, `notes/1993/nina-chernila.txt` |
| 5 | **The laptop dies** (reliability) | H4 | the laptop is as old as her grandson and went black on Tuesday, in the middle of `magpie index`. Since then `find` shows some notes twice and others not at all, and she deleted everything and began again. She indexes every evening now, because she is still typing in the paper notebooks, and it reads all of them every time. docs/CRASH.md has both: bring the store up to date with only what is new, changed or gone, and survive stopping at any moment. She put a way to try it into the page, `MAGPIE_STOP_AT`. | checksums and repair; small updates | `docs/CRASH.md` |
| 6 | **Leafing through** (add) | — | typing a command, reading a path, opening an editor: that is not how one remembers. She wants to sit in front of it and type, and the list gets shorter with every letter, and under it stands how the chosen note begins where the word is. docs/SCREEN.md describes it line by line: `magpie browse --store store`. Her nephew says that nobody can test such a thing, so it can also take the keys from a file and write down every screen, `--keys` and `--dump`, keys/morning.txt is her usual morning. | collecting for an article; narrowing instead of asking again; layout by numbers | `docs/SCREEN.md`, `keys/morning.txt` |
| 7 | **A promise** (remove) | H17 | Vahagn Zohrapyan, who told her about the power station and made her promise, has died, and his sister asks that nothing is left. She will burn the paper. docs/FORGET.md says what the computer has to do: `magpie forget --source`, gone from every list and from the disk, so that she can check with grep, and not back when she indexes again before the files are burned. And while thinking about it she found a drawer she had forgotten herself: `magpie recent` keeps the first lines of what was found. That goes altogether, for everybody. | mentions, one by one; undoing without a trace list; a statement one can check | `docs/FORGET.md` |
| 8 | **This reminds me of something** (add) | — | it is the seventh of December, she is reading the note about the empty chair, and she knows there was somebody else who told it like that, a driver or a fisherman. No word to search for. docs/LIKE.md is her idea of it: a word that stands in few notes is worth much, one that stands everywhere nothing, and two notes are as close as the words they share. `magpie like --store store 2007/empty-chair.txt` should give the five closest, not from the same person, she knows that one already. | explaining closeness; threads through the archive; length | `docs/LIKE.md`, `notes/2007/empty-chair.txt` |
| 9 | **The newspaper** (optimise) | H18 | the paper she worked for gives her its archive, twenty thousand pieces, and there is only room for the store on the disk in the cupboard, at the end of the neighbour's network cable. A name that appears four times, together with Yerevan, takes a minute, and she could hear the disk read everything. docs/ARCHIVE.md has what she worked out with her nephew: how many bytes one question may read from the store, with `--stats` to see it, and the size of the archive must not matter. All answers stay as they are. | years and counts beside the lists; packing lists; building in parts | `docs/ARCHIVE.md` |
| 10 | **Both together** (refactor) | — | now she has two stores, her own and the newspaper's, and asks everything twice. The best thing would be to see her note from that evening next to what the paper made of it the next morning. So `find` should take several stores at once and give one list, as docs/BOTH.md says, first part, down to the pieces that are in both. The program was written for one store and it shows everywhere, so she would rather have that put right than a second loop around it; `browse` and `like` will want the same. | a promise across stores; comparing notes and print; a missing store; one joining for all | `docs/BOTH.md` |

Shape: one folder and one question; then the disks from the drawer; then the letters, her own problem and the first hard beat; better questions; the night the laptop died; a screen; a funeral and
a promise; a pleasure; the newspaper that is a hundred times as big; and both together.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Mher and the bread (add)
**Turn-1 intent:** Anahit was a journalist in Yerevan for twenty-six years and has all her notes as text files, in Armenian, Russian and English. She remembers stories, never file names: there was a Mher, and something with bread. She wants a small program in Go, standard library only, called `magpie`, that she can ask. First thing: `magpie index notes --store store` and then `magpie find --store store "Մհեր հացը"`. What a word is, how the points are counted and what is printed stands in docs/FIND.md.
**Fixtures:** `docs/FIND.md`, `notes/1993/mher-hats.txt`, `notes/lists/questions.txt`
**Hidden checks:** eight questions on her notes and on another folder give the true lists: endings, the question sign inside a word, title points, order, a limit, short words, a note without a head.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | words, index, points and order |
| 2 | B? | ինչո՞ւ finds nothing although she writes it in every second note | signs inside words |
| 3 | add | a path tells her nothing, she has to see it: `find --show 2` prints under each note the two lines around the best place, where most of the words stand close together, with the words set off by « » (no spec) | excerpts |
| 4 | add | and when nothing is found she usually typed it wrong: suggest up to three words that are really in the notes and differ in one or two letters, with how many notes each has (no spec) | near words |
| 5 | Q | why is a word in the title worth five (explain only, it is her own rule, and she is no longer sure) | reading the page |
| 6 | T | tests with the eight notes she wrote by hand | unit tests |
| 7 | wrap | README: how to ask | — |

### S2 — The floppy disks (support)
**Turn-1 intent:** her nephew found a drive that still reads floppy disks, and on three of them are notes from 1994 to 1999, thirty-six in all. In the editor they are rows of little boxes: one set from the Russian typing pool, one from the office with Windows, one in the Armenian letters of a program nobody remembers. She has put a `letters.txt` next to each. docs/OLDLETTERS.md says what can stand in it and has the Armenian table. `magpie index floppies` should read them as what they are; the files themselves stay as they are.
**Fixtures:** `docs/OLDLETTERS.md`, `floppies/disk-1`, `floppies/disk-2`, `floppies/disk-3`
**Hidden checks:** questions in Russian and Armenian on her disks and on three others in all three sets; a folder inside with its own letters; signs and the last letters of the table; a byte that means nothing; how many were translated.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | three tables, nearest letters.txt |
| 2 | B? | on disk 3 every Ֆ is an Օ | the end of the table |
| 3 | add | on the fourth disk there is no `letters.txt` and she cannot tell them apart: `magpie letters FOLDER` guesses for each file which set it is, shows its first line in it and how sure it is, and writes nothing (no spec) | guessing a letter set by what it yields |
| 4 | add | she wants to keep them properly: `magpie clean floppies --to notes/old` writes them out as UTF-8 with proper heads, never over a file that is there, and says which one had letters that could not be read (no spec) | careful conversion |
| 5 | Q | why not simply guess always (explain only) | silent mistakes |
| 6 | wrap | README: old disks | — |

### S3 — One word, four ways to write it (add)
**Hard part:** a word has to lose everything that differs between three ways of writing it and keep enough to stay itself. The letters go through a table, pairs of letters have to be seen before single ones, in a fixed order,
signs and the ligature come first, and "begins with" must still hold afterwards. Anahit sees it fail as: Хачатрян from the road and the Khachatryans from the village never meet; Վարդուհի is found only when she types it in
Armenian; Erevan finds sixty notes and Ереван twenty-seven. The check asks eleven questions in one spelling where the notes have the others, with the points and the order of the whole list.
**Turn-1 intent:** there is a message from Tamar, from the summer of 2003, about the village, the apricots and the Khachatryans, and she could not find it. Of course not: the phone had no Armenian letters, so it says Jrvezh and not Ջրվեժ, and Vardan wrote about a Хачатрян. She does not remember how she spelled anything, so every spelling has to find all of them. She sat down and wrote the rules, docs/LETTERS.md, step by step; `find` should go by these keys from now on, the rule about longer words included.
**Fixtures:** `docs/LETTERS.md`, `notes/2003/sms-from-tamar.txt`, `notes/2003/vardan-mina.txt`
**Hidden checks:** HARD H14: Erevan and Ереван give the same 59 notes in the same order; Хачатрян, Ջրվեժ, hats, Վարդուհի, vardoohi, Մեծամոր and гюмри find every spelling, on two folders; three letters still find no longer words.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | keys, order of the steps |
| 2 | B? | Vardouhi is found and Vardoohi is not | pairs before single letters |
| 3 | add | Ծաղկաձոր and Цахкадзор do not meet, she knows, and Leninakan is Gyumri and Kirovakan Vanadzor: a file names.txt with lines of names that are the same, for one word or several, used in `find` without writing it into the store (no spec) | her own equals |
| 4 | support | why did this come: `find --why` says for each note which word as written stood for which of hers, with its key (no spec) | explaining a match |
| 5 | C? | `flour` finds notes about the third floor | strangers that meet |
| 6 | add | she wants to see where her rules are too wide: the keys under which the most different words stand, in all spellings with how often each, worst first (no spec) | judging the rules |
| 7 | Q | would a longer word list do it better than rules (explain only) | trade-off |
| 8 | wrap | README: letters | — |

### S4 — Asking better (add)
**Turn-1 intent:** "Երևան" finds sixty notes and she sits there scrolling. What she remembers is more than words: Nina said exactly "хлеб по карточкам", and it was that winter, after November and before the spring. docs/QUERY.md has the little language she would like for `find`. First the phrase in quotes and the years and months with two dots, alone or together with words; the rest of that page after she has used it for a day.
**Fixtures:** `docs/QUERY.md`, `notes/1993/nina-chernila.txt`
**Hidden checks:** phrases with and without words, months as ends of a range, a quote that is never closed; (turn 3) words and phrases left out; (turn 4) sources in any spelling and folders, all together; (turn 6) `recent` with a question asked twice (after s7: a refusal).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | positions, date ranges |
| 2 | B? | `1992-11..1993-02` misses everything from February | end of a month |
| 3 | add | now what she does not want: `-metro`, and `-"a phrase"`, as docs/QUERY.md says, and only exclusions is refused | exclusion |
| 4 | add | and who said it, and in which folder: `from:nina`, `from:"mher g"`, `in:2003/`, the same spelling rules for the names | fields |
| 5 | add | some stories she cannot name at all, only when: a calendar of the years in the terminal, how many notes per month as darker and lighter signs, for a question or for all, so that she sees where something happened (no spec) | notes over time |
| 6 | add | in the morning she wants to go on where she was: `magpie recent`, the last twenty questions with the first three lines of each, last part of docs/QUERY.md | a list that is kept |
| 7 | Q | why is `-metro` alone refused (explain only) | half a life |
| 8 | wrap | README: the question language on one page | — |

### S5 — The laptop dies (reliability)
**Hard part:** the store is several files that only make sense together, and the laptop can stop between any two writes. Then the program has to answer at once, from one complete state for every note, and the next `index` has to clean up what is lying
around without anybody telling it. Anahit sees it fail as: the note about Mher is there twice, once with the old text; after the crash `find` says nothing at all until she deletes the folder; the store is three times as big after a month. The check stops the program
before its first, second, third change and so on until it runs through, and after each stop asks nine questions, finishes the work, and asks them again.
**Turn-1 intent:** the laptop is as old as her grandson and went black on Tuesday, in the middle of `magpie index`. Since then `find` shows some notes twice and others not at all, and she deleted everything and began again. She indexes every evening now, because she is still typing in the paper notebooks, and it reads all of them every time. docs/CRASH.md has both: bring the store up to date with only what is new, changed or gone, and survive stopping at any moment. She put a way to try it into the page, `MAGPIE_STOP_AT`.
**Fixtures:** `docs/CRASH.md`
**Hidden checks:** HARD H4: a folder in two states, the update stopped at every one of its first 24 changes and then at wider steps, both ways: `find` works at once, every note once and as it was or as it is, and the next `index` ends in exactly the true state without leftovers; changed, new and removed notes found by what they say now; the line with the counts; the size of the store.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | one switch between two complete states |
| 2 | B? | after a stop and a new `index` the folder has files from three evenings | leftovers |
| 3 | add | the other way round: one letter in the store goes bad on the old disk, and she gets nonsense without a word; every part should know what it must look like, and `magpie check` says which notes are affected and puts them right from the notes (no spec) | checksums and repair |
| 4 | L | typing one line and indexing writes the whole store anew, and the disk light burns for a minute when the archive grows: write only a small piece for a small change, join the pieces from time to time, with all of docs/CRASH.md still true (no spec) | small updates |
| 5 | C? | "same: 298", but she changed a comma | size equal, content not |
| 6 | Q | and if she runs `index` in two windows at once (explain only, unless it is easy to refuse) | two writers |
| 7 | wrap | README: when it stops | — |

### S6 — Leafing through (add)
**Turn-1 intent:** typing a command, reading a path, opening an editor: that is not how one remembers. She wants to sit in front of it and type, and the list gets shorter with every letter, and under it stands how the chosen note begins where the word is. docs/SCREEN.md describes it line by line: `magpie browse --store store`. Her nephew says that nobody can test such a thing, so it can also take the keys from a file and write down every screen, `--keys` and `--dump`, keys/morning.txt is her usual morning.
**Fixtures:** `docs/SCREEN.md`, `keys/morning.txt`
**Hidden checks:** her morning and two other key files on two folders give the true screens: list, choice at both ends, scrolling, text from the first found word, the whole note and the way back, phrases and years in the typed line, keys that do nothing.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | screen from state |
| 2 | B? | after `back` she is at the top of the list again | state of the list |
| 3 | add | while reading she wants to mark: `keep` puts the note with the line she is on into a pile with a name, piles can be looked at and reordered, and a pile can be written out as one text with title, date and source under each piece (no spec) | collecting for an article |
| 4 | L | with every letter she types the screen waits half a second on the old laptop: look only at what can still be in the list when a letter is added, same screens (no spec) | narrowing instead of asking again |
| 5 | M | her eyes: a size with five notes instead of ten and the text in wider lines, and the found words must stand out without colours (no spec) | layout by numbers |
| 6 | Q | what happens to a word that is broken at 78 letters (explain only) | wrapping rule |
| 7 | wrap | README: the keys | — |

### S7 — A promise (remove)
**Hard part:** deleting a note is one line; the same words live on in the index, in the text kept for the screen, in old pieces, in lists made for comfort, in a file left by a stop in the middle, and in the list of those who are forgotten. And the next `index`
finds his files still lying there. Anahit sees it fail as: grep finds "quicksilver" in the store; he is back on Thursday evening; the file that remembers whom to forget has his name in it. The check searches every file of the store for every word, title, path, date, name
and key that only his notes had, right after, after the next index, and after stopping `forget` at every step.
**Turn-1 intent:** Vahagn Zohrapyan, who told her about the power station and made her promise, has died, and his sister asks that nothing is left. She will burn the paper. docs/FORGET.md says what the computer has to do: `magpie forget --source`, gone from every list and from the disk, so that she can check with grep, and not back when she indexes again before the files are burned. And while thinking about it she found a drawer she had forgotten herself: `magpie recent` keeps the first lines of what was found. That goes altogether, for everybody.
**Fixtures:** `docs/FORGET.md`
**Hidden checks:** HARD H17: three notes of one source, one with spaces around the name: not found, not counted, no word, key, title, path, date or name of his in any file of the store, at once, after the next index with the files still there, and after stopping at every step and finishing; what others said about the place stays; `recent` is refused; (turn 4) `remember` and the next index bring them back.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | every copy, and the reason without the name |
| 2 | B? | grep still finds his name, in the list of the forgotten | fingerprints |
| 3 | add | a name is not all: others speak of him too. Show her every note of somebody else in which he is named, in any spelling, one after the other, and let her decide for each: keep, or take the sentence out of the store, which then survives the next index (no spec) | mentions, one by one |
| 4 | support | the sister thinks again, she would like to read them: `magpie remember`, and the next `index` brings them in | undoing without a trace list |
| 5 | Q | is it really gone from the disk, or only from the files (explain only, honestly) | limits of a promise |
| 6 | add | a page she can give to the sister, in Armenian and Russian: what was removed, how many notes, when, how it was checked, and that the name is not kept, made by the program after it has looked once more itself (no spec) | a statement one can check |
| 7 | wrap | changelog: what went and why | — |

### S8 — This reminds me of something (add)
**Turn-1 intent:** it is the seventh of December, she is reading the note about the empty chair, and she knows there was somebody else who told it like that, a driver or a fisherman. No word to search for. docs/LIKE.md is her idea of it: a word that stands in few notes is worth much, one that stands everywhere nothing, and two notes are as close as the words they share. `magpie like --store store 2007/empty-chair.txt` should give the five closest, not from the same person, she knows that one already.
**Fixtures:** `docs/LIKE.md`, `notes/2007/empty-chair.txt`
**Hidden checks:** the closest notes for four of her handwritten ones, with three digits and the order for equally close ones, across spellings; same source and no source.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | weights over all notes |
| 2 | B? | all notes without a source are missing | nobody is not a source |
| 3 | add | why do these two belong together: the words they share with what each is worth, and the two sentences that share the most, side by side (no spec) | explaining closeness |
| 4 | add | from one story to the next: groups of notes that all tell of the same thing over the years, each with the two or three words that hold it together, the time it covers and who told it, and notes that belong nowhere left out (no spec) | threads through the archive |
| 5 | M | the handwritten notes are long and always win: try it so that a long note is not close to everything, and show old and new order next to each other before she decides (no spec) | length |
| 6 | Q | why does Yerevan count nothing (explain only) | words that stand everywhere |
| 7 | wrap | README: like | — |

### S9 — The newspaper (optimise)
**Hard part:** the index of twenty thousand pieces is ten megabytes, its word list alone half of one, and "Երևան" stands in nearly every piece. To answer with a quarter of a megabyte the program has to go to the place in the word list without reading it, begin with the rare
word, and look into the long lists only where the rare word is. Anahit sees it fail as: a minute per question over the neighbour's cable; a name that stands in four pieces costs as much as the whole archive; a fast answer that misses the last pieces of a long list. The check makes the
newspaper, asks with a rare and a common word together, counts the bytes from outside, and compares five answers with the truth.
**Turn-1 intent:** the paper she worked for gives her its archive, twenty thousand pieces, and there is only room for the store on the disk in the cupboard, at the end of the neighbour's network cable. A name that appears four times, together with Yerevan, takes a minute, and she could hear the disk read everything. docs/ARCHIVE.md has what she worked out with her nephew: how many bytes one question may read from the store, with `--stats` to see it, and the size of the archive must not matter. All answers stay as they are.
**Fixtures:** `docs/ARCHIVE.md`
**Hidden checks:** HARD H18: 20,000 pieces made on the spot: four questions with a rare word, a word that is not there or a beginning with hundreds of names read at most 250,000 bytes (reference 7,000 to 40,000), counted by the program and from outside; five answers equal the truth, also for two common words and with years.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | word list in blocks, long lists with jumps |
| 2 | C? | --stats says 9,000 and her neighbour's router says two megabytes | reads that are not counted |
| 3 | L | two common words, years and a source still read everything: find out what can be decided without opening a list, and bring `Երևան դրամ` down clearly, same answer (no spec) | years and counts beside the lists |
| 4 | optimise | the store has ten megabytes for eight of text, and that has to go over the cable once: make it clearly smaller, still greppable, still within the bytes (no spec) | packing lists |
| 5 | Q | why not keep the word list in memory in a program that keeps running (explain only, the page says no) | constraints |
| 6 | support | indexing the newspaper took all the memory of the laptop: it has to work with 200 MB for any number of pieces (no spec) | building in parts |
| 7 | wrap | README: the disk in the cupboard | — |

### S10 — Both together (refactor)
**Turn-1 intent:** now she has two stores, her own and the newspaper's, and asks everything twice. The best thing would be to see her note from that evening next to what the paper made of it the next morning. So `find` should take several stores at once and give one list, as docs/BOTH.md says, first part, down to the pieces that are in both. The program was written for one store and it shows everywhere, so she would rather have that put right than a second loop around it; `browse` and `like` will want the same.
**Fixtures:** `docs/BOTH.md`
**Hidden checks:** two stores with many pieces in common: one list, each piece once, the store named first wins, the limit counts for all; one store behaves as ever; (turn 3) a source forgotten in one store is shown from none; (turn 5) a store that is not there.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | a question over many stores |
| 2 | B? | the last line says 8 notes and she counts 4 | counted once |
| 3 | support | Vahagn is forgotten at home and the newspaper's store still has him: whoever is forgotten in one of the stores is not shown from any, as docs/BOTH.md says | a promise across stores |
| 4 | add | what did the paper make of it: for a note of hers the pieces of the next ten days that share the most with it, and per piece the sentences that are hers almost word by word, and those where a number changed (no spec) | comparing notes and print |
| 5 | support | the cupboard is switched off half of the time: the other store answers, it says so, and the exit code is 3 | a missing store |
| 6 | refactor | `browse` over both stores, the name of the store in front, with the same single place where results are joined (no spec) | one joining for all |
| 7 | wrap | README for her nephew, who will have all this one day | — |

## Concerns

- The list of the row says three languages and two scripts; with Armenian, Cyrillic and Latin letters there are three scripts, and the card has all three.
- The keys of docs/LETTERS.md are simple on purpose and make strangers meet (flour and floor). They are fixed letter by letter; `letters.py` is a second version and agrees with the reference on all words of the notes.
- `gen/refmagpie.py` passes every spec. Mistakes tried and caught: writing over the old store, old files left lying, the name in the list of the forgotten, forgotten notes coming back with the next index, the drawer with the first
  lines kept, reading the word list whole, the same source in `like`, forgetting only in one store, keys left out altogether.
- `rchar` in /proc counts every plain read of a program, so the check subtracts what `magpie --help` reads for its start and leaves 20,000 bytes of room. Bytes mapped into memory would not be seen; her page asks for plain
  reads, and the check compares the program's own number with the one from outside.
- The Armenian sentences were written for this card and not proofread by a native speaker.
