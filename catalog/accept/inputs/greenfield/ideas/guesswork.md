# guesswork — a small language for reasoning under uncertainty (Rust, std only, command line)

**Status:** more50 #23 · **Domain:** probability, languages · **Platform:** Rust command line tool; no network, no windows · **Hard milestones:** H8@s3, H18@s5,
H10@s7, H13@s9

**Persona:** Ximena Olarte, 34, she, Medellín. She works out for the Secretaría de Salud how bad the next dengue season may get, teaches probability to
public-health students on Thursdays, and answers questions from colleagues in health posts far away. She writes a model on paper before she touches a keyboard, checks
every result by hand on a small case, and says "that is not what I wrote" when it is not. Her messages read like a definition with a lemma after it. She knows
everything about conditional probability and little about what a computer does with a sum of four thousand tiny numbers, and she trusts a rule she wrote down
herself longer than she should.

**Why this tool:** what she uses now either samples for an hour and gives a different fourth digit each time, or wants the model as matrices. A question from a nurse
with one patient in front of her needs an answer before the patient leaves, and a student needs to find his own mistake before Ximena goes home.

**What exists:** Stan and PyMC (open source) sample, pgmpy (MIT) does exact inference from Python objects, Dice (MIT) is a research language. None is a file a nurse can read aloud, with
answers in fractions, messages a first-year understands, and a line for every observation saying how far it moved the answer.

## Stack

Rust 1.100 with cargo, standard library only. Hand-written: the parser with positions, the check of kinds, the expansion of loops, elimination with its
order, whole numbers of any length, the sampler, the conversation. No crates, nothing fetched.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | cargo without dependencies |
| Assets | PASS | hand-written models plus seeded big ones |
| Testable | PASS | answers are numbers fixed by the model; truth is computed in fractions and kept away from rounding edges |
| Reachable | PASS | `gen/refgw.py` passes every check, also in plain doubles until s7; eight deliberate mistakes are caught (list under Concerns) |
| Size | PASS | under 1 MB; the slowest check takes a few seconds even in Python |

## Assets

See `assets/guesswork/ASSETS.md`. Her folder: `docs/` (one page per topic, they arrive with their session), `models/`, `students/`, `data/`, `notes/`.

## Product thinking

**Vision.** A model is a page one can read aloud; the answer is worked out, not tried; and the program can say where it comes from and what would change it.

**Core model.** `Source` (text with positions), `Model` (things with their distribution, what follows, what was seen, what is asked), `Ground` (loops written out), `Table`
(probabilities over a few things), `Plan` (in which order things are forgotten), `Answer` (values in order, exact or rounded), `Session` (what was said so far).

**Planted clashes.**
- **X1 (s2 → s4):** a missing row counts as a coin, says her own page; a thesis chapter falls over it.
- **X2 (s1 → s5):** going through all combinations is the natural first program, and sixty beds have 2^120.
- **X3 (s1 → s7):** doubles are good enough for six digits, and then somebody wants four thirds.
- **X4 (s5 → s6):** multiplying a thousand small numbers is fine with sixty beds and zero with three thousand visits.
- **X5 (s5 → s9):** whoever keeps only what the question needs has forgotten what each observation did.

**Done at month 10.** Models from one patient to a year of reports, exact answers, learning from lists, mistakes with place and advice, what to test next, what moved the answer, and a
conversation over the radio.

**Prompt guards.** Rust standard library only, no crates, no internet. No page, no window.

