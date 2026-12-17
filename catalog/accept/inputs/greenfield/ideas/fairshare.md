# fairshare — splits what nobody can cut in half among heirs and housemates: untidy wishes, a stated promise with its proof, sealed wishes, the best split for the one who has least, and a letter to each that betrays nothing of the others (Python, no web)

**Status:** more50 card #48 · **Domain:** inheritance and shared homes · **Depth:** 4/5 · **Platform:** one Python program over folders of plain text; terminal; no network, no accounts ·
**Hard milestones:** H19@s3, H22@s5, H18@s7, H13@s9

**Persona:** Ketevan Lomidze, 52, she, Tbilisi, Georgia. Ketevan is an economist at an institute (invented) who writes her own models, and because of that every family she knows calls her when somebody has died and there is one piano. She has sat at eleven such tables. She is diplomatic to the edge of saying nothing, always thinks of the worst case, and asks the machine for proofs and never for opinions. She writes long polite
messages with one hard sentence in the middle. Her weak spot is that she solves a quarrel with a better formula, and twice the formula is what starts the next one: she let people pay who had no money, and she let lists lie open on a table.

**Why now:** her aunt left a flat in Sololaki, fourteen things and three children; the notary says "in turns, as always", and Ketevan wants to show them what each of them thinks of it.

**What exists:** Spliddit offered well-founded splits as a web service and has closed; fair-division libraries in Python compute splits for researchers; notaries use turns or money. None of them reads wishes as families write them, seals them, proves the promise in lines that can be read aloud, and writes a letter to each that the lawyer of another may not be able to use.

**Place, concretely:** Tbilisi shapes it in five ways. (1) Flats in Sololaki and houses in Kakheti, with an icon, a kvevri and a table for twelve that must stay with its chairs. (2) Descriptions in Georgian letters beside short names. (3) Wishes come as photos, dictated from a car, with commas for decimals. (4) Money is the sore point, and nobody says so; one hears it in church. (5) Narrow stairs, a yard in January, and
two brothers who do not speak. The families are invented.

## Stack

**Language / toolchain:** Python 3.12, only the standard library (`fractions`, `hashlib`, `hmac`, `secrets`), `unittest`. One program `fairshare`.

| Package | Why | From |
|---|---|---|
| — | nothing: the Python standard library | — |

