# tallyroom — a counting room for small elections: every round on the wall, votes passed on to the last fraction, the story of any one ballot, how close it really was, and old counts under the rules of their year (C#, no web)

**Status:** more50 card #47 · **Domain:** elections in clubs and co-operatives · **Depth:** 4/5 · **Platform:** one .NET console program over folders of plain text; no network, no accounts ·
**Hard milestones:** H10@s3, H13@s5, H18@s7, H16@s9

**Persona:** Thabiso Mokoena, 31, he, Bloemfontein, South Africa. Thabiso writes the software of three housing co-operatives (rents, repairs, waiting lists; all invented) and is the person everybody trusts with the ballot box because he belongs to no side. He expects arguments and likes them, as long as they are about the right thing; he writes in whole calm sentences, quotes the person he disagrees with fairly, and asks
"who would be against this, and why". His weak spot is openness: he thinks that whatever is true may be shown to everybody at once, and he has to learn twice what a number on a screen or a door does to people. He also takes his own co-op's rules for the rules.

**Why now:** the vote for a chair is on 7 November, last year's laptop asked for an update in round 3, and half the hall still thinks Johan was robbed. Johan does not.

**What exists:** OpenTally (AGPL) and Droop count transferable votes well and speak to election officers; ElectionGuard is heavy cryptography for states; most clubs use a spreadsheet. None of them tells one voter in plain lines what their ballot did, says how many more people would have changed the result, or holds an old minute against the old annex.

**Place, concretely:** Bloemfontein shapes it in five ways. (1) Housing co-ops vote on paper in a hall with a queue around it, and the programme has to work without a connection. (2) Two people type each box, tired, with different habits. (3) Names are Sesotho, Afrikaans and Zulu, surnames with `van`, and a notice names people with respect. (4) Every co-op has its own annex of rules, some from 2016, kept in a cupboard.
(5) Trust is made in the open: names from a hat, dice on a table, ballots read aloud. The co-ops, people and votes are invented.

## Stack

**Language / toolchain:** C# on .NET 8 SDK, only the base library (`System.Numerics.BigInteger` for fractions, `System.Security.Cryptography.SHA256`), no NuGet; tests in a small console runner project in the repo.

| Package | Why | From |
|---|---|---|
| — | nothing: the .NET base library | — |

