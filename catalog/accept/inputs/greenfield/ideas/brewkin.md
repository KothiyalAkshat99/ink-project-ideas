# brewkin — a flask in a text file (Rust, terminal)

**Status:** more50 #29 · **Domain:** chemistry, numerical methods, chance · **Platform:** Rust command line and terminal; no network, no windows · **Hard milestones:**
H10@s3, H12@s5, H5@s7, H13@s9

**Persona:** Fatoumata Keïta, 32, she, Dakar. She works on reactions that change colour and back again, shares a lab with two others and a generator. She is curious, always tries ten times as much and a tenth first, laughs when nonsense comes out and then does not let go until she knows why. Chemistry and the
mathematics of it she knows well, Rust a little. What she underestimates is that a computer can be wrong in a smooth, convincing curve, and that line three of a file is not the third line for long.

**Why this tool:** she writes reactions on paper all day and wants to type them like this and play: turn every knob, see the colours come and go, and then be told which reaction is behind it.

**What exists:** COPASI (Artistic License) and Tellurium (Apache) are large programs with windows or Python packages and models in XML, StochKit (BSD) does only chance. None of them is one small program for a terminal that reads `A + B -> C : 0.5`, balances in whole numbers and gives all independent balances,
gives the same random numbers on every machine, and answers "who drives it" in one list.

## Stack

Rust 1.100, standard library, `std::thread`. Hand-written: the reader, an implicit method with step control, whole numbers of any needed length, Gillespie, the screen. No crates, so no linear algebra either; the networks have at most a dozen substances.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | std only |
| Assets | PASS | short text files, written by a script |
| Testable | PASS | a second laboratory in Python with another method works out every number while it checks; chance is laid down bit by bit |
| Reachable | PASS | `gen/refbrew.py` passes every check, most in a second |
| Size | PASS | less than 0.1 MB |

## Assets

See `assets/brewkin/ASSETS.md`. Her folder: `docs/` (a page per topic, with their sessions), single networks, folders by topic.

## Product thinking

**Vision.** Write it as on paper, turn every knob, and be told why.

**Core model.** `Network` (substances in order, amounts, units), `Reaction` (left, right, constant, line, name), `Run` (times, amounts), `Setting` (a knob and its values), `Formula` (atoms, charge), `Chance` (per run), `Answer` (per reaction).

**Planted clashes.**
- **X1 (s1 → s5):** a step forward with the rates of now is right for a flask and hopeless for a millionth of a second beside a day.
- **X2 (s2 → s8):** `k3` is short to type, and is another reaction as soon as a line is added.
- **X3 (s1 → s4):** amounts are numbers without a unit, and the rate constant of `nothing -> B` changes otherwise than that of `A + B`.
- **X4 (s1 → s7):** amounts are decimals, until there are fifty molecules.
- **X5 (s9 itself):** who made the most and who drives are two questions.

**Done at month 10.** A folder of networks she and the hospital use, whose curves she trusts and whose random runs a colleague can repeat.

**Prompt guards.** Rust standard library only, no crates, no window, no browser. Whole numbers are whole numbers.