**Test surface.** `guesswork run M [--stats --exact]`; `fill M`; `sample M --runs N --seed S`; `next M Q X... [--per-cost]`; `why M`; `talk M [--script F]`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Monday's consultation** (add) | — | Ximena, who does statistics for epidemics in Medellín, gets questions like this one: fever and a rash, rainy season, is it dengue? She writes it as a few lines on paper and wants to run exactly those lines. So she is making a small language, `guesswork`, in Rust with the standard library only. First: `guesswork run models/monday.gw` gives the answer, worked out and not simulated, then ns1.gw and severity.gw from the same folder. docs/LANGUAGE.md says what the language has and what is printed. | zero probability; showing the work; before and after | `docs/LANGUAGE.md`, `models/monday.gw`, `models/ns1.gw`, `models/severity.gw` |
| 2 | **A house, a street** (add) | — | one patient is not an epidemic. She has a house in Bello with five people and a street where each house can catch it from the one before, and she will not write the same line five times. docs/GROUPS.md has what she wants to write: `for`, names with an index, counting (`how_many`, `any`, `all`), and tables for the cases where nested ifs become unreadable, with her rule for rows she did not write. household.gw, neighbours.gw and thesis.gw should run. | modules; conditions per question; structure of a model | `docs/GROUPS.md`, `models/household.gw`, `models/neighbours.gw`, `models/thesis.gw` |
| 3 | **Thursday with fourteen students** (support) | H8 | the first Thursday with the students was a disaster, notes/students.txt: fourteen people, nobody could find his own mistake, and she ran from table to table. The program knows what is wrong and does not say where. docs/ERRORS.md is how she wants it: file, line and column, the line itself with the little arrows under exactly the wrong thing, all mistakes at once and no echo, and a hint where one is possible. students/samuel.gw and students/luisa.gw are what they handed in. | messages as data; warnings | `docs/ERRORS.md`, `notes/students.txt`, `students/samuel.gw`, `students/luisa.gw` |
| 4 | **The coin nobody wrote** (remove) | — | she had to take back a number, notes/retraction.txt. Camila's table in models/thesis.gw forgot two rows, and the program did what Ximena's own page told it: a row that is not there counts as a coin. That rule goes. docs/TABLES-2.md, the first part: a table with a missing row is a mistake like any other, with the arrow under `table` and the missing rows listed the way one would write them. Her eleven old models are the second thing, after that; first nobody must be able to do this again. | migration that keeps meaning; sensitivity; entering tables | `docs/TABLES-2.md`, `notes/retraction.txt`, `models/thesis.gw` |
| 5 | **Sixty beds** (optimise) | H18 | the hospital in Turbo has a ward with sixty beds and a cough that goes from bed to bed, and the Secretaría wants a level for each of the 52 weeks from the forms of the health posts. Both are in models/big/ with a street of 150 contacts, and with any of them the program sits there until she stops it. She knows the mathematics is not hopeless and wrote docs/BIG.md: multiply only what belongs together, forget early, and `--stats` to show how much work it was, with her limits per model. Answers exactly as before. | splitting a count; cost before work; many questions, one pass | `docs/BIG.md`, `models/big/ward.gw`, `models/big/weeks.gw`, `models/big/contacts.gw`, `models/big/houses.gw` |
| 6 | **Three hundred visits** (add) | — | so far she typed in how many people with fever have dengue, 12 percent, from an old paper. The health post in Bello has a list with every visit and its quick test, and she would rather learn it from there. docs/DATA.md has the sentence she wants to write: `data visits from "../data/visits.csv"`, then a loop over the rows that observes each test. models/share.gw is the model with 300 visits; share-2025.gw is the same with the 4,000 of last year, and that one matters more to her. | checking a model against data; columns in conditions; missing data; updating | `docs/DATA.md`, `data/visits.csv`, `data/visits-2025.csv`, `models/share.gw`, `models/share-2025.gw` |
| 7 | **Four thirds** (reliability) | H10 | reviewer 2 is right, and she hates that, notes/reviewer-2.txt: he typed the toy example of their paper in his own order (models/reviewer.gw next to models/paper.gw) and where the text says four thirds the program says 1.3333333333333333. A method she calls exact should be able to say 4/3. docs/EXACT.md, the first part: `guesswork run MODEL --exact` works everything out in whole fractions, from the first number to the last, however long they get, and she means the ward too. | seeded sampling; long whole numbers; output for print | `docs/EXACT.md`, `notes/reviewer-2.txt`, `models/paper.gw`, `models/reviewer.gw` |
| 8 | **Money for one test** (add) | — | Elkin's health post in Quibdó has the budget of a lemonade stand. A child with two days of fever, and he can do one thing now: count platelets, the NS1 strip, or the old tourniquet trick that costs nothing. She wants the model to say what each would be worth before anybody does it, in bits, because that is the honest unit. docs/NEXT.md, down to the costs, has the formula and how it is printed: `guesswork next models/first-test.gw dengue platelets ns1 tourniquet`. | cost in the model; a plan with branches; worth for a decision | `docs/NEXT.md`, `models/first-test.gw` |
| 9 | **Where does that come from** (add) | H13 | a doctor at the Secretaría looked at 86 percent and asked "because of what?", and she could not say it in one breath. docs/WHY.md is what she wants from `guesswork why MODEL`: for every question, each observation with the answer one would have without it, everything else in place, the one that moves the answer most on top. She will recalculate some by deleting the line herself, also in the street with 150 contacts, and where two are exactly level she wants them by line, not by the last digit of some rounding. | sets of evidence; reuse; suspicious observations | `docs/WHY.md` |
| 10 | **Elkin on the radio** (support) | — | Elkin in Quibdó has no signal for anything but the radio, and he describes patients one thing at a time: fever, since four days, no, wait, five. She sits at the other end and edits a file while he talks. She would rather type along: `guesswork talk models/radio.gw`, as in docs/TALK.md, `seen`, `forget`, `list`, and the answer after each. When he says something that cannot be, she wants to know what it clashes with, to ask him again. To rehearse she has Tuesday's conversation as a file, data/radio-tuesday.txt, so `--script` should take one. | guiding the talk; branches; keeping a record | `docs/TALK.md`, `models/radio.gw`, `data/radio-tuesday.txt` |

