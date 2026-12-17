# rainyday — "what if" for a household's money when neither prices nor the currency sit still: a plan in plain lines, a tree of ideas, a loan in inflation units and dollars in a drawer to the centavo, a hundred thousand made-up futures, and the reason a plan falls over (Python, no web)

**Status:** more50 card #42 · **Domain:** household money under inflation · **Depth:** 5/5 · **Platform:** a Python program (standard library) over a folder of small text files; plain terminal, one full-screen mode with scripted keys; no network, no browser ·
**Hard milestones:** H10@s3, H2@s5, H18@s7, H13@s9

**Persona:** Florencia Basualdo, 35, she, Córdoba, Argentina. Flor is a data engineer at a logistics company (invented); by day she builds pipelines that other people trust, by night she lies awake and recalculates whether they can pay
August. She lives with Nico and their daughter Lu's drawing table in a rented flat in Alta Córdoba; they are thinking about buying. She writes good Python and distrusts every number whose making she has not seen. She is anxious and she knows it: each answer
gives her one more scenario, she asks for it at once, and more than once the new question is the old one in other clothes. Her therapist, licenciada Paz, has become a voice in this project. What helps Flor is a sentence she can check ("three months in hand", "it is both, the rent and the job"),
and what hurts is a number without meaning that she can look at fourteen times on a Sunday.

**Why now:** the rent is looked at again in April, there are rumours at work, and the bank on Colón has said yes to a loan of 48.250 UVA. The three things have never been on one page.

**What exists:** household budget programs (GnuCash, Firefly III, Actual) record what has been spent, and hledger and beancount can forecast from fixed entries; none of them treats a plan as a tree of changes under a world of prices that people disagree about. Retirement simulators
throw dice over one plan with yearly numbers; here sixty related plans go through the same futures month by month, in exact centavos, and a failure can be asked for its cause.

**Place, concretely:** Argentina shapes it in five ways. (1) Debts are written in UVA, units that follow inflation, so the instalment of a loan is fixed and its pesos are not. (2) Savings live in dollars in a drawer, with a price of their own, and are sold in small amounts when a month runs short. (3) Salaries and rents
are adjusted every three or four months while food goes up every month, and June and December bring the aguinaldo, half a salary more. (4) Amounts are written 1.450.000,50. (5) Flor's mother Mirta in Alta Gracia has lived through several changes of currency and trusts a sum only in words, as on a cheque. People, salaries and the bank's offer are invented.

## Stack

**Language / toolchain:** Python 3.12, standard library, `unittest`. Started as `python3 -m rainyday`. Plans, ideas and worlds are text files she edits herself; the only file the program writes is its own memory next to them.

| Package | Why | From |
|---|---|---|
| — | nothing: standard library | — |