**Size:** 12 to 1,290 ballots, up to 12 candidates, up to 7 seats.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | `dotnet build` without packages |
| Assets | PASS | elections from a seeded maker, plain text |
| Testable objectively | PASS | exact fractions, fixed outputs; the answer of `close` is recounted by a tool, its number compared, its work counted |
| Reachable | PASS | `gen/ref.py` does all ten sessions; its `close` was held against brute force on 400 small elections and looks at 3,079 rounds where 10,000 are allowed |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/COUNT.md`, `chair/`, `notes/start.txt` | how a chair is counted; last year's 214 ballots | s1 |
| `docs/TYPING.md`, `typed/`, `notes/typing.txt` | two people type; a first tired try | s2 |
| `docs/COMMITTEE.md`, `committee/`, `notes/committee.txt` | passing votes on exactly; 210 ballots for three seats | s3 |
| `docs/QUEUE.md`, `queue/`, `notes/queue.txt` | how it stands; the notice for the door | s4 |
| `docs/FOLLOW.md`, `notes/follow.txt` | one ballot, round by round | s5 |
| `docs/SILENCE.md`, `notes/silence.txt` | nobody knows how it stands; closed boxes | s6 |
| `docs/CLOSE.md`, `notes/close.txt` | how many more would have changed it | s7 |
| `docs/RULES.md`, `rules/batho.txt`, `batho/`, `notes/batho.txt` | rules in files; another co-op's | s8 |
| `docs/YEARS.md`, `rules/2016.txt`, `rules/2019.txt`, `old/`, `notes/old.txt` | old rules, three old elections with what was published | s9 |
| `docs/SAMPLE.md`, `notes/dice.txt` | dice and papers | s10 |

Check-time only (`check_inputs/`): elections for every rule (ties, steps back, seven seats, tired typing, half-closed boxes, ten candidates, eight sets of rules), and `tools/closecheck.py`, which adds the ballots of an answer and counts again.

## Product thinking

**Vision.** A count is a story that anybody can retell: from the paper to the line, from the line to the round, from the round to the name; and whoever doubts gets a means to look, not a promise.

**Who uses it.** Thabiso; Anna and Tshepo who type; Mme Dineo who adds up every round; the woman with ballot 0147; Johan, who lost and read the rules; Batho Pele's chair; a girl of sixteen who does not believe computers.

**Core model.** `Election` (folder, candidates, draw, rules), `Ballot` (number, what is written, what counts), `Share` (an exact fraction), `Round` (who holds what, one thing that happens), `Journey` (a ballot through the rounds), `Rules` (a year's choices), `Claim` (what was published).

**Hard cores.**
- Passing votes on exactly, so that every round adds up to the number of ballots (H10).
- The same count told for any single ballot, and for any pile, without a second truth (H13).
- The true distance to another result, not the distance in the last round (H18).
- Counts of 2016 and 2019 as they were meant then (H16).

**Planted clashes (X).**
- **X1 (s1 → s3): a vote is a whole number.** True for a chair, and the type of every table; then a ballot is worth 25/77.
- **X2 (s4 → s6): how it stands.** The queue asks and he shows it; two men at the door use it.
- **X3 (s2 → s6): a box is a file.** It becomes a thing with a state: open, closed by two people.
- **X4 (s3 → s8, s9): the rules are the program.** Quota, ties, what is cut off, which ballots move: all of it was written as if there were one way.
- **X5 (s5 → s9): the ballot's story has exactly the numbers of the count**, also where an old rule loses some of it.

**Done at month 10.** Every round hangs on the wall and adds up, each voter can ask about their own paper, nobody knows anything before the last box is closed, Thursday's argument has a number, Batho Pele counts by its own annex, 2019 is as it was, and thirty papers read aloud agree with the machine.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | Every round on the wall (add) | — | the count of a chair; ballots with mistakes |
| 2 | Two people type (reliability) | — | comparing two typed files; decisions; printed numbers |
| 3 | Not a thousandth (add) | H10 | a committee with votes passed on exactly |
| 4 | The queue, and the door (support) | — | how it stands; the notice |
| 5 | Ballot 0147 (add) | H13 | one ballot's way; a pile |
| 6 | Nobody knows how it stands (remove) | — | no more numbers before the end; closed boxes |
| 7 | How close was it (add) | H18 | the fewest additional ballots that change the winner |
| 8 | Every co-op has its own (refactor) | — | rules in files and in sentences |
| 9 | 2019 (support) | H16 | old rules; holding a count against what was published |
| 10 | Dice (add) | — | a sample everybody can work out; what the hall read |

Shape: a hall (s1), two tired typists (s2), a retired maths teacher (s3), a queue (s4), one woman's question (s5), two men at a door (s6), a bet before Thursday (s7), another co-op's chair who is right (s8), a cupboard (s9), a girl who does not believe it (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Every round on the wall (add)
**Turn-1 intent:** Thabiso keeps the ballot box of a housing co-op in Bloemfontein; last year a spreadsheet broke down in round 3 and half the hall thinks Johan was robbed, and on 7 November they vote again. He wants tallyroom, a C# console program with only the .NET library. First step: `tallyroom count FOLDER` for the ballots in chair/, every round as docs/COUNT.md says, ties by the draw, for ballots without mistakes.
**Fixtures:** `docs/COUNT.md`, `chair/`, `notes/start.txt`.
**Hidden checks:** last year's chair; 23 ballots; nine candidates in four boxes; ties in every round; (R_mistakes) a box full of mistakes; (R_box) first names by box.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rounds, draw, blank ballots |
| 2 | Q | somebody had more than half in round 2. Why does it go on? | explaining a choice |
| 3 | add | a name twice, a letter nobody has, two names in one place: it counts as far as it is clear | partial reading |
| 4 | L | Johan's people want to see where his votes came from: behind each number in a round how many are new | change between rounds |
| 5 | add | box 2 was in the old hall; first names by box, for the people who carried it | grouping |
| 6 | T | round after round the sum is the number of ballots that count | invariant tests |
| 7 | wrap | README with the count of last year | — |

### S2 — Two people type (reliability)
**Turn-1 intent:** Anna typed box 1 alone and made one B a V; now two people type each box without speaking, and their files in typed/ look as tired as they were (notes/typing.txt). First step: `tallyroom match FOLDER` as docs/TYPING.md says up to "Decided": the same thing written differently is the same, real differences are listed, and `count` refuses while there are any.
**Fixtures:** `docs/TYPING.md`, `typed/`, `notes/typing.txt`.
**Hidden checks:** a typed day with differences, its count refused; two clean boxes typed in two styles; (R_decided) eleven boxes with decisions, matched and counted; (R_printed) numbers nobody printed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | tolerant reading, honest comparing |
| 2 | B? | Tshepo typed one ballot twice, differently. Which one is his? | difference inside a file |
| 3 | add | three people looked at the paper: their decision stands, and one paper did not exist | overrides with a trace |
| 4 | add | 110 papers were printed. A number 984 is in both files | plausibility by range |
| 5 | Q | if both make the same mistake? | limits of double typing |
| 6 | add | a list for the three of them: the differences in the order in which the papers lie, with a line to write on (no spec) | work sheet |
| 7 | wrap | — | — |

### S3 — Not a thousandth (add)
**Hard part:** (H10) votes are passed on as exact parts, round after round, and nothing is lost. Thabiso sees it fail as: 210 ballots come to 209.97 and Mme Dineo looks at him; two people with the same 41.33 are ordered by what is behind the last digit; after the third surplus the numbers are too big and turn negative. The check compares every round of six committees as whole numbers and fractions in lowest terms, among them 1,290 ballots for
seven seats, where fractions have sixty digits, and the line `together`. Floating point fails all of them, two decimals too.
**Turn-1 intent:** a committee of three; last time Refiloe had 92 and needed 53, and 39 people said their vote was for nothing (notes/committee.txt, committee/). First step: `count` for more than one seat, with votes passed on exactly as the rounds in docs/COMMITTEE.md say, fractions and all; the short form and people who step back come later.
**Fixtures:** `docs/COMMITTEE.md`, `committee/`, `notes/committee.txt`.
**Hidden checks:** HARD H10: five committees and one full of ties; a chair as before; (R_short) two decimals; (R_back) a committee and a chair with people who stepped back.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exact fractions, order of events in a round |
| 2 | C? | Mme Dineo takes round 2 and one ballot and checks 25/77 by hand. Show how it comes about | derivation |
| 3 | add | for the wall two decimals are enough, but the sum must stay 210 | display against truth |
| 4 | add | two people step back after the papers are printed | candidates on paper only |
| 5 | Q | why do all ballots of an elected one go on, and not only the last 39? | alternatives (an old rule did just that) |
| 6 | optimise | seven seats take long with fractions of sixty digits: group ballots that are the same | grouping without changing a number |
| 7 | wrap | — | — |

### S4 — The queue, and the door (support)
**Turn-1 intent:** the queue goes twice around the hall and everybody asks Thabiso how it stands, so he wants it on a screen (notes/queue.txt, queue/). First step: `tallyroom sofar FOLDER`, the first names from all boxes typed so far, as the first part of docs/QUEUE.md says, also before the first box is there.
**Fixtures:** `docs/QUEUE.md`, `queue/`, `notes/queue.txt`.
**Hidden checks:** two boxes, one, none, and boxes typed twice (after s6: the refusal); (R_notice) a committee, a chair, a small one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | partial data |
| 2 | M | refresh it every minute on the screen at the entrance, until a key is pressed (no spec) | loop without flicker |
| 3 | add | for the door: who is elected, by surname, no numbers and nobody who lost | tone, dates, names |
| 4 | B? | Anna van Rooyen stands under R | rule for surnames |
| 5 | add | the same notice in Sesotho and Afrikaans, words from a file that people who speak it can correct; one sheet with all three (no spec) | texts as data |
| 6 | wrap | — | — |

### S5 — Ballot 0147 (add)
**Hard part:** (H13) the count can be retold for any one ballot, with exactly the numbers of the count. Thabiso sees it fail as: the woman with 0147 is told that her whole vote elected C, although 3/19 of it went on; the parts at the end do not come to 1; rounds in which nothing happens to it are left out; or the story is worked out a second time and says another number than the wall. The check asks for about a
hundred ballots of two committees and a chair, compares every line, and compares whole piles with the numbers of `count`.
**Turn-1 intent:** a woman with the number 0147 asked: I wrote C first and C won, did you need me or not? (notes/follow.txt) First step: `tallyroom follow FOLDER NUMBER`, where that ballot lay in every round, what it was worth, what stayed with whom and where it ended, as docs/FOLLOW.md says up to "The other way round".
**Fixtures:** `docs/FOLLOW.md`, `notes/follow.txt`.
**Hidden checks:** HARD H13: ballots of two committees and a chair, blank, spoilt and unknown ones; the count unchanged; (R_pile) four piles.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | provenance out of the same count |
| 2 | Q | can somebody find out from this how a neighbour voted? | secrecy of numbers |
| 3 | add | Mme Dineo wants the other way round: which papers lie with A in round 3, and do they add up | pile |
| 4 | L | nobody reads nine lines that say the same: put equal rounds together when asked | compact form |
| 5 | add | a drawing for the wall: who passed how much to whom over all rounds, as lines of text with widths by votes (no spec) | flows |
| 6 | T | all ballots of an election told one by one give back the table of every round | property test |
| 7 | wrap | — | — |

### S6 — Nobody knows how it stands (remove)
**Turn-1 intent:** yesterday the screen said A 61, B 58, and two men at the door told people to go home because it was done; four went (notes/silence.txt). `sofar` goes, and nothing else says how it stands while a box is open, as docs/SILENCE.md says; boxes are closed by two people, and elections from before are counted as always.
**Fixtures:** `docs/SILENCE.md`, `notes/silence.txt`.
**Hidden checks:** the command refused; count and the story of a ballot refused with an open box, the box named; a closed election and last year's counted; a box closed by one person; what `match` says; (R_boxes) the list of boxes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, and closing the side doors |
| 2 | Q | does anything else give it away? the size of a file, the message of a refusal? | leaks |
| 3 | add | at the table they need to see which boxes are closed, when, and by whom | state without numbers |
| 4 | B? | Palesa closed a box and wrote her name twice | two different people |
| 5 | add | the queue still asks something: how long do I wait? from the numbers on the papers given out at two times, so many per hour, so many people before you; nothing about votes (no spec) | another answer to the same wish |
| 6 | refactor | every command asks one place whether it may speak | one gate |
| 7 | wrap | — | — |

### S7 — How close was it (add)
**Hard part:** (H18) the smallest number of additional ballots that would have made somebody else win, exactly, without trying every order in which people can go out. Thabiso sees it fail as: the program says ten, because Johan lost by nine, and six more for Tshepo, who was out in round 3, would have done it; the example it gives does not change the winner; or with ten candidates it is still running when the meeting
begins. The check adds the ballots of each answer and counts again, compares the number with the true smallest one for nine elections (a method held against brute force on 400 small ones), and reads the printed `rounds looked at` (at most 10,000 of 3.6 million orders). The margin of the last round fails six of nine.
**Turn-1 intent:** Johan lost by nine, his people say ten more and they know ten who were at work, Mpho's people say rubbish, and Thabiso thinks both are wrong (notes/close.txt). First step: `tallyroom close FOLDER`, the smallest number of additional ballots that gives another winner, with an example, as docs/CLOSE.md says, within its number of rounds looked at; the number for each loser comes later.
**Fixtures:** `docs/CLOSE.md`, `notes/close.txt`.
**Hidden checks:** HARD H18: last year's chair, four elections, ties, two with ten candidates, their counts; (R_each) every loser's number and its count; a committee is refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | search over orders with a bound |
| 2 | C? | six for Tshepo. Nobody in the hall will believe it. Show the rounds with them | counterfactual count |
| 3 | add | every loser wants to know it for themselves | targets, sharing work |
| 4 | Q | and if ten people had not come? or written it differently? | other distances |
| 5 | add | which single paper mattered most: is there a box without which another one would have won (no spec) | leaving out groups |
| 6 | T | for small elections every possible set of extra ballots | brute force as a witness |
| 7 | wrap | three sentences for Thursday, fair to both sides | — |

### S8 — Every co-op has its own (refactor)
**Turn-1 intent:** Batho Pele wants to use it, with a full quota and three names on the paper; Thabiso told their chair that it is wrong, and she said: it is ours, and she is right (notes/batho.txt, batho/). First step: the rules go out of the code into files as docs/RULES.md says, quota and ranks first; without a file nothing changes, and a rule nobody knows stops everything. Batho's ties come after.
**Fixtures:** `docs/RULES.md`, `rules/batho.txt`, `batho/`, `notes/batho.txt`.
**Hidden checks:** full share; two names; his own committee and chair as before; three wrong files; (R_ties) who was ahead before, alone, with the rest, for a chair, and what `close` says then; (R_words) sentences.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | choices as data, strict reading |
| 2 | Q | a full quota, three seats, 127 ballots: can it happen that nobody reaches it? | consequences of a rule |
| 3 | add | nobody reads files in a meeting: one sentence per rule | rules in words |
| 4 | add | ties by who was ahead before, and only then the draw | history in comparisons |
| 5 | add | the same ballots under two rules files side by side, what differs first and who is elected, so that a meeting can choose its rules before and not after a vote (no spec) | comparing rules |
| 6 | reliability | a rules file cannot be changed after the first box is closed: write down its fingerprint then | no late changes |
| 7 | wrap | — | — |

### S9 — 2019 (support)
**Hard part:** (H16) an old count is done again under the rules of its own year, to the last digit that was published then. Thabiso sees it fail as: 2019 is counted with today's exact fractions and somebody else is in; what was cut off after two decimals in 2019 is nowhere, and the sum is wrong without a word; in 2016 all ballots are passed on and not only those that came last; an honest old count is called stolen because
31.2 is not 31.20; or two digits that changed places are not seen. The check counts seven elections under five mixtures of old rules and the two old annexes, and holds published numbers, right and wrong ones, against them.
**Turn-1 intent:** somebody says 2019 was stolen as well; Thabiso typed the old minutes and found the annexes of 2016 and 2019, which are different rules (notes/old.txt, old/, rules/). First step: the three old rules of docs/YEARS.md (`values`, `surplus`, `empty`) in rules files, so that old/2016 and old/2019 are counted as they were then; holding them against what was published comes next.
**Fixtures:** `docs/YEARS.md`, `rules/2016.txt`, `rules/2019.txt`, `old/`, `notes/old.txt`.
**Hidden checks:** HARD H16: five mixtures, 2019 and 2016; his own committee as before; (R_verify) three honest counts, four that are not, the sentences.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | versions of one algorithm, what is lost made visible |
| 2 | Q | with the rules of today another person is in. What does that prove? | fairness to the past |
| 3 | add | hold it against published.csv and say every number that is different | comparing claims |
| 4 | C? | 2019, round 4, B: 28.52 and 28.25. Typed wrong, or counted wrong? | following one number |
| 5 | support | `follow` for ballots of 2019, with what was cut off from each | old rules in the story |
| 6 | add | one page for the meeting: what was said about 2019, what was found, in which words the annex says it (no spec) | a fair text |
| 7 | wrap | — | — |

### S10 — Dice (add)
**Turn-1 intent:** "and who says the computer is honest?", asked a girl of sixteen, and it was the best question of the evening (notes/dice.txt). First step: `tallyroom sample FOLDER --dice DIGITS --take N`, the papers to fetch and read aloud, worked out from dice thrown in front of everybody so that any other program finds the same ones, as docs/SAMPLE.md says; what the hall reads comes later.
**Fixtures:** `docs/SAMPLE.md`, `notes/dice.txt`.
**Hidden checks:** thirty of 214, more than there are, dice with zeros in front; (R_read) readings with differences, without, and of a paper nobody drew.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a public way to choose |
| 2 | T | how does the girl check it at home? an example she can do with any SHA-256 page, in the README | outside witness |
| 3 | add | thirty papers are read: which are different from what was typed, and would it change who is in | corrected count |
| 4 | Q | thirty were right. How sure are we now? | plain words for chance |
| 5 | add | how many papers must be read so that a wrong winner would show with nineteen chances in twenty, for a chair, from the number of `close` (no spec) | using the distance |
| 6 | refactor | one program for everything that reads ballots: boxes, decisions, what the hall read | one reader |
| 7 | wrap | a page for the next person who keeps the box | — |

## Concerns

- **Real elections:** co-ops, people and annexes are invented; the card says nothing about public elections, and the old rules are plausible mixtures, not those of a real body.
- **Secrecy:** ballot numbers are known only to the voter; the sessions ask what `follow` and `pile` give away.
- **Free answers:** any example with the smallest number is accepted by `closecheck.py`; only the number is compared.
- **Counted work:** `rounds looked at` is printed by the program; the bound is three times the reference on the worst case.
- **Later changes:** the `sofar` specs of s4 accept the refusal from s6 on; other outputs stay.