**Test surface.** `run FILE --until T (--every D | --at T,..) [--in h,mM] [--stats]`; `sweep FILE --until T --set X=.. --show ..`; `balance FILE`; `try FILE [--keys K --dump D]`; `random FILE --until T --every D --runs N --seed S [--threads N] [--one R]`; `names FILE`; `why FILE --until T --product P [--drivers]`; `steady FILE`; `kept FILE`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **A + B -> C** (add) | — | Fatoumata is a chemist in Dakar and writes reactions on paper all day. She wants to write them for the computer in the same way, one per line with its rate constant behind it, and get the amounts over time as a table: `target/release/brewkin run decay.net --until 10 --every 1`, and brown.net, the brown gas in the flask. Rust without crates, there is no internet in the lab. How a file looks and how right the numbers have to be is in docs/NETWORK.md. | drawing; the model as text | `docs/NETWORK.md`, `decay.net`, `brown.net` |
| 2 | **Every knob** (add) | — | now she wants to turn the knobs: clock.net with five values of the third constant from a tenth to ten and three amounts of A, all at once, and from each run only what interests her, the highest point of B, when B reaches a certain amount, what is left of C. One line per combination, to look at or for her spreadsheet. docs/SWEEP.md has the words for it. | a picture of a sweep; solving for a knob; resuming | `docs/SWEEP.md`, `clock.net` |
| 3 | **Sixteen HCl** (add) | H10 | for the students' course she balances equations by hand, permanganate and hydrochloric acid and worse, and half of the textbooks have mistakes in them. The program knows what a reaction is, so it should do that as well: `target/release/brewkin balance reactions.txt`, one equation per line without numbers. It must be whole numbers and it must be right, also for the long ones, and some have more than one answer. docs/BALANCE.md says how formulas look and what to print then. | stoichiometry; redox | `docs/BALANCE.md`, `reactions.txt` |
| 4 | **Minutes and nanomol** (support) | — | Dr. Sow from the dialysis ward has heard of it and sent hospital/clot.net, in minutes and nanomol like everything there. She has converted the constants by hand, wrongly. Now a file should say itself what its units are, and everything in it and the table should be in them, or in others if one asks. docs/UNITS.md, at first without `use`. | constants between units; comparing with data; least squares | `docs/UNITS.md`, `hospital/clot.net`, `hospital/ward.net` |
| 5 | **A millionth of a second, and a day** (optimise) | H12 | robertson.net in stiff/ has only three reactions, and the program has been working on it since yesterday. She knows the reason: one of them takes less than a thousandth of a second, one a minute, and she wants to see a day, or a thousand years. light.net, a plant that the light is switched off for, is not better. docs/STIFF.md says what she knows about it and how many steps she would find decent. | seeing the method work; reuse; events | `docs/STIFF.md`, `stiff/robertson.net`, `stiff/light.net` |
| 6 | **Playing** (add) | — | what she really wants is to sit in front of it and play: the curves on the screen, one key makes a constant ten times greater and the curves move. `target/release/brewkin try clock.net`. The connection to the lab computer breaks off all the time, so the same has to work with the keys in a file and all screens written into another, like keys.txt. How the screen is laid out, column by column, is in docs/SCREEN.md. | comparing; scales; from playing to a file | `docs/SCREEN.md`, `keys.txt`, `clock.net` |
| 7 | **Fifty molecules** (add) | H5 | a biologist showed her gene.net: one gene, a few messages, some hundred proteins. With amounts like 0.37 of a message her curves are nonsense there. It has to be run molecule by molecule, with chance, a few thousand times, and then the mean and how much it varies. She wants to send it to the biologist, and he has to get the same numbers on his computer with its eight cores. Gillespie's way, and how the random numbers are made, stand in docs/RANDOM.md. | one of many; distributions; waiting times | `docs/RANDOM.md`, `gene.net` |
| 8 | **Which one was k3?** (remove) | — | she has sent a colleague the wrong table. She had put a line into the file, and from then on `k3` was another reaction, and the sweep ran happily. She never wants to count lines again. Reactions get names, and `--set k3` is refused, with the line that it would have been. docs/NOSWEEP.md; named.net is how she wants to write it from now on. | changing files carefully; moving over; every place that counts; structure | `docs/NOSWEEP.md`, `named.net`, `clock.net` |
| 9 | **Who drives it** (add) | H13 | in relay/relay.net everything goes from A over B and C to P, and she can see that P comes slowly, but with twenty reactions she cannot see any more because of whom. In paths.net there are two ways to P. She wants to ask for the product: who made it, and, which is another question, whose constant would change it the most. Both lists are described in docs/WHY.md. | paths; reducing a model; change of the driver | `docs/WHY.md`, `relay/relay.net`, `relay/paths.net` |
| 10 | **Blue, gold, blue** (reliability) | — | most of her flasks come to rest, and she types ever greater times to see where. So she asked for a day, then a week, and brussels.net simply goes on swinging, for ever. She wants to ask where a network ends: the amounts, whether it would come back if one pushed it, and if it never rests then this should be said, with how long one swing takes. docs/STEADY.md, first half. | sums that cannot change; where behaviour changes; several resting places | `docs/STEADY.md`, `rest/brussels.net`, `rest/enzyme.net` |