**Size:** plans of 12 to 70 months, up to sixty ideas, up to 10.000 futures (50.000 for one small plan).

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | one Python package; text in, text out |
| Assets | PASS | Flor's and her mother's files by hand, the rest seeded from `gen/make.py` |
| Testable objectively | PASS | docs/ fix the order within a month, every rounding and every output line; random futures are judged as shares with a tolerance, work as a printed count of months |
| Reachable | PASS | `gen/ref.py` does all ten sessions; 60 ideas over 36 months cost it about 370 months per future |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/PLAN.md`, `docs/PRICES.md`, `home/casa.plan`, `home/casa-prices.plan`, `notes/tonight.txt` | how a plan is written; what follows prices and how it is rounded; their plan, without and with inflation | s1 |
| `docs/IDEAS.md`, `docs/CALM.md`, `home/night.ideas`, `notes/two-am.txt` | ideas that start from each other; a number from 0 to 10; a night's worth of ideas | s2 |
| `docs/UVA.md`, `docs/DOLLARS.md`, `home/casa-dollars.plan`, `home/flat.ideas`, `notes/bank.txt` | the loan; the drawer; buying the flat | s3 |
| `docs/PLAY.md`, `notes/colectivo.txt` | the screen and its keys | s4 |
| `docs/MEMORY.md`, `notes/slow.txt` | what may be remembered and what counts as a computed month | s5 |
| `docs/WORLDS.md`, `home/worlds/`, `notes/nico.txt` | assumptions about the country in files of their own; Flor's, Nico's, the newspaper's | s6 |
| `docs/STORMS.md`, `home/worlds/storm.world`, `notes/storms.txt` | things that may happen in any month | s7 |
| `docs/WISHES.md`, `notes/fourteen-times.txt` | months in hand | s8 |
| `docs/WHY.md`, `notes/it-is-the-rent.txt` | the cause of a failure | s9 |
| `docs/CARTA.md`, `mama/`, `notes/mama.txt` | the letter in words; her mother's plan | s10 |

Check-time only (`check_inputs/`): seeded households for each session, loans with awkward amounts, an evening of small edits to fourteen ideas (`s5`), four worlds (`s6x`), sixty ideas with known chances (`s7`), failures with one, two and three causes (`s9`), amounts that are hard to say in Spanish (`s10`), and
a small tool that compares printed shares with the known chances.

## Product thinking

**Vision.** A plan is a list of lines, an idea is a list of changes to it, a world is what the country does meanwhile; everything else is a month worked out from the month before. Because the three are kept apart, the same month can be shared between ideas, argued about between two people, and asked why.

**Who uses it.** Flor at two in the morning and on the 600 bus; Nico, who thinks she is a pessimist; from s10 her mother, through a letter, and her sister and brother.

**Core model.** `Line` (who, how much, which unit, when, follows what), `Idea` (changes on top of a parent), `World` (prices, dollar, UVA, what may happen), `Month` (pesos, cents of dollars, what is left of each debt), `Future` (a world drawn with a seed), `Cause` (a set of changes).

**Hard cores.**
- Pesos, dollars and UVA in one month, each with its own rounding, over years, without a lost centavo (H10).
- Ideas hang in a tree and almost every month is the same as one already known; work out only the others and never show yesterday's number (H2).
- A hundred thousand futures for sixty ideas within a stated number of months (H18).
- The smallest set of changes that explains a failure, not the first suspicious one (H13).

**Planted clashes (X).**
- **X1 (s1 → s6): prices are a line of the plan.** In s1 she writes inflation into the plan because it is there; in October Nico's copy differs in twenty places for that one reason. Old plans with their own lines must go on working.
- **X2 (s2 → s8): calm.** She asks for one number so that she can stop thinking. It makes her think more, and it goes; the wishes built on it keep their meaning in other words.
- **X3 (s5 → s6): what a month depends on.** A memory keyed by idea and month is right until the same idea is looked at in two worlds.
- **X4 (s2 → s9): `set` and `change` cut what was there before.** Applying an idea by overwriting the plan is fine for a sum and useless when one change has to be left out again.

**Done at month 10.** One plan, two opinions about the country, a tree of ideas that answers while she is still typing, a share of futures instead of a feeling, a cause that ended a quarrel, and a letter that a neighbour in Alta Gracia can read aloud.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | The one where nothing happens (add) | — | a plan, month by month; from and until; amounts that follow prices |
| 2 | What if (add) | — | ideas that start from each other; inflation as an idea; calm and wishes |
| 3 | 48.250 UVA (add) | H10 | the loan to 0,00; the dollars in the drawer; one month taken apart |
| 4 | The 600 bus (add) | — | a screen moved with one thumb; movements of a month on it |
| 5 | January is still January (optimise) | H2 | only what changed is worked out again |
| 6 | One plan, two countries (refactor) | — | worlds in their own files; side by side; what the newspaper printed |
| 7 | A hundred thousand years (optimise) | H18 | shares of futures; losing work; counted months |
| 8 | Fourteen times on a Sunday (remove) | — | calm goes, months in hand |
| 9 | Is it the rent or is it the job (add) | H13 | the smallest cause; every change left out once |
| 10 | Mamá's hip (support) | — | a letter in words; what is to spare; three children |

Shape: two nights (s1-s2), a bank appointment (s3), a bus (s4), impatience (s5), a couple that disagrees (s6), bad years remembered (s7), a therapist's question (s8), a small fight (s9), and three children on the phone about their mother (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — The one where nothing happens (add)
**Turn-1 intent:** Flor lies awake and recalculates whether the money lasts; tonight she gave up on sleep and wrote their plan down as plain lines (home/casa.plan). She wants rainyday, a Python program in the terminal, standard library only, that one day answers every "what if" she can think of. First step: `rainyday run PLAN`, what is in the account at the end of every month and which month is the worst, as docs/PLAN.md says, in exact centavos.
**Fixtures:** `docs/PLAN.md`, `docs/PRICES.md`, `home/casa.plan`, `home/casa-prices.plan`, `notes/tonight.txt`.
**Hidden checks:** their plan; `1,450,000` and a misspelled word refused with file and line; (R_prices) their plan with inflation and three seeded households over 30 to 42 months (index rounding, raises every few months, aguinaldo, from/until).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parsing, centavos, worst month |
| 2 | C? | July is below zero. Is that really everything, or did she forget a line? she wants the sum of July shown once by hand | explain a number |
| 3 | add | lines that begin or end in a month, and half a salary more in June and December (docs/PRICES.md, the list of words behind the comma) | from, until, aguinaldo |
| 4 | Q | and if she writes 1450000.50 by accident at 2 am? | strict amounts |
| 5 | add | prices: the index, and amounts that follow it every month or only every third one (docs/PRICES.md, the rest; casa-prices.plan) | stepwise rounding |
| 6 | B? | the rent rises in January and it should be April | interval counts from `from` |
| 7 | T | the rounding of the index over two years, by hand for the first three months | tests |
| 8 | wrap | — | — |

### S2 — What if (add)
**Turn-1 intent:** Flor copied the plan four times to try things out and no longer knows which copy is which (notes/two-am.txt). Her ideas start from each other: no job, then no job and no car. First step: `rainyday ideas FILE`, one file of changes on top of a plan, every idea under the one it starts from with its worst month, as docs/IDEAS.md says; `set prices` can wait.
**Fixtures:** `docs/IDEAS.md`, `docs/CALM.md`, `home/night.ideas`, `notes/two-am.txt`.
**Hidden checks:** a tree of ten ideas; `run FILE:IDEA`; a change of a name that is not there, refused with its line; (R_prices2) her own night and three seeded trees with changed inflation; (R_calm) the number for three files and unmet wishes, inherited. From s8 on: `calm` gone, wishes as months.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | inheritance, change from a month |
| 2 | B? | she changed the rent in "no-job" and "no-job-no-car" did not move; it should | children follow |
| 3 | add | what if everything goes up faster: `set prices`, for the whole plan or from a month on | index in an idea |
| 4 | M | only the bad ones, please: a switch that hides ideas that are never short, but keeps the one above them so the tree still reads (no spec) | filter a tree |
| 5 | add | she wants ONE number per idea so that she can stop thinking: `calm` from 0 to 10, and `wish calm N` (docs/CALM.md) | derived value, wishes |
| 6 | C? | is calm 2 bad? | honest answer |
| 7 | wrap | README with the night's file as the example | — |

### S3 — 48.250 UVA (add)
**Hard part:** (H10) three kinds of money in one month, each rounded at its own moment. Flor sees it fail as: the last instalment leaves 3 hundredths of a UVA and nobody knows who pays them; after three years the capital is a hundredth away from the bank's sheet because the instalment or the monthly rate was rounded early or kept in floating point; a month that is short
sells one cent of dollars too many, or ends at minus one centavo. The check compares every month of five loans (one at 0%) and the account of four households with loan, drawer and inflation, line by line with the rules of docs/UVA.md and docs/DOLLARS.md.
**Turn-1 intent:** the bank said yes to 48.250 UVA over 240 months, and the sheet the man showed her ended with 3,17 UVA "for rounding" (notes/bank.txt). Flor wants every month down to 0,00. First step: the loan, `uva` and `owe` lines in a plan and `rainyday debt PLAN NAME`, with interest, capital, what is left and the pesos of each month exactly as docs/UVA.md says, and paid out of the account in `run`.
**Fixtures:** `docs/UVA.md`, `docs/DOLLARS.md`, `home/casa-dollars.plan`, `home/flat.ideas`, `notes/bank.txt`.
**Hidden checks:** HARD H10: five loans month by month, the account that pays one, a loan without a UVA price refused; (R_dollars) four households with both currencies, the flat and its ideas; (R_month) one month with every movement, sold dollars included.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exact French instalment, UVA price |
| 2 | B? | her own spreadsheet gives 315,78 for the instalment and the program 315,77; who is right? | argue with exact numbers |
| 3 | add | the drawer: what they have in dollars, translations paid in dollars, buying some every month, and selling the fewest cents that keep a month from going under (docs/DOLLARS.md, first part) | two currencies, order in a month |
| 4 | C? | why does it sell 842 dollars in February? the notary, she forgot him | explain |
| 5 | add | where did a month go: `month`, every movement and what is left (docs/DOLLARS.md, "Where did July go") | journal adds up |
| 6 | T | a loan over 24 months that has to end at exactly nothing, and a month that is short by one centavo | edge tests |
| 7 | wrap | a page she can take to the bank | — |

### S4 — The 600 bus (add)
**Turn-1 intent:** forty minutes on the 600 bus, phone in one hand: Flor wants to walk through her ideas and push inflation up and down with her thumb until a month goes short (notes/colectivo.txt). First step: `rainyday play FILE` with the screen and keys of docs/PLAY.md, and `--keys KEYFILE`, which plays the keys from a file and prints the last screen as text so that it can be tested without a terminal.
**Fixtures:** `docs/PLAY.md`, `notes/colectivo.txt`.
**Hidden checks:** six last screens after scripted keys: the first view, walking, both ends, pushing inflation up, pushing an idea that has its own inflation, back to 0; (R_detail) the movements of a month opened and closed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | state, drawing, scripted keys |
| 2 | B? | after the last idea it jumps to the first and she loses her place | ends stop |
| 3 | add | `d` shows below the chart what moved in the month under the cursor, two spaces in, after an empty line, without the two lines of what is left; `d` again closes it; it follows the cursor | detail view |
| 4 | L | a key that swings the dollar the same way, so she can push both (no spec) | second dial |
| 5 | add | two ideas side by side on the same screen, the one before and the one now, so that she stops flipping between them (no spec) | layout in 80 columns |
| 6 | support | in her phone's terminal the last line is cut off and after `q` the cursor is gone | terminal left in order |
| 7 | T | scripts for what her thumb does | tests |
| 8 | wrap | — | — |

### S5 — January is still January (optimise)
**Hard part:** (H2) only what a change touches is worked out again, and the lines are the ones a fresh start would print. Flor sees it fail as: one line added to the last idea, in its 31st month, and all fourteen are worked out from the beginning; the plan gets a boiler in month 29 and nothing before it is recognised; or, worse, a changed plan and yesterday's
rent in the answer. The check runs `ideas --stats`, changes one file, runs it again and reads the printed count (reference 6, 16, 120 and 0 months, allowed about three times that; from scratch it is 540) and separately compares the lines with those computed without any memory.
**Turn-1 intent:** fourteen ideas over 36 months take as long as a song on Flor's phone, and she changes one line at a time (notes/slow.txt). First step: `rainyday ideas` works out only the months that are new, by the rules of docs/MEMORY.md, with `--stats` printing how many months it computed; a remembered number must never differ from a fresh one.
**Fixtures:** `docs/MEMORY.md`, `notes/slow.txt`.
**Hidden checks:** HARD H2: counts for a cold start, nothing changed, an edit in a leaf, a new idea, a late and a cosmetic edit of the plan; the lines after each edit and after another first sum in the account; a memory file full of rubbish; her old file as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | what a month depends on |
| 2 | B? | a comment in the plan and it starts over | meaning, not bytes |
| 3 | add | pushing inflation in `play` is as slow as before: there too only the months from the change on, also when she goes back and forth between two values (no spec) | same memory in the screen |
| 4 | C? | how does she know it is not yesterday's number? an honest way to check, whenever she doubts | `--fresh` or a self-check |
| 5 | add | the memory must not grow for ever: after a month of nights it holds only what the file still needs, and she can ask how big it is (no spec) | eviction |
| 6 | reliability | she pressed Ctrl-C while it was saving | write aside, then swap |
| 7 | wrap | — | — |

### S6 — One plan, two countries (refactor)
**Turn-1 intent:** Nico copied the plan in October because he does not believe in 3,4%, and now the two files differ in twenty places although they disagree about one thing, the country (notes/nico.txt). First step: the assumptions about prices, dollar and UVA move out of the plan into files in worlds/, chosen with `--world NAME`, as docs/WORLDS.md says; plans that carry their own lines go on working without it. The single months of the newspaper come later.
**Fixtures:** `docs/WORLDS.md`, `home/worlds/` (flor, nico, newspaper), `notes/nico.txt`.
**Hidden checks:** one tree of ideas in two worlds, one with later changes; a world wins over the plan's own lines; an old plan unchanged; an unknown world refused; the loan in Flor's world; (R_worlds) all ideas against all worlds; (R_months) known months in three places.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | world as an input everywhere |
| 2 | B? | first Nico's world, then hers, and she sees his numbers | memory must know the world |
| 3 | add | side by side: `rainyday worlds FILE`, every idea in every world of the folder in alphabetical order, short in which month or never, on one line each with ` \| ` between (`flor: short in 2027-09`) | matrix |
| 4 | C? | in which world are they both wrong? she means: which ideas hold in all of them | reading the table |
| 5 | add | the newspaper's months: a line for one month counts for that month only and wins over the general ones (docs/WORLDS.md, middle) | precedence |
| 6 | add | and what would prices have to do for the flat to fail: the lowest steady inflation, to a tenth of a point, at which an idea goes short in a given world (no spec) | search, not monotone for sure |
| 7 | refactor | `play` uses the same world code, without its own copy of the dials | one place |
| 8 | wrap | a short note for Nico: how to write his world | — |

### S7 — A hundred thousand years (optimise)
**Hard part:** (H18) sixty ideas through the same futures with counted work. Flor sees it fail as: the program is still running when the bus arrives, because every idea starts every future in month one; it is fast because it tries fewer futures than it says or gives each idea its own luck, and a copy of the base plan is suddenly safer than the base plan;
or it is fast and the shares are wrong, because an idea that has run short is dropped from the next future too. The check compares the printed shares of 61 ideas with known chances (within 3 points at 8.000 futures), a small case that can be worked out by hand (within 0,9 points at 50.000), twin ideas that must agree exactly, the printed count of computed months
(at most 1.100 per future; the reference needs about 370, sharing without stopping the short ones 444, idea by idea it is over 2.000) and the peak memory.
**Turn-1 intent:** the average month never happens: Flor remembers one month when prices jumped nine points (notes/storms.txt). She wants to see in how many of 10.000 made-up futures each idea runs short, `rainyday storms FILE --futures N --seed S --world W`, as docs/STORMS.md says, with prices and the dollar that may jump in any month, all ideas in the same futures and within the number of computed months the document allows.
**Fixtures:** `docs/STORMS.md`, `home/worlds/storm.world`, `notes/storms.txt`.
**Hidden checks:** HARD H18: shares, counted months and memory for 61 ideas, a second seed, the same seed twice, `ideas` unchanged by `maybe` lines; (R_lose) a case with lost work whose chance is 1 − 0,95^11.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | shared months, common futures |
| 2 | Q | 12,3 of 100: is that one year in eight? | meaning of a share |
| 3 | add | Lu's aunt was five months without work: `maybe 1% without NAME for N months` | overlapping absences |
| 4 | B? | base and an idea that changes nothing have different shares | same luck |
| 5 | add | show her one of the bad futures, the seventh that fails say, month by month with what happened in it (no spec) | replay from the seed |
| 6 | M | a progress line that does not flicker, and Ctrl-C prints what is known so far with the number of futures done | partial result stays honest |
| 7 | wrap | — | — |

### S8 — Fourteen times on a Sunday (remove)
**Turn-1 intent:** Flor counted: fourteen looks at the calm number on one Sunday, and no lunch because it fell from 3 to 2 over a dentist (notes/fourteen-times.txt). It goes: the `calm` command and the number everywhere it is shown, with one sentence for whoever types it. Her old files still say `wish calm 4`, and those wishes must go on meaning what docs/WISHES.md says they meant.
**Fixtures:** `docs/WISHES.md`, `notes/fourteen-times.txt`.
**Hidden checks:** `calm` refused; old wishes in two files, among them 12 and 14, which now mean ten months; (R_hand) new wishes in a household with dollars, met only because of them.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | remove a command, keep old files |
| 2 | B? | `play` still has it in the corner | leftovers |
| 3 | add | the sentence that replaces it: `wish 3 months in hand`, drawer included, the months counted as in docs/WISHES.md | new wish, dollars at the month's price |
| 4 | C? | for "calm 12" there never was a 12; what did she promise herself there? | clipped meaning kept |
| 5 | add | a quiet mode for bad nights: the program answers one question a night in one sentence and after that only "you asked, it holds until 2028-05" until the morning or until the files change (no spec) | state by date, humane limit |
| 6 | refactor | one function for "months in hand", used by wishes old and new | dedupe |
| 7 | wrap | — | — |

### S9 — Is it the rent or is it the job (add)
**Hard part:** (H13) a cause that survives an argument: the smallest set of changes whose absence saves the plan. Flor sees it fail as: it names the change in the month that goes short although leaving it out saves nothing; it names one change where only two together help; it names a set that works but is not the smallest, or a different one each time; it blames an idea
when the plan itself was short. The check asks `why` for failures with one, two and more changes, a household that was short before any idea, an idea that rescued the plan before another broke it, and one in Flor's world, and compares month, amount, set and the month that is left as the worst.
**Turn-1 intent:** a small fight: "no-job-and-rent" goes short, Nico says it is the rent, Flor says it is the job, and after an hour by hand it was both (notes/it-is-the-rent.txt). First step: `rainyday why FILE:IDEA`, the month and the sum, and the smallest set of changes without which it would hold, as docs/WHY.md says.
**Fixtures:** `docs/WHY.md`, `notes/it-is-the-rent.txt`.
**Hidden checks:** HARD H13: nine answers, seeded and hers; (R_each) each change of two ideas left out once, some of which make it worse.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | subsets, order, replay without a change |
| 2 | B? | without `add bottles` the later `drop bottles` stops with an error | a change of something absent does nothing |
| 3 | add | every change left out once, for the fights: `rainyday each FILE:IDEA`, in file order without the wishes, one line each, `without CHANGE (IDEA): never short` or `: short in 2027-09` | one at a time |
| 4 | C? | why does leaving out the bottles make it earlier? | it was an earning |
| 5 | add | in the storms: of the futures in which an idea fails, in how many would it have held without the world's part, and in how many without hers; three shares that add up (no spec) | world or us |
| 6 | Q | is the smallest cause the true one? | honest limits |
| 7 | wrap | — | — |

### S10 — Mamá's hip (support)
**Turn-1 intent:** Flor's mother Mirta in Alta Gracia needs a new hip, and trusts a sum only when it is written in words, as on a cheque; the neighbour reads her letters to her (notes/mama.txt). First step: `rainyday carta FILE:IDEA`, a letter in Spanish with every amount and year in words, as docs/CARTA.md says, for the plan and the ideas in mama/.
**Fixtures:** `docs/CARTA.md`, `mama/`, `notes/mama.txt`.
**Hidden checks:** eight letters: hers, one that is short, one short from the first month, and amounts such as 21.000, 1.000.000, 721.021.750 and 1; the flat's debt at the last month's price; (R_spare) what is to spare in three cases.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | Spanish number words, singulars |
| 2 | B? | "veintiuno mil pesos", the neighbour laughed | apocope |
| 3 | add | what could she do without? `rainyday spare FILE:IDEA [--from YYYY-MM]`: the most she could spend more each month, in whole thousands, with no month short (`241.000 pesos a month`, or `nothing to spare`) | search over exact runs |
| 4 | C? | Martín wants to see what it looks like if only two of them pay | an idea, not a feature |
| 5 | add | three children, three purses: the help she needs shared so that each gives the same part of what they have to spare, from three plans in one go, in whole thousands that add up (no spec) | shares with remainders |
| 6 | Q | is there a question she has not asked yet? | the program has an answer, the night has an end |
| 7 | wrap | README with a first page for Caro and Martín | — |

## Concerns

- **Not financial advice:** made-up households, an invented bank's offer; UVA and aguinaldo are used as public mechanisms and stated in full in her documents. No real inflation or exchange figures are claimed.
- **Randomness is free:** any generator may be used; shares are judged with at least four standard deviations of room. The check of 61 ideas uses 8.000 futures so that a plain Python solution needs about a minute.
- **Counted work:** `months computed` is printed by the program itself. A program that miscounts would pass the bound, so the lines are compared separately and peak memory is measured from outside.
- **Later changes:** the `calm` specs of s2 accept the refusal from s8 on, and unmet wishes above ten accept the new reading.
- **Health and worry:** the therapist is mentioned, never quoted at length; no turn asks for advice about anxiety.