Shape: one patient, then a house and a street; the first Thursday with students brings the first hard beat; a retraction takes a convenient rule out; a ward needs
real mathematics; a list of visits teaches the model; a reviewer wants fractions; a small budget asks what to test; a colleague asks why; a nurse asks over the radio.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Monday's consultation (add)
**Turn-1 intent:** Ximena, who does statistics for epidemics in Medellín, gets questions like this one: fever and a rash, rainy season, is it dengue? She writes it as a few lines on paper and wants to run exactly those lines. So she is making a small language, `guesswork`, in Rust with the standard library only. First: `guesswork run models/monday.gw` gives the answer, worked out and not simulated, then ns1.gw and severity.gw from the same folder. docs/LANGUAGE.md says what the language has and what is printed.
**Fixtures:** `docs/LANGUAGE.md`, `models/monday.gw`, `models/ns1.gw`, `models/severity.gw`
**Hidden checks:** seven models of one patient or a few dice give the true answers to six digits, values in their order, with the probability of what was seen; (turn 3) observations that cannot all happen.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, distributions, enumeration |
| 2 | B? | `ask days` lists 10 before 2 | order of numbers |
| 3 | support | she observed two things that exclude each other and got NaN: one sentence and an exit code | zero probability |
| 4 | add | she checks by hand: `--steps` writes the calculation for a small model the way she would on the blackboard, prior, every combination with its weight, which ones fall away, the sum and the division (no spec) | showing the work |
| 5 | add | next to the numbers she wants to see the shape: `--bars` draws each answer as bars, before the observations and after, side by side, in 72 columns (no spec) | before and after |
| 6 | Q | why the order of two `observe` lines does not matter (explain only) | conditioning |
| 7 | T | tests with the cases she worked out on paper | unit tests |
| 8 | wrap | README: the language on half a page | — |

### S2 — A house, a street (add)
**Turn-1 intent:** one patient is not an epidemic. She has a house in Bello with five people and a street where each house can catch it from the one before, and she will not write the same line five times. docs/GROUPS.md has what she wants to write: `for`, names with an index, counting (`how_many`, `any`, `all`), and tables for the cases where nested ifs become unreadable, with her rule for rows she did not write. household.gw, neighbours.gw and thesis.gw should run.
**Fixtures:** `docs/GROUPS.md`, `models/household.gw`, `models/neighbours.gw`, `models/thesis.gw`
**Hidden checks:** a household, a street, two classes with a shared teacher and a table with stars and three columns give the true answers; a row that was not written counts as a coin (after s4: refused, naming the row).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | expansion, index arithmetic, tables |
| 2 | B? | the street complains about house 0 | conditions decided first |
| 3 | add | models share things, the fever of a child is always the same: parts with names and inputs in a file of their own, `use "fever.gw"`, used several times in one model without their inner names getting mixed up (no spec) | modules |
| 4 | M | on paper she writes P(dengue given fever and rash): `ask dengue given fever and rash` for one question only, leaving the other questions alone (no spec) | conditions per question |
| 5 | add | she wants to see a model before she believes it: a drawing in text of what depends on what, level by level, loops drawn once with their range (no spec) | structure of a model |
| 6 | Q | does it matter in which order the rows of a table stand (explain only) | first match |
| 7 | wrap | README: loops and tables | — |