Shape: a flask; every knob; whole numbers, the first hard beat; the hospital's units; a millionth of a second and a day; a screen to play at; fifty molecules; a short name that lied; the question who drives it; and reactions that never come to rest.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — A + B -> C (add)
**Turn-1 intent:** Fatoumata is a chemist in Dakar and writes reactions on paper all day. She wants to write them for the computer in the same way, one per line with its rate constant behind it, and get the amounts over time as a table: `target/release/brewkin run decay.net --until 10 --every 1`, and brown.net, the brown gas in the flask. Rust without crates, there is no internet in the lab. How a file looks and how right the numbers have to be is in docs/NETWORK.md.
**Fixtures:** `docs/NETWORK.md`, `decay.net`, `brown.net`
**Hidden checks:** four networks: both ways, three of one substance, inflow and outflow, names like `Fe(CN)6` and `H+`; four files with a mistake, by line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading, rates, steps with control of the error |
| 2 | B? | `H+` is torn apart at the plus | names |
| 3 | add | the curves in the terminal as small lines, one under the other, each with its greatest value, at most as wide as the window (no spec) | drawing |
| 4 | add | write the equations out as on paper, d[A]/dt = ..., with the right exponents, for her notebook (no spec) | the model as text |
| 5 | Q | how does it know that a step was too long (explain only) | error control |
| 6 | T | reactions whose result she can work out by hand | unit tests |
| 7 | wrap | README with the language | — |

### S2 — Every knob (add)
**Turn-1 intent:** now she wants to turn the knobs: clock.net with five values of the third constant from a tenth to ten and three amounts of A, all at once, and from each run only what interests her, the highest point of B, when B reaches a certain amount, what is left of C. One line per combination, to look at or for her spreadsheet. docs/SWEEP.md has the words for it.
**Fixtures:** `docs/SWEEP.md`, `clock.net`
**Hidden checks:** three sweeps with two knobs or one: order of lines, steps as factors and as distances, peaks that lie between two steps, times at which an amount is reached or never.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | combinations, events between steps |
| 2 | C? | the greatest B is a little smaller than in the table of `run` | peaks between steps |
| 3 | add | two knobs as a map in the terminal: one across, one down, the value as a sign from light to dark (no spec) | a picture of a sweep |
| 4 | add | the other way: which value of k2 gives 0.3 of B after ten seconds, found by itself, and said if there are two (no spec) | solving for a knob |
| 5 | support | a sweep over ten thousand combinations was stopped by the power cut: go on where it stopped (no spec) | resuming |
| 6 | Q | why steps as factors and not as distances (explain only) | scales |
| 7 | wrap | README: sweeps | — |