**Size:** 2 to 6 people, up to 60 things; the best split for 4 people and 30 things.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | plain Python |
| Assets | PASS | estates from a seeded maker |
| Testable objectively | PASS | any split that keeps the promise passes a tool; proofs, letters and papers have fixed words; the best split is a number; steps are counted |
| Reachable | PASS | `gen/ref.py` does all ten sessions; its best split takes 66,107 steps for the house in Kakheti, 500,000 are allowed, and 4 to the power of 30 are possible |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/TURNS.md`, `sololaki/`, `notes/start.txt` | in turns; the flat with clean wishes and its split | s1 |
| `docs/FORMS.md`, `forms/`, `notes/forms.txt` | how wishes are written, and what they mean | s2 |
| `docs/PROMISE.md`, `notes/promise.txt` | two promises and their proof | s3 |
| `docs/LEVEL.md`, `notes/level.txt` | evening out with money | s4 |
| `docs/SEALED.md`, `sealed/`, `home/`, `notes/sealed.txt` | seals and keys; an estate without wishes, and three lists at home | s5 |
| `docs/NOMONEY.md`, `notes/nomoney.txt` | no money; gifts | s6 |
| `docs/BEST.md`, `kakheti/`, `notes/best.txt` | the least as large as possible; thirty things, four heirs | s7 |
| `docs/CHORES.md`, `vake/`, `notes/chores.txt` | things nobody wants; five people and a bathroom | s8 |
| `docs/LETTER.md`, `notes/letter.txt` | a letter to each | s9 |
| `docs/PAPER.md`, `notes/paper.txt` | the paper to sign, and who comes when | s10 |

Check-time only (`check_inputs/`): estates for every rule, scenes at the table for the seals (`s5/*.scene`), pairs of estates in which only the others' wishes are different (`s9`), and three tools: `splitcheck.py` (promises and proof), `sealcheck.py` (what an onlooker of the folder finds out), `pickupcheck.py` (who meets whom).

## Product thinking

**Vision.** Not "fair", but a promise that is written down, kept, and proven in the own numbers of each person, who learns everything about their part and nothing about the others'.

**Who uses it.** Ketevan at the table; heirs who write from home; her daughter's flat; a lawyer who asks for too much; people with cars on a Saturday.

**Core model.** `Estate` (people, things, what is given by will, what belongs together), `Wishes` (points of one person, from whatever was written), `Split` (who has what), `Promise` (a statement that can be checked for a pair), `Seal` (what was decided before anybody knew), `View` (what one person may know).

**Hard cores.**
- A split that keeps two promises at once, with the proof beside it (H19).
- Wishes that nobody can read before the time, and nobody can change after it (H22).
- The best of four to the power of thirty splits for the one who has least (H18).
- The reason for each person, out of nothing but their own wishes and what everybody can see (H13).

**Planted clashes (X).**
- **X1 (s1 → s3): in turns is fair.** Everybody knows it, and it leaves two people who could both be happier by a swap.
- **X2 (s4 → s6): money evens it out.** It is exact to the tetri, and the one who has none gives back an icon.
- **X3 (s1 → s5): wishes are files in a folder.** Then whoever comes early reads them.
- **X4 (s3 → s7): a kept promise is enough.** It is kept, and somebody has 333 where 383 was possible.
- **X5 (s1–s7 → s8): more is better.** With chores less is, in turns, in the promise, in the search.
- **X6 (s1 → s9): what each thinks of every share, in one table.** Right for Ketevan, and wrong for the lawyer.

**Done at month 10.** The flat in Sololaki is divided with a proof, the next family sealed its wishes at home, nobody pays anybody, the house in Kakheti went so that nobody has less than 383, five people in Vake have a list for the bathroom, each heir has one page in an envelope, and on Saturday nobody met on the stairs.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | In turns (add) | — | the old way; the will; what everybody thinks |
| 2 | How wishes really arrive (reliability) | — | untidy lists, sums that are not 1000, reading back |
| 3 | What I promise (add) | H19 | a split with two promises and their proof; things that belong together |
| 4 | With money (add) | — | payments exact to the tetri |
| 5 | Under the sugar bowl (add) | H22 | sealed wishes |
| 6 | The icon (remove) | — | no money; gifts |
| 7 | The one who has least (optimise) | H18 | the best split, within a number of steps |
| 8 | Things nobody wants (refactor) | — | chores; taking turns every week |
| 9 | A letter to each (add) | H13 | reasons that give nothing away |
| 10 | Saturday, with cars (support) | — | the paper to sign; a plan in which nobody meets |

Shape: a notary (s1), three kinds of handwriting (s2), a question and a laugh (s3), an hour about 2.50 lari (s4), a list under a sugar bowl (s5), an icon given back (s6), a night without sleep (s7), a daughter's fridge (s8), a lawyer who is right (s9), narrow stairs (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — In turns (add)
**Turn-1 intent:** Ketevan's aunt left a flat in Tbilisi with fourteen things for three children, and the notary says: in turns, as always. She wants fairshare, a Python command line program with only the standard library, for families at such tables. First step: `fairshare turns FOLDER` for sololaki/, where everybody has given points, one thing after the other, exactly as the first part of docs/TURNS.md says.
**Fixtures:** `docs/TURNS.md`, `sololaki/`, `notes/start.txt`.
**Hidden checks:** the flat; five people and things with no points; more people than things; the same wishes; (R_will) things given by will; (R_look) two tables, a thing missing and one there twice.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading an estate, order, ties |
| 2 | Q | does it matter who begins? | running all orders, plain words |
| 3 | add | grandmother's icon goes to Nino by will, before everything | given things |
| 4 | add | what does Giorgi think of Nino's share? everybody of every share | valuations across |
| 5 | M | the same for all orders in which they could begin, only the points (no spec) | enumeration |
| 6 | wrap | README for a family, half a page | — |

### S2 — How wishes really arrive (reliability)
**Turn-1 intent:** Nino sent a photo, Giorgi a sheet with commas, Luka dictated from the car, and nobody's points come to 1000 (notes/forms.txt, forms/). First step: all commands read wishes as docs/FORMS.md says, whatever the separator or the number looks like, bring the sum to 1000 without losing a point, and name every mistake of everybody at once.
**Fixtures:** `docs/FORMS.md`, `forms/`, `notes/forms.txt`.
**Hidden checks:** three untidy estates and one with nearly nothing written; all mistakes with their lines, suggestions, and none for a boat; (R_read) what was understood.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | tolerant reading, exact scaling |
| 2 | B? | "Books, about 900 35" gives the books 90 035 points | descriptions with numbers |
| 3 | add | before anybody divides anything she reads it back to them on the phone | what was understood |
| 4 | Q | Luka wrote nothing. Is "everything the same" what he wants? | a default and its meaning |
| 5 | add | a form to print: the list with rooms and a line for points, two columns, for people without a computer (no spec) | layout in text |
| 6 | T | any list multiplied by anything gives the same points | invariance |
| 7 | wrap | — | — |

### S3 — What I promise (add)
**Hard part:** (H19) a split that keeps two promises at once, for any wishes, with a proof that can be read aloud. Ketevan sees it fail as: somebody would rather have the share of another even without its best thing; two people could swap a lamp for a clock and both be glad; a thing lies with a person to whom it is worth nothing; or the split is right and the numbers of the proof are those of another one. The check lets a
tool hold every printed split of ten estates against both promises, all pairs and all swaps, and every line of proof against the wishes. Turns fail all ten, giving each thing to who wants it most fails three.
**Turn-1 intent:** "How do you know it is fair?" Giorgi asked, and "because it is in turns" was no answer (notes/promise.txt). First step: `fairshare split FOLDER`, a split that keeps both promises of docs/PROMISE.md, with the proof in each person's own points, for single things; up to 6 people and 60 things in less than a minute.
**Fixtures:** `docs/PROMISE.md`, `notes/promise.txt`.
**Hidden checks:** HARD H19: the flat, six estates of other sizes and tastes, an untidy one; (R_together) two estates with things that belong together.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | local search or another way to both promises |
| 2 | C? | why is the piano not with Nino, who gave it most points? | explaining without defending |
| 3 | add | a table for twelve without its chairs! things that stay together | grouping, promises on groups |
| 4 | add | keep it: `--save`, and the table of before for it | round trip |
| 5 | Q | is there always such a split? | conditions |
| 6 | T | a thousand made-up families, both promises each time | property test |
| 7 | wrap | — | — |

### S4 — With money (add)
**Turn-1 intent:** Luka has 90 points less than the others, his wife speaks about it on the stairs, and after an hour the family agreed that a point is worth 2.50 lari (notes/level.txt). First step: `fairshare level FOLDER`, who pays whom how much so that everybody ends with the same in their own eyes, exact to the tetri, as docs/LEVEL.md says up to paid.txt.
**Fixtures:** `docs/LEVEL.md`, `notes/level.txt`.
**Hidden checks:** three people, five with an odd price, two who owe nothing (after s6: the refusal); (R_paid) some and all paid.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exact averages, rounding that adds up |
| 2 | C? | why does Giorgi pay one tetri more than the calculator says? | the last tetri |
| 3 | add | they paid some of it already, one of them too much | state from a list |
| 4 | Q | Nino thinks a point is worth 10 lari to her. And now? | what the number means |
| 5 | add | two people pay each other rather than everybody everybody: the fewest payments, and how much longer it takes to find them (no spec) | minimal settlement |
| 6 | wrap | — | — |

### S5 — Under the sugar bowl (add)
**Hard part:** (H22) wishes are sealed: nobody can read them before all are there, and nobody can change theirs afterwards, also not Ketevan. She sees it fail as: the folder has a list, a log or a size that tells something; somebody tries likely wishes against the seal until one fits, because there is no salt or it lies beside the seal; two people with the same wishes have the same seal; Giorgi seals last, after the others
have opened; or a number is changed after the opening and nobody notices. The check plays nine scenes at the table, looks through the whole folder with a tool, recomputes every seal, tries simple guesses, and changes files behind the program's back.
**Turn-1 intent:** Nino's list lay under the sugar bowl and Giorgi came early; next time they write at home, they seal, and nobody knows more than the others, not even Ketevan (notes/sealed.txt, sealed/, home/). First step: `seal`, `open` and `seals`, and every command refuses until all are sealed and opened, as docs/SEALED.md says; somebody who never opens comes later.
**Fixtures:** `docs/SEALED.md`, `sealed/`, `home/`, `notes/sealed.txt`.
**Hidden checks:** HARD H22: what can be read in the folder; the same wishes twice; the wrong order; changed at home; changed later; a list on the table; the use afterwards; (R_closed) one who does not open, one who never sealed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | commitment with salt, order of events |
| 2 | Q | what can she find out herself, if she wants to? | honest limits |
| 3 | add | Luka does not open, on purpose. The others cannot wait for ever | a rule against blocking |
| 4 | B? | Nino opened the wishes file at home in an editor and saved it, and now it is "not what was sealed" | exact bytes, a helpful message |
| 5 | T | every file in the folder changed once, by one character | tampering |
| 6 | add | a page that each takes home with the seal of all three on it, so that nobody can exchange the folder (no spec) | outside witness |
| 7 | wrap | — | — |

### S6 — The icon (remove)
**Turn-1 intent:** Luka did not have the 45 lari and did not say so; he gave back grandmother's icon, and Ketevan heard why in church (notes/nomoney.txt). `level` goes and the price of a point is no longer used; payments that were made stay visible in `look` (what everybody thinks of every share) as what they were, as docs/NOMONEY.md says up to the giving.
**Fixtures:** `docs/NOMONEY.md`, `notes/nomoney.txt`.
**Hidden checks:** the command refused; an old estate with payments, one without; a split beside the old line; (R_after) three rounds of gifts and one that cannot be.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, old facts without their arithmetic |
| 2 | Q | the next family asks for money themselves. What does she tell them? | character against request |
| 3 | add | what helps more is if somebody gives: the shares after gifts, and what that does to the promise | recomputing, saying and not forbidding |
| 4 | add | one gift that would help most: for each person the thing they would miss least and that would please somebody most, for Ketevan only (no spec) | suggestion, discretion |
| 5 | refactor | what everybody thinks of every share is computed in four places | one valuation |
| 6 | wrap | one paragraph for the next family: why no money | — |

### S7 — The one who has least (optimise)
**Hard part:** (H18) the best split, not a good one: the person with the fewest points has as many as possible, among all that keep the promise, for four people and thirty things, within a counted number of steps. Ketevan sees it fail as: it finds 378 and calls it the best; the best breaks the promise; it tears the table from its chairs; or it is still running in the morning. The check knows the best number of seven
estates, lets the tool confirm that the printed split reaches it and keeps the first promise, and reads `steps` (at most 500,000 of 4 to the power of 30). The split of s3 misses seven of eight; trying everything without a bound does not end.
**Turn-1 intent:** in the house in Kakheti Luka got 333, and at night Ketevan found by hand a split in which nobody has less than 360; she cannot know whether there is one with 380 (notes/best.txt, kakheti/). First step: `fairshare best FOLDER`, among all splits that keep the first promise one in which the least is as large as possible, surely, within the steps of docs/BEST.md.
**Fixtures:** `docs/BEST.md`, `kakheti/`, `notes/best.txt`.
**Hidden checks:** HARD H18: Kakheti and six more, three counts of steps; (R_least) somebody who must have 400, and what cannot be.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | exact search with bounds |
| 2 | C? | how does she know that 384 is impossible? a reason she can say at the table | certificate in words |
| 3 | add | Luka has three children and no flat, the others agreed: he gets at least 400 | constraints |
| 4 | Q | is the best for the one who has least also the fairest? | economist's question |
| 5 | add | what it costs the others: the same for 333, 350, 370, 383, in one small table with the sum of all points (no spec) | trade-off |
| 6 | T | for small estates every split there is | brute force as a witness |
| 7 | wrap | — | — |

### S8 — Things nobody wants (refactor)
**Turn-1 intent:** Ketevan's daughter lives with four others who speak by notes on the fridge, eleven chores and one bathroom (notes/chores.txt, vake/). First step: `kind: chores`, for `turns`, `look`, `split` and `after`, as docs/CHORES.md says, with one way of thinking about good and bad things instead of a second program, and nothing changes for things; `best` follows.
**Fixtures:** `docs/CHORES.md`, `vake/`, `notes/chores.txt`.
**Hidden checks:** Vake and two more, in turns, looked at, divided, after a gift; things as before; an unknown kind; (R_best) three; (R_weeks) twelve weeks.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | sign and promise in one place |
| 2 | Q | why not simply minus in front of everything? | where symmetry ends |
| 3 | add | nobody should carry much more than the others: `best` the other way round | search with the other sign |
| 4 | add | nobody wants the bathroom for ever: it goes round, week by week | rotation, sums |
| 5 | B? | Ana has exams in weeks 3 and 4 | swaps that even out later |
| 6 | add | a sheet for the fridge, five weeks, big enough to read from the door (no spec) | layout |
| 7 | wrap | — | — |

### S9 — A letter to each (add)
**Hard part:** (H13) each person learns why, in their own points, and nothing of what the others wished. Ketevan sees it fail as: the letter says that Giorgi wanted the samovar more; a sentence is there or not there depending on somebody else's list; a mistake in Giorgi's file stops Nino's letter; or the reason names five things where two are enough. The check writes Nino's letter for pairs of estates with the same split,
in which the brothers' wishes are different or spoilt, and compares them letter for letter; and it checks the smallest set of her own things that outweighs what she did not get.
**Turn-1 intent:** Nino's lawyer wants the table with everybody's points, Ketevan said no, and he asked how his client should know then, and he is right as well (notes/letter.txt). First step: `fairshare letter FOLDER PERSON`, as docs/LETTER.md says up to `why`, from this person's wishes and the split and nothing else.
**Fixtures:** `docs/LETTER.md`, `notes/letter.txt`.
**Hidden checks:** HARD H13: four pairs of estates, things and chores, one with a brother's broken list; a real letter; somebody who is not in the family; (R_why) five things, and one with other wishes of the others.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a view with a boundary |
| 2 | Q | what can Nino and her lawyer still work out about Giorgi from who got what? | inference, honest words |
| 3 | add | "but why not the samovar?", for one thing | smallest set, stated simply |
| 4 | T | change everybody else's wishes a hundred times, her letter stays | non-interference test |
| 5 | add | the letter in Georgian too, sentences from a file that her colleague corrects, with the names in the right case from a small list (no spec) | language as data |
| 6 | L | it sounds like the tax office. They have lost their mother | tone |
| 7 | wrap | — | — |

### S10 — Saturday, with cars (support)
**Turn-1 intent:** on Saturday they fetch the things, and before that all sign one paper (notes/paper.txt). First step: `fairshare paper FOLDER`, who receives what from which room, what was given by will, lines for the signatures and no points anywhere, as docs/PAPER.md says up to who comes when.
**Fixtures:** `docs/PAPER.md`, `notes/paper.txt`.
**Hidden checks:** four papers, one with sixty things, one for people who receive nothing; (R_pickup) four plans.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | grouping, width, omission of points |
| 2 | B? | the kvevri holds 800 litres and stands in a cellar. Who carries it? | what the paper does not say |
| 3 | add | Giorgi and Luka do not speak: half hours in which nobody meets in a room, and as few as possible | schedule without conflicts |
| 4 | add | the stairs: in one half hour not more than two people with something heavy; heavy things are marked in the list (no spec) | another constraint on the plan |
| 5 | Q | Nino changes her mind on Friday. What has to be done again? | chain of steps |
| 6 | reliability | the paper fits only to the split it was made from: a short mark on both | matching documents |
| 7 | wrap | README: what is promised, what is not, for the next family | — |

## Concerns

- **Law:** nothing here is legal advice; the notary is a figure in the story and the card says nothing about Georgian inheritance law.
- **Free answers:** any split, best split or plan that keeps the rules passes; tools judge, only the best number and the number of half hours are compared.
- **Sealing:** an ordinary salted commitment (HMAC-SHA-256 from the standard library); the docs say what it does not protect from.
- **Counted work:** `steps` is defined so that any method can count it; the bound is seven times what the reference needs.
- **Later changes:** the `level` specs of s4 accept the refusal from s6 on.