### S3 — Thursday with fourteen students (support)
**Hard part:** saying where a mistake is needs the place of every word kept through every step, letters counted as letters, and a parser that goes on after a broken line without
inventing new mistakes from it. Ximena sees it fail as: Luisa fixes one mistake, runs, gets the next, nine times; one missing bracket gives eleven messages; the arrow stands beside the word as soon
as there is an ñ in the line; the same mistake in a loop is reported five times. The check runs eight wrong models with 36 mistakes and compares line, column and length of every one.
**Turn-1 intent:** the first Thursday with the students was a disaster, notes/students.txt: fourteen people, nobody could find his own mistake, and she ran from table to table. The program knows what is wrong and does not say where. docs/ERRORS.md is how she wants it: file, line and column, the line itself with the little arrows under exactly the wrong thing, all mistakes at once and no echo, and a hint where one is possible. students/samuel.gw and students/luisa.gw are what they handed in.
**Fixtures:** `docs/ERRORS.md`, `notes/students.txt`, `students/samuel.gw`, `students/luisa.gw`
**Hidden checks:** HARD H8: eight wrong models (typing mistakes, missing brackets, decimal commas, wrong kinds, names used too early or defined twice, words with accents, inside tables and loops): every mistake once, with the right line, column and number of ^; the nearest name, the possible words, the corrected decimal and the other line are in the message; nothing is worked out.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | positions, recovery, kinds |
| 2 | B? | fixing the bracket in line 1 made three new mistakes appear that had nothing to do with it | what is hidden by a broken line |
| 3 | add | half of them write in Spanish: the same messages in Spanish with `--lang es`, the same places, and it should not be possible to add a message in one language and forget the other (no spec) | messages as data |
| 4 | add | things that are allowed and still smell: a thing nobody uses, a probability of 12 where everybody else writes 0.12, a question that no observation can change, two names that differ in one letter; as notes, not mistakes, and one can switch one off in the file (no spec) | warnings |
| 5 | C? | Samuel is sure that 0,12 is right | refusing with an explanation |
| 6 | Q | why not just repair the comma silently (explain only) | guessing |
| 7 | wrap | a page for students: the ten most common mistakes | — |

### S4 — The coin nobody wrote (remove)
**Turn-1 intent:** she had to take back a number, notes/retraction.txt. Camila's table in models/thesis.gw forgot two rows, and the program did what Ximena's own page told it: a row that is not there counts as a coin. That rule goes. docs/TABLES-2.md, the first part: a table with a missing row is a mistake like any other, with the arrow under `table` and the missing rows listed the way one would write them. Her eleven old models are the second thing, after that; first nobody must be able to do this again.
**Fixtures:** `docs/TABLES-2.md`, `notes/retraction.txt`, `models/thesis.gw`
**Hidden checks:** three old models are refused with all their missing rows in order and the arrow under `table`, also for a table inside an `if` in a loop; complete tables with stars still run; (turn 3) `fill` adds only marked rows, keeps every other character, and the filled models give their old answers.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | coverage of a table |
| 2 | C? | it says `no, roof` is missing, and roofs have no nets anyway, she thinks | what counts as possible |
| 3 | support | now the old models: `guesswork fill OLD.gw` as in the second part of docs/TABLES-2.md, so that the coins can be seen and the answers stay | migration that keeps meaning |
| 4 | add | how much did the coins matter: for each row that fill wrote, the answers with 0.5 replaced by something from 0 to 1, as the lowest and highest answer it can give, so she can write to Camila which sentence of the chapter still stands (no spec) | sensitivity |
| 5 | Q | where else does the program decide something nobody wrote (explain only) | other silent assumptions |
| 6 | add | tables are typed in from papers as percentages that add up to 99.9: rows as plain weights per value, read from a block of numbers pasted as it stands, with a remark when a row of percentages is off by more than a little (no spec) | entering tables |
| 7 | wrap | changelog: what went and why | — |