### S3 — Sixteen HCl (add)
**Hard part:** the numbers in front come from a system of equations that has to be solved without any decimal, in whole numbers of seventeen digits if need be; and if there is more than one independent solution, all have to be found, with no substance on the wrong side. Fatoumata sees it fail as: long equations
come out with a number that is off by one; an equation gets one answer and her textbook has another, and both are right; charge is forgotten. The check counts every atom itself, in fractions, and how many independent balances there are.
**Turn-1 intent:** for the students' course she balances equations by hand, permanganate and hydrochloric acid and worse, and half of the textbooks have mistakes in them. The program knows what a reaction is, so it should do that as well: `target/release/brewkin balance reactions.txt`, one equation per line without numbers. It must be whole numbers and it must be right, also for the long ones, and some have more than one answer. docs/BALANCE.md says how formulas look and what to print then.
**Fixtures:** `docs/BALANCE.md`, `reactions.txt`
**Hidden checks:** HARD H10: 26 equations: brackets in brackets, crystal water, charges, electrons, polymers whose numbers have 17 digits; four with 2 to 4 independent balances; some that cannot be balanced; lines that are no equation.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | formulas, whole numbers, all solutions |
| 2 | C? | for H2O2 and permanganate her textbook has 5 and 2, and the program says two independent balances | being right against a book |
| 3 | add | how much of what: from 10 g of permanganate, how many grams of each, what is left over, with a table of atomic weights she types in (no spec) | stoichiometry |
| 4 | add | who gives electrons and who takes them: the oxidation number of each atom by the usual rules, and which change (no spec) | redox |
| 5 | Q | how can an equation have infinitely many balances (explain only, for the students) | independent solutions |
| 6 | T | the twenty equations of the course as tests | unit tests |
| 7 | wrap | README: balancing | — |

### S4 — Minutes and nanomol (support)
**Turn-1 intent:** Dr. Sow from the dialysis ward has heard of it and sent hospital/clot.net, in minutes and nanomol like everything there. She has converted the constants by hand, wrongly. Now a file should say itself what its units are, and everything in it and the table should be in them, or in others if one asks. docs/UNITS.md, at first without `use`.
**Fixtures:** `docs/UNITS.md`, `hospital/clot.net`, `hospital/ward.net`
**Hidden checks:** four units of time and of amount, inflow, second and third order; the table in other units; files without units as before; (turn 3) files that use files in other units.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | units where a number is read |
| 2 | B? | `--until 60` is taken as seconds | all numbers of one command |
| 3 | add | ward.net takes over the reactions of clot.net, last part of the page but one | constants between units |
| 4 | add | measured points from the ward, a small table with gaps: how well does the network fit, per substance and where worst (no spec) | comparing with data |
| 5 | add | and fit two constants to them, with how sure each is, without running away to nonsense (no spec) | least squares |
| 6 | Q | why has the constant of `nothing -> B` another unit (explain only) | dimensions |
| 7 | wrap | README: units | — |

### S5 — A millionth of a second, and a day (optimise)
**Hard part:** if one reaction is ten powers of ten faster than another, every method that steps forward has to take the small steps for all of the time. One has to solve equations in each step with the matrix of all derivatives, choose the length by the error, and stay above zero. Fatoumata sees it fail as: it
never ends; it ends with an amount of -1e-5, or with a smooth curve that is wrong by a third. The check compares with another method of order five and counts steps and rates.
**Turn-1 intent:** robertson.net in stiff/ has only three reactions, and the program has been working on it since yesterday. She knows the reason: one of them takes less than a thousandth of a second, one a minute, and she wants to see a day, or a thousand years. light.net, a plant that the light is switched off for, is not better. docs/STIFF.md says what she knows about it and how many steps she would find decent.
**Fixtures:** `docs/STIFF.md`, `stiff/robertson.net`, `stiff/light.net`
**Hidden checks:** HARD H12: five networks between microseconds and years: right to a thousandth, at most 5,000 steps and 50,000 rates (reference 80 to 900 steps); one that swings; a small one as exact as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | an implicit method with step control |
| 2 | B? | B is -3e-12 for a moment | amounts below zero |
| 3 | add | show where the steps were long and short over the time, and which substance made them short (no spec) | seeing the method work |
| 4 | L | a sweep of 400 runs is slow now, and neighbouring runs are nearly the same: what can be kept from one to the next, with numbers (no spec) | reuse |
| 5 | add | knobs that are turned while it runs: `at 30 A += 0.5` in the file, light on and off (no spec) | events |
| 6 | Q | could it choose the method by itself, and how would it notice (explain only) | stiffness |
| 7 | wrap | README: what it does and how right it is | — |