### S5 — Sixty beds (optimise)
**Hard part:** the answer for a bed in row three hangs on everything, and everything is 2^120 combinations. The way out is to multiply only tables that share something and forget each bed as soon
as nobody needs it, in an order that keeps the tables small. Ximena sees it fail as: "Killed"; ten rows of beds work and the year of weeks does not; the numbers are right in a chain and wrong where two
ways lead to the same bed. The check runs three models of her folder and three she has not seen, compares the answers with a calculation in fractions, and reads the counters against the limits of her page.
**Turn-1 intent:** the hospital in Turbo has a ward with sixty beds and a cough that goes from bed to bed, and the Secretaría wants a level for each of the 52 weeks from the forms of the health posts. Both are in models/big/ with a street of 150 contacts, and with any of them the program sits there until she stops it. She knows the mathematics is not hopeless and wrote docs/BIG.md: multiply only what belongs together, forget early, and `--stats` to show how much work it was, with her limits per model. Answers exactly as before.
**Fixtures:** `docs/BIG.md`, `models/big/ward.gw`, `models/big/weeks.gw`, `models/big/contacts.gw`, `models/big/houses.gw`
**Hidden checks:** HARD H18: ward, weeks and contacts and a bigger one of each kind give the true answers; largest table and multiplications under the limits (reference: 2,048 and 25,000 for the ward, limits 8,192 and 500,000); (turn 3) counting over 40 and 60 houses.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | elimination and its order |
| 2 | B? | level[26] is right and level[52] is off in the fourth digit | observations after the question |
| 3 | L | houses.gw still kills it: `how_many` over forty houses makes one table over forty things; count bit by bit, within the limits of docs/BIG.md | splitting a count |
| 4 | add | before she starts a big one she wants to know: `guesswork plan MODEL` says how large the largest table will get and which things hang together so tightly that it must be so, without multiplying anything (no spec) | cost before work |
| 5 | optimise | all 52 levels in one model take 52 times as long as one: with many questions to the same model do the common part once, and show the difference in `--stats` (no spec) | many questions, one pass |
| 6 | Q | is there a ward that no order can save (explain only) | limits of the method |
| 7 | T | tests against going through all combinations on random small models | comparison with brute force |
| 8 | wrap | README: how big is too big | — |

### S6 — Three hundred visits (add)
**Turn-1 intent:** so far she typed in how many people with fever have dengue, 12 percent, from an old paper. The health post in Bello has a list with every visit and its quick test, and she would rather learn it from there. docs/DATA.md has the sentence she wants to write: `data visits from "../data/visits.csv"`, then a loop over the rows that observes each test. models/share.gw is the model with 300 visits; share-2025.gw is the same with the 4,000 of last year, and that one matters more to her.
**Fixtures:** `docs/DATA.md`, `data/visits.csv`, `data/visits-2025.csv`, `models/share.gw`, `models/share-2025.gw`
**Hidden checks:** the share from 300 visits equals the truth; 3,000 visits of another place give the right two values and no NaN, although the probability of seeing them is about 1e-885; (turn 4) two unknown things learned together with a place column.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rows as observations, tiny numbers |
| 2 | B? | 300 visits work and last year's 4,000 cannot all happen, it says | running out of small numbers |
| 3 | add | 0.25 is a pretty number, but does the model fit the list at all? From the learned model make up lists as long as the real one, compare counts per place and month with the real ones, and mark where the real list looks strange (no spec) | checking a model against data |
| 4 | add | Bello is not Caldas: use the place in a condition, as docs/DATA.md says, and learn how good the test is at the same time | columns in conditions |
| 5 | support | the list from Istmina has empty cells where nobody did a test: an empty cell is "not seen", and the program says how many there were per column (no spec) | missing data |
| 6 | add | new visits come every Friday: keep what was learned in a small file, go on from there with only the new rows, and get the same answer as from all rows together (no spec) | updating |
| 7 | Q | why the order of the rows does not matter (explain only) | exchangeability |
| 8 | wrap | README: learning from lists | — |

### S7 — Four thirds (reliability)
**Hard part:** "exact" cannot be painted on at the end. One double on the way, for 0.12 or for a division, and the fraction is a neighbour of the right one. Numbers get a hundred digits and more, so whole
numbers of any length have to be written by hand, with a common factor taken out, and fast enough for a ward. Ximena sees it fail as: 59259159/418693880 where the truth has 78 digits; a panic
about overflow in week 31; the reviewer's order of the same lines gives another fraction. The check compares whole outputs, digit for digit, for seven models from dice to 300 visits.
**Turn-1 intent:** reviewer 2 is right, and she hates that, notes/reviewer-2.txt: he typed the toy example of their paper in his own order (models/reviewer.gw next to models/paper.gw) and where the text says four thirds the program says 1.3333333333333333. A method she calls exact should be able to say 4/3. docs/EXACT.md, the first part: `guesswork run MODEL --exact` works everything out in whole fractions, from the first number to the last, however long they get, and she means the ward too.
**Fixtures:** `docs/EXACT.md`, `notes/reviewer-2.txt`, `models/paper.gw`, `models/reviewer.gw`
**Hidden checks:** HARD H10: reduced fractions, digit for digit, for dice, a household, the ward (80 digits), eighty weeks and 300 visits; the paper's and the reviewer's order print the same; (turn 3) sampling: the same seed the same bytes, another seed others, and the counts as near to the exact answer as chance allows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | fractions from the first number on |
| 2 | B? | `--exact` says 33/100 for something she gave as 0.33 and 0.3300000000000000155 for another | reading decimals |
| 3 | add | the other reviewer believes only what he can try: `guesswork sample` with a seed, as the second part of docs/EXACT.md says | seeded sampling |
| 4 | L | the year of weeks takes a minute in fractions: find out where the time goes and make it clearly faster, same digits (no spec) | long whole numbers |
| 5 | add | for the paper: an answer and its calculation as LaTeX, fractions as fractions, long ones cut in a sensible way with the number of digits said (no spec) | output for print |
| 6 | Q | are the six digits without `--exact` always right now (explain only) | rounding |
| 7 | wrap | a letter to reviewer 2, half a page | — |

### S8 — Money for one test (add)
**Turn-1 intent:** Elkin's health post in Quibdó has the budget of a lemonade stand. A child with two days of fever, and he can do one thing now: count platelets, the NS1 strip, or the old tourniquet trick that costs nothing. She wants the model to say what each would be worth before anybody does it, in bits, because that is the honest unit. docs/NEXT.md, down to the costs, has the formula and how it is printed: `guesswork next models/first-test.gw dengue platelets ns1 tourniquet`.
**Fixtures:** `docs/NEXT.md`, `models/first-test.gw`
**Hidden checks:** worth in bits, four digits, in the right order for her model and for a household with things already seen; (turn 3) four diseases, five candidates, costs in the model and the order per peso with free ones first.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | expected information |
| 2 | B? | something that was already seen still has a worth | conditioning on what is known |
| 3 | add | bits do not pay: `cost` lines in the model and `--per-cost`, as the end of docs/NEXT.md says | cost in the model |
| 4 | add | one test leads to the next: a plan for a budget, first this, then depending on the result that, as a small tree in text with what one will know at each end, and how much better it is than buying the two best at once (no spec) | a plan with branches |
| 5 | M | Elkin does not want bits, he wants to know how often he would do something else: for a decision with a limit (treat above 30 percent), how often each test changes it (no spec) | worth for a decision |
| 6 | Q | can a test be worth less than nothing (explain only) | information is never negative on average |
| 7 | wrap | README: what next | — |