### S6 — Playing (add)
**Turn-1 intent:** what she really wants is to sit in front of it and play: the curves on the screen, one key makes a constant ten times greater and the curves move. `target/release/brewkin try clock.net`. The connection to the lab computer breaks off all the time, so the same has to work with the keys in a file and all screens written into another, like keys.txt. How the screen is laid out, column by column, is in docs/SCREEN.md.
**Fixtures:** `docs/SCREEN.md`, `keys.txt`, `clock.net`
**Hidden checks:** screens for three files of keys: every place of every curve, hidden curves, the scale, changing constants and amounts, round and round, longer and shorter.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | drawing from a run, keys |
| 2 | B? | two curves lie on each other and the wrong letter is seen | order |
| 3 | add | keep the last curves as dots behind the new ones, to see what the knob did (no spec) | comparing |
| 4 | add | a logarithmic scale, for time and for amounts, because half of her curves are a line at the bottom (no spec) | scales |
| 5 | M | save what one has turned as a new file, with a comment on what was changed from what (no spec) | from playing to a file |
| 6 | T | a game she plays for the students, recorded as a test | keys as tests |
| 7 | wrap | README: the screen | — |

### S7 — Fifty molecules (add)
**Hard part:** chance has to be the same for everybody: run 17 gets its numbers whoever works on it, the reactions are added up in one order, and means and variances must not depend on how the runs were divided. Fatoumata sees it fail as: eight threads give another last digit than one; two of the same molecule react
though there is only one; when everything has died the rest of the table is missing. The check compares whole tables byte for byte with a second program for five numbers of threads.
**Turn-1 intent:** a biologist showed her gene.net: one gene, a few messages, some hundred proteins. With amounts like 0.37 of a message her curves are nonsense there. It has to be run molecule by molecule, with chance, a few thousand times, and then the mean and how much it varies. She wants to send it to the biologist, and he has to get the same numbers on his computer with its eight cores. Gillespie's way, and how the random numbers are made, stand in docs/RANDOM.md.
**Fixtures:** `docs/RANDOM.md`, `gene.net`
**Hidden checks:** HARD H5: three networks, 2,000 to 5,000 runs, 1, 3, 4, 7 and 8 threads, whole tables byte for byte; two or three of the same; a population that dies out; (turn 3) one run alone.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | chance by the page, whole sums |
| 2 | C? | the mean is not what `run` gives for the same file, with `2 A` | what is different with few |
| 3 | add | she wants to see one single run, `--one`, last point of the page | one of many |
| 4 | add | how often was what: a histogram of P at the end, in the terminal, and whether it has two hills (no spec) | distributions |
| 5 | add | how long until the rabbits are dead: the time until an amount is 0, over all runs, with how many never (no spec) | waiting times |
| 6 | Q | why are sums of whole numbers the trick (explain only) | exact sums |
| 7 | wrap | README: chance | — |

### S8 — Which one was k3? (remove)
**Turn-1 intent:** she has sent a colleague the wrong table. She had put a line into the file, and from then on `k3` was another reaction, and the sweep ran happily. She never wants to count lines again. Reactions get names, and `--set k3` is refused, with the line that it would have been. docs/NOSWEEP.md; named.net is how she wants to write it from now on.
**Fixtures:** `docs/NOSWEEP.md`, `named.net`, `clock.net`
**Hidden checks:** the sentence with the right line; names for both directions in a sweep; (turn 3) old files get names and stay as they are otherwise; (turn 5) names on the screen.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | names instead of positions |
| 2 | B? | a substance is called k3 in one of her files | who comes first |
| 3 | support | for her forty old files: `brewkin names`, third point | changing files carefully |
| 4 | add | an old command line, translated: which names `--set k3=` and `--set k7=` would have meant in a given file (no spec) | moving over |
| 5 | support | the screen shows k1, k2 as well, last point | every place that counts |
| 6 | refactor | reactions are looked up by number in five places, she has seen: one place (no spec) | structure |
| 7 | wrap | changelog, and a line to the colleague | — |