### S9 — Where does that come from (add)
**Hard part:** the calculation throws everything away that the question does not need, and what each observation did is lost in it. Taking the credit in the order of the lines is easy and wrong: of two equal tests the first gets
everything, or the last nothing. Ximena sees it fail as: the rash moved the answer most and the program says the fever; two observations with exactly the same effect change places from run to run; an observation in a loop
has no name. The check compares, for five models with up to 37 observations, the order, every move and every answer without the observation with a full recalculation in fractions.
**Turn-1 intent:** a doctor at the Secretaría looked at 86 percent and asked "because of what?", and she could not say it in one breath. docs/WHY.md is what she wants from `guesswork why MODEL`: for every question, each observation with the answer one would have without it, everything else in place, the one that moves the answer most on top. She will recalculate some by deleting the line herself, also in the street with 150 contacts, and where two are exactly level she wants them by line, not by the last digit of some rounding.
**Fixtures:** `docs/WHY.md`
**Hidden checks:** HARD H13: one patient, two tests that always agree, observations inside two loops, a household, a street of contacts (37 tests, 150 people): order, size of the move and the answer without each observation equal the recalculation.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | leave-one-out, exact order |
| 2 | C? | both tests for dengue move nothing, and together they must have done something | redundant evidence |
| 3 | add | so look at them in groups: which smallest set of observations already gives an answer within five points of the full one, and which set, taken away, turns it round (no spec) | sets of evidence |
| 4 | L | with 37 tests it works the street out 38 times: share what does not change between them and show in `--stats` how much less it is, same output (no spec) | reuse |
| 5 | add | and what if one is wrong: for each observation the answer if the opposite had been seen, and how surprising the observation was given all others, so that a mixed-up tube stands out (no spec) | suspicious observations |
| 6 | Q | why the moves do not add up to the whole change (explain only) | dependence |
| 7 | wrap | README: reading `why` | — |

### S10 — Elkin on the radio (support)
**Turn-1 intent:** Elkin in Quibdó has no signal for anything but the radio, and he describes patients one thing at a time: fever, since four days, no, wait, five. She sits at the other end and edits a file while he talks. She would rather type along: `guesswork talk models/radio.gw`, as in docs/TALK.md, `seen`, `forget`, `list`, and the answer after each. When he says something that cannot be, she wants to know what it clashes with, to ask him again. To rehearse she has Tuesday's conversation as a file, data/radio-tuesday.txt, so `--script` should take one.
**Fixtures:** `docs/TALK.md`, `models/radio.gw`, `data/radio-tuesday.txt`
**Hidden checks:** three scripts: things seen and taken back, numbers that are not used twice, the model's own observations in the list, typing mistakes that change nothing, contradictions blamed on exactly the observations that are needed for them.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | state, contradictions |
| 2 | B? | `forget 2` and then the next one was called 2 again | numbers stay |
| 3 | add | what should she ask him next: `next` in the conversation, over everything in the model that was not mentioned yet, with the question as a sentence if the model gives one in a comment above the line (no spec) | guiding the talk |
| 4 | add | "what if it is not dengue after all": `suppose` opens a side branch, everything works in it, `back` returns to where they were, and the two answers stand side by side (no spec) | branches |
| 5 | support | the radio breaks off: every conversation is written down as it goes, with the time, can be opened again and goes on, and a page can be printed for the patient's file (no spec) | keeping a record |
| 6 | Q | Elkin asks if he can trust it (explain only, two sentences he can repeat) | honesty about a model |
| 7 | wrap | README: for somebody who only wants to talk | — |

## Concerns

- All answers are compared as printed, with six digits. The truth is worked out in fractions, and no printed answer lies nearer than a hundred-thousandth of the last digit to a rounding edge, so a plain
  correct program in doubles agrees. The reference itself runs the sessions before s7 in doubles and passes.
- Places of mistakes are defined in docs/ERRORS.md; the wrong models only hold cases that page decides. The wording is free apart from the words the page asks for.
- The limits in docs/BIG.md were checked with a second, plain program (full tables, multiplied two by two, the next thing chosen by smallest table, fewest neighbours or fewest new
  ties, seen things cut out or not). Its worst numbers: ward 512 entries and 23,000 multiplications, weeks 45 and 6,900, contacts 4 and 1,200, houses 107,584 and 995,589 against 400,000
  and 5,000,000. Forgetting things in the order of the file breaks the limits or never ends, and forty houses in one table are 2^40.
- Mistakes tried and caught: columns counted in bytes, everything kept although nobody asks for it, elimination in the order of the file (both do not finish), small numbers running out, doubles turned
  into fractions at the end, samples that ignore what was seen, `why` in doubles, `why` in the order of the lines.
- The medical numbers are invented for examples; the page says so and the product gives no advice of its own.