### S9 — Who drives it (add)
**Hard part:** the last step makes all of the product and decides nothing; the slow one far in front decides; a poison that never touches the product can be the strongest of all. For that one has to know how the product changes with each constant, small numbers that drown in errors if one takes two runs and subtracts
them carelessly. Fatoumata sees it fail as: the last step is named; the sign is wrong; numbers that change when the tolerance does. The check works out the derivatives from their own equations with another method.
**Turn-1 intent:** in relay/relay.net everything goes from A over B and C to P, and she can see that P comes slowly, but with twenty reactions she cannot see any more because of whom. In paths.net there are two ways to P. She wants to ask for the product: who made it, and, which is another question, whose constant would change it the most. Both lists are described in docs/WHY.md.
**Fixtures:** `docs/WHY.md`, `relay/relay.net`, `relay/paths.net`
**Hidden checks:** HARD H13: five networks for the drivers, to 0.001 and in the right order: a slow step, two ways, a poison, a greatest maker that is no driver, feedback; four for what was made and used, also where a reaction has P on both sides.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | derivatives by constants, integrals |
| 2 | C? | path2 makes the most, and its number in the second list is tiny | two questions |
| 3 | add | the ways themselves: follow P back to A, with how much went over each way, loops counted once (no spec) | paths |
| 4 | add | what can go: remove reactions as long as P stays within one per cent, and show the small network that is left (no spec) | reducing a model |
| 5 | add | drivers over the time, as a strip under the curve: who was it at the beginning, who at the end (no spec) | change of the driver |
| 6 | Q | the numbers of all constants add up to nearly 0 for a network at rest, why (explain only) | a check by theory |
| 7 | wrap | README: the two lists | — |

### S10 — Blue, gold, blue (reliability)
**Turn-1 intent:** most of her flasks come to rest, and she types ever greater times to see where. So she asked for a day, then a week, and brussels.net simply goes on swinging, for ever. She wants to ask where a network ends: the amounts, whether it would come back if one pushed it, and if it never rests then this should be said, with how long one swing takes. docs/STEADY.md, first half.
**Fixtures:** `docs/STEADY.md`, `rest/brussels.net`, `rest/enzyme.net`
**Hidden checks:** six networks: one that swings, one that swings at first only, one that grows without end, one that rests and would not come back; amounts that are kept do not count as unstable; (turn 3) what is kept, in whole numbers.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | rest, stability, swings |
| 2 | B? | the enzyme is called not stable because E + ES cannot change | zeros that mean something |
| 3 | add | then she wants to see what is kept, second half of the page | sums that cannot change |
| 4 | add | at which value of a constant does it begin to swing: find it to three digits between two values, and draw rest and swings over the constant (no spec) | where behaviour changes |
| 5 | add | two ends: start it from fifty places and say how many different ends there are, and from where one gets to which (no spec) | several resting places |
| 6 | T | Robertson, the plant, Prigogine as tests with their known numbers | regression |
| 7 | wrap | README for the hospital and the biologist | — |

## Concerns

- Numbers are compared with a second method within the limits on her pages; both methods and, for Robertson, the published values agree far better than that.
- `steps` and `rates` are counted by the program itself. A count below ten or fewer rates than steps is refused, more cannot be seen from outside; a program that really goes forward step by step runs into the time limit of the check.
- Random tables depend on the last bit of `ln`, which could move an event over a printed time only by a coincidence that does not happen in these files.
- The reference was written in Python, not in Rust, because there is no Rust on the computer where the card was made; nothing in it needs more than the standard library.
- Mistakes tried and caught: fractions as decimals, one balance where there are more, chance per thread, the last step as driver, P on both sides counted fully, `k3` still taken, and explicit steps (26,000 steps for the first millisecond of one file).
