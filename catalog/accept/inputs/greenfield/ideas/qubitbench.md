# qubitbench — a bench for quantum circuits (C++, terminal)

**Status:** more50 #28 · **Domain:** quantum computing, simulation, rewriting · **Platform:** C++ command line; no network, no windows · **Hard milestones:**
H18@s4, H5@s6, H19@s8, H13@s9

**Persona:** Hsu Wei-Ting, 28, they, Hsinchu. They write a thesis on error correction, mostly with pen and paper, and look after the lab course on Thursdays. Their theory is strong: they quote Gottesman from memory and see a wrong phase at a glance. Their engineering is weak and they say so: never used a debugger,
afraid of threads, surprised each time by memory. They are curious, change one thing and look, and cannot bear the word "approximately".

**Why this tool:** five notebooks in the group give three answers. They want one program of their own that they understand, to try out circuits and rules, and that never says "the same" if it is not.

**What exists:** Qiskit and Cirq (Apache) need Python with many packages, Stim (Apache) is made for codes only, Quantum++ (MIT) is a library. None of them is one small program for a computer with nothing but a compiler, which chooses per part of a circuit how to run it, takes one's own rules as a text file,
refuses them with the first input where they fail, and finds the gate that a student has turned round.

## Stack

C++20 with GCC 13, CMake and Ninja, `std::thread`. No BLAS, no Eigen. Hand-written: states, rows of signs for Clifford circuits, the OpenQASM reader, the rules, exact comparison, chance.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | standard library only |
| Assets | PASS | short text files, written by a script |
| Testable | PASS | a second machine in Python simulates everything in two ways, with 60 decimals for comparisons |
| Reachable | PASS | `gen/refqubit.cpp` passes every check, most in less than a second |
| Size | PASS | about 0.3 MB |

## Assets

See `assets/qubitbench/ASSETS.md`. Their folder: `docs/` (a page per topic, with their sessions), `others/` (from colleagues), `codes/`, rules, `lab/`, `parts/`.

## Product thinking

**Vision.** Try any circuit on a small laptop, make it shorter, and know that it is still the same.

**Core model.** `Circuit` (gates, marks, bits), `Gate` (name, qubits, angle as a fraction of pi, condition), `State`, `Rows`, `Chance` (per shot), `Rule`, `Verdict` (the same, or the first input), `Part`.

**Planted clashes.**
- **X1 (s1 → s4):** the state as 2^n numbers is the whole program, until a circuit with 119 qubits comes.
- **X2 (s1 → s8):** angles as decimals are fine for a state and useless for a proof.
- **X3 (s3 → s6):** chance is drawn in order, shot after shot, and threads must not change who gets which number.
- **X4 (s5 → s7):** `--drop` removes what is small, and 256 small rotations are a large one.
- **X5 (s4 → s10):** one way for the whole circuit; with parts, two ways at once and one common order of chance.

**Done at month 10.** A program the whole group uses, whose rules are proved and whose numbers are the same on every computer.

**Prompt guards.** C++ standard library only, no Python bindings, no window. "The same" never by tolerance.

**Test surface.** `run FILE [--shots N --seed S] [--threads T] [--stats]`; `simplify FILE --rules R --out F`; `expect FILE TERMS --threads T`; `small FILE ANGLE`; `check RULES`; `prove A B`; `compare A B [--suspects]`; `parts FILE`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Five notebooks, three answers** (add) | — | Wei-Ting is a doctoral student in Hsinchu and the notebooks in the group disagree about signs. They want a small program of their own in C++, with nothing but the compiler, which reads a circuit from a text file and prints the state at the end: `build/qubitbench run bell.qc`, and fourier.qc, whose result they know by heart. The format and every gate stand in docs/CIRCUIT.md. | layout of a circuit; reduced states | `docs/CIRCUIT.md`, `bell.qc`, `fourier.qc` |
| 2 | **What the others send** (support) | — | nobody will rewrite his circuits for Wei-Ting. What the others send is OpenQASM 2, with their own gates, registers and angles like `3*pi/8`: others/adder.qasm and others/kick.qasm. Everything that reads a circuit should take these too, and say the line if it cannot. docs/QASM.md lists what they have met so far. What measures can be left out with a word about it, that comes later. | export; structure kept | `docs/QASM.md`, `others/adder.qasm`, `others/kick.qasm` |
| 3 | **The professor wants the same numbers** (add) | — | now they want to measure: teleport.qc, where the last qubit has to be what the first one was, and Grover's search from a colleague, others/grover.qasm. A thousand shots, and how often each row of bits came out. Their professor runs the same file on another computer and wants the same numbers, not similar ones, so how chance is made is written down step by step in docs/MEASURE.md. | a second stream of chance; statistics | `docs/MEASURE.md`, `teleport.qc`, `others/grover.qasm`, `others/adder.qasm` |
| 4 | **A hundred and nineteen qubits** (optimise) | H18 | this is what their thesis is about, and the program cannot do it: codes/repetition.qc has 119 qubits and codes/wide.qc 300. On paper it is clear that circuits like these are easy, one only has to know which products of X and Z leave the state as it is, Aaronson and Gottesman have written it down. The numbers must be the same as before for circuits that are small enough for both ways. Limits and what is counted: docs/LARGE.md. | making the rows visible; an experiment of their own | `docs/LARGE.md`, `codes/repetition.qc`, `codes/wide.qc` |
| 5 | **Shorter** (add) | — | the group's compiler makes circuits like long.qc, full of things that cancel each other. On paper Wei-Ting makes them shorter with a handful of rules, and these rules they want to write into a file themselves and try out: `build/qubitbench simplify long.qc --rules basic.rules --out short.qc`. docs/SIMPLIFY.md says how a rule looks and when it fits; first without angles. | letters for angles; a history of rewriting; an option that will hurt | `docs/SIMPLIFY.md`, `basic.rules`, `long.qc`, `angles.rules`, `chain.qc` |
| 6 | **Eight cores** (optimise) | H5 | the group got a computer with eight cores, and for spins.qc Wei-Ting needs expectation values of many products, terms.txt, again and again. It should use all cores. But their professor compares outputs with `diff`, on a machine with another number of cores, and the last time a colleague made something parallel they searched two weeks for a difference in the sixteenth digit. docs/THREADS.md. | cache; many similar runs | `docs/THREADS.md`, `spins.qc`, `terms.txt` |
| 7 | **256 small things** (remove) | — | for a week Wei-Ting did not understand why the chain of spins did not move. Every step in chain.qc turns by 1/1536, and `--drop` had thrown all 256 of them away without any harm being visible, and together they are a sixth of pi. They do not want to have this in their program any more, not even switched off. docs/NODROP.md says what comes in its place. | origin of files; a bound | `docs/NODROP.md`, `chain.qc` |
| 8 | **Page 14** (reliability) | H19 | paper.rules is copied from a paper, and since they use it some results are wrong, not many. One of the rules on page 14 must be false, and the program has applied it faithfully. From now on a rule has to be proved before it is used, or refused with the first input where it fails, and two circuits can be compared in the same way, prove/ccx.qc and prove/fifteen.qc for instance. What "the same" means, and that ten digits are not enough, is in docs/PROVE.md. | comparing without states; searching for rules; mending a rule | `docs/PROVE.md`, `paper.rules`, `prove/ccx.qc`, `prove/fifteen.qc` |
| 9 | **Thursday's lab course** (add) | H13 | on Thursdays twelve students build the same circuit, and Wei-Ting walks from one to the other and looks for the mistake. lab/right.qc is how it should be, with a mark after each part of the sheet, and lab/mei.qc and lab/jun.qc are from last week. The program should say at which mark it goes wrong first, and for which input one sees it. docs/COMPARE.md, for now the first part. | trying single changes; a class; teaching | `docs/COMPARE.md`, `lab/right.qc`, `lab/mei.qc`, `lab/jun.qc` |
| 10 | **Circuits that fall apart** (refactor) | — | parts/three.qc has 173 qubits, 150 belong to a code and have only easy gates, 12 and 11 do something else, and these three never meet. The program refuses it because of one t somewhere. Choosing one way for the whole circuit was a mistake, it should be chosen for each part, and where this is decided should be one place and not five. The counts have to stay the same number for number. docs/PARTS.md. | joining states; between the two ways; a plan | `docs/PARTS.md`, `parts/two.qc`, `parts/three.qc` |

Shape: a state; the files of the others; measuring like the professor; far more qubits than fit, the first hard beat; making shorter; eight cores without other digits; an option that was dishonest; rules that have to prove themselves; the lab course; and circuits that fall apart.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Five notebooks, three answers (add)
**Turn-1 intent:** Wei-Ting is a doctoral student in Hsinchu and the notebooks in the group disagree about signs. They want a small program of their own in C++, with nothing but the compiler, which reads a circuit from a text file and prints the state at the end: `build/qubitbench run bell.qc`, and fourier.qc, whose result they know by heart. The format and every gate stand in docs/CIRCUIT.md.
**Fixtures:** `docs/CIRCUIT.md`, `bell.qc`, `fourier.qc`
**Hidden checks:** states of five circuits with every gate, up to 18 qubits; three files with a mistake, by line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading, gates, order of qubits |
| 2 | B? | `-0.000000` in the output, and 00 not on top | printing |
| 3 | add | draw the circuit: one line per qubit, gates in columns, as far left as they fit, at most as wide as the terminal and then on below (no spec) | layout of a circuit |
| 4 | add | look inside: the state after each gate, only what has changed, and for one qubit alone where its arrow on the sphere points (no spec) | reduced states |
| 5 | Q | how many qubits fit into 8 GB, and why one more is twice as much (explain only) | memory |
| 6 | T | tests with circuits whose result they know by hand | unit tests |
| 7 | wrap | README with the gates | — |

### S2 — What the others send (support)
**Turn-1 intent:** nobody will rewrite his circuits for Wei-Ting. What the others send is OpenQASM 2, with their own gates, registers and angles like `3*pi/8`: others/adder.qasm and others/kick.qasm. Everything that reads a circuit should take these too, and say the line if it cannot. docs/QASM.md lists what they have met so far. What measures can be left out with a word about it, that comes later.
**Fixtures:** `docs/QASM.md`, `others/adder.qasm`, `others/kick.qasm`
**Hidden checks:** states of two files with gates made of gates, with angles as expressions, whole registers, statements over several lines; three mistakes with the line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | a second language for the same circuit |
| 2 | B? | `cx a,b;` with registers does only the first pair | whole registers |
| 3 | add | the other way: write our circuits as OpenQASM, angles as `pi*3/8`, with the comments, so that the others can read them (no spec) | export |
| 4 | add | and keep their own gates: draw `majority` as one box, and open it on request (no spec) | structure kept |
| 5 | Q | why are some angles fractions of pi and others not, and does it matter (explain only, before s8) | exact and decimal |
| 6 | wrap | README: what is read | — |

### S3 — The professor wants the same numbers (add)
**Turn-1 intent:** now they want to measure: teleport.qc, where the last qubit has to be what the first one was, and Grover's search from a colleague, others/grover.qasm. A thousand shots, and how often each row of bits came out. Their professor runs the same file on another computer and wants the same numbers, not similar ones, so how chance is made is written down step by step in docs/MEASURE.md.
**Fixtures:** `docs/MEASURE.md`, `teleport.qc`, `others/grover.qasm`, `others/adder.qasm`
**Hidden checks:** five circuits with measuring in between, resets, conditions and registers, all counts exactly; a circuit without bits; one that measures without shots.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | measuring, chance by the page |
| 2 | B? | `if(c==2)` looks at the bits the wrong way round | order of bits |
| 3 | add | noise: after every gate, with a probability from a small file, X, Y or Z on its qubits, with its own chance so that the numbers without noise stay (no spec) | a second stream of chance |
| 4 | add | are 1000 shots enough: how far the counts are from what one expects, per row, and how many shots for one per cent (no spec) | statistics |
| 5 | Q | why draw a number also if the result is certain (explain only) | reproducible chance |
| 6 | T | teleportation with ten different states as a test | unit tests |
| 7 | wrap | README: measuring | — |

### S4 — A hundred and nineteen qubits (optimise)
**Hard part:** for circuits made of a few kinds of gates one keeps signs and products of X and Z instead of 2^n numbers, and every sign has to be right when two rows are multiplied, when something certain is measured, and when bits decide about gates. And 400 shots must not mean 400 times the same 5000 gates.
Wei-Ting sees it fail as: 119 qubits are refused; every few shots one bit is turned; small circuits give other numbers than last week; it takes all night. The check compares every row of bits with a second program, and counts gates and memory.
**Turn-1 intent:** this is what their thesis is about, and the program cannot do it: codes/repetition.qc has 119 qubits and codes/wide.qc 300. On paper it is clear that circuits like these are easy, one only has to know which products of X and Z leave the state as it is, Aaronson and Gottesman have written it down. The numbers must be the same as before for circuits that are small enough for both ways. Limits and what is counted: docs/LARGE.md.
**Fixtures:** `docs/LARGE.md`, `codes/repetition.qc`, `codes/wide.qc`
**Hidden checks:** HARD H18: 119, 300 and 1000 qubits, at most 100 MB, every row of bits; 400 shots with at most 100,000 gates (beginning anew: two million); measured and decided in between; teleportation as before; 30 qubits with a t are refused with its line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | rows of signs, shared beginning |
| 2 | B? | the first measurement is right and the second of the same qubit is not | certain results |
| 3 | add | show the products: for a code, which ones leave the state as it is, sorted and with signs, and which of them an X on qubit 17 turns round (no spec) | making the rows visible |
| 4 | add | decode the repetition code: from the checks of all rounds guess where the errors were, put them right, and count how often the logical bit survives, over a table of error rates (no spec) | an experiment of their own |
| 5 | Q | how many t gates would one be allowed, and what would each cost (explain only) | limits of the idea |
| 6 | wrap | README: which way is taken when | — |

### S5 — Shorter (add)
**Turn-1 intent:** the group's compiler makes circuits like long.qc, full of things that cancel each other. On paper Wei-Ting makes them shorter with a handful of rules, and these rules they want to write into a file themselves and try out: `build/qubitbench simplify long.qc --rules basic.rules --out short.qc`. docs/SIMPLIFY.md says how a rule looks and when it fits; first without angles.
**Fixtures:** `docs/SIMPLIFY.md`, `basic.rules`, `long.qc`, `angles.rules`, `chain.qc`
**Hidden checks:** three circuits and two rule files: the result does the same, no rule fits any more, the numbers add up; a trap where something stands in between; (turn 3) rules with angles; (turn 5) `--drop`, until s7.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rules as data, matching across other qubits |
| 2 | B? | two h on qubit 0 go away although a cx stands between them | what may stand between |
| 3 | add | now with angles, `rz v a ; rz w a`, last part of the page, angles.rules | letters for angles |
| 4 | add | show how it went: each step with the gates before and after and the rule's name, and go back to any of them (no spec) | a history of rewriting |
| 5 | add | a colleague leaves out rotations below 1/1000 because his machine cannot do them anyway: `--drop`, end of the page | an option that will hurt |
| 6 | Q | can the order of the rules change the result (explain only, with an example) | confluence |
| 7 | wrap | README: writing rules | — |

### S6 — Eight cores (optimise)
**Hard part:** adding a million numbers gives other last digits if it is done in other portions, so that the portions must not depend on how many threads there are; and shots have to get their own numbers whoever carries them out. Wei-Ting sees it fail as: the professor's output differs in the last digit; with 8
threads there are 1998 shots; it is right on their laptop and not on the group's machine. The check compares bytes for 1, 2, 3 and 8 threads and the values with a second program.
**Turn-1 intent:** the group got a computer with eight cores, and for spins.qc Wei-Ting needs expectation values of many products, terms.txt, again and again. It should use all cores. But their professor compares outputs with `diff`, on a machine with another number of cores, and the last time a colleague made something parallel they searched two weeks for a difference in the sixteenth digit. docs/THREADS.md.
**Fixtures:** `docs/THREADS.md`, `spins.qc`, `terms.txt`
**Hidden checks:** HARD H5: expectation values with 17 digits and states for three circuits, bytes equal for four numbers of threads, values right to nine digits; shots with threads as without; at most 300 MB for 20 qubits.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fixed portions, threads |
| 2 | C? | with 8 threads it is not faster than with 2 | where the time goes |
| 3 | L | gates on the last qubits are fast and on the first ones slow: look at why, and do several gates on few qubits in one pass; numbers before and after, bytes as before (no spec) | cache |
| 4 | add | sweep: one angle in the file is called `?`, and a table of the terms for 50 values of it, shared beginning (no spec) | many similar runs |
| 5 | Q | why is (a + b) + c not a + (b + c) (explain only, for a theorist) | floating point |
| 6 | T | a test that fails if somebody adds per thread | guarding it |
| 7 | wrap | README: threads | — |

### S7 — 256 small things (remove)
**Turn-1 intent:** for a week Wei-Ting did not understand why the chain of spins did not move. Every step in chain.qc turns by 1/1536, and `--drop` had thrown all 256 of them away without any harm being visible, and together they are a sixth of pi. They do not want to have this in their program any more, not even switched off. docs/NODROP.md says what comes in its place.
**Fixtures:** `docs/NODROP.md`, `chain.qc`
**Hidden checks:** the sentence and no file; what small rotations there are and how much they are together, exactly; simplifying as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | an option goes, a question comes |
| 2 | add | which results were made with it: every circuit from now on says in its first lines from which file, which rules and which version it came, and old ones without it are named (no spec) | origin of files |
| 3 | add | an honest answer for the colleague: how far the result can be off at most if one left them out, as a proved number (no spec) | a bound |
| 4 | C? | the sum is printed as 0.1666667 | fractions |
| 5 | Q | from which angle on may their own machine really not tell a rotation from nothing (explain only) | noise and size |
| 6 | wrap | changelog, and a mail to the colleague in three sentences | — |

### S8 — Page 14 (reliability)
**Hard part:** two circuits are the same only if every input gives the same and all phases fit together, and a rotation by pi/2^40 is seen by no computer number with sixteen digits. With free angles it has to hold for all of them. Wei-Ting sees it fail as: a rule is called right that turns a phase
between two inputs; "the same" for something that is nearly the same; a right rule is refused because of rounding. The check has rules and pairs of both kinds and compares each verdict, and the first input that shows it, with a second program.
**Turn-1 intent:** paper.rules is copied from a paper, and since they use it some results are wrong, not many. One of the rules on page 14 must be false, and the program has applied it faithfully. From now on a rule has to be proved before it is used, or refused with the first input where it fails, and two circuits can be compared in the same way, prove/ccx.qc and prove/fifteen.qc for instance. What "the same" means, and that ten digits are not enough, is in docs/PROVE.md.
**Fixtures:** `docs/PROVE.md`, `paper.rules`, `prove/ccx.qc`, `prove/fifteen.qc`
**Hidden checks:** HARD H19: 18 rules and ten pairs: the sentence for each, free angles, a whole phase that does not matter and one between inputs that does, pi/2^40; no file if a rule is refused; (turn 3) pairs with 200 qubits.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | exact comparison, for all angles |
| 2 | B? | a right rule with three thirds is refused | exact fractions |
| 3 | add | and for their codes with hundreds of qubits, last part of the page | comparing without states |
| 4 | add | find rules: all pairs of circuits with at most three gates on two qubits that are the same, without those that follow from others, as a rules file (no spec) | searching for rules |
| 5 | add | if a rule is nearly right, say what is missing: "right with `s a` at the end" (no spec) | mending a rule |
| 6 | Q | why is it enough to try all inputs of 0 and 1 and their phases (explain only, they want to see if the program's reason is theirs) | linearity |
| 7 | wrap | README: what is proved and how | — |

### S9 — Thursday's lab course (add)
**Hard part:** that the end is wrong says little; one has to find the first mark where the circuits differ, as circuits and not for one input, though they may agree again later, and then the one gate whose change makes it right. Wei-Ting sees it fail as: the student is sent to the wrong
part; a wrong phase is noticed two marks later when it has become a wrong result; it names three gates of which none helps. The check works out every mark, input and gate with a second program.
**Turn-1 intent:** on Thursdays twelve students build the same circuit, and Wei-Ting walks from one to the other and looks for the mistake. lab/right.qc is how it should be, with a mark after each part of the sheet, and lab/mei.qc and lab/jun.qc are from last week. The program should say at which mark it goes wrong first, and for which input one sees it. docs/COMPARE.md, for now the first part.
**Fixtures:** `docs/COMPARE.md`, `lab/right.qc`, `lab/mei.qc`, `lab/jun.qc`
**Hidden checks:** HARD H13: eight circuits: first mark and first input, one that is right again later, one with a phase, one longer and right; (turn 3) the single gate that mends it, or none; files with other marks.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | comparing at marks |
| 2 | B? | Jun's circuit is longer than the right one, and from there on everything is called wrong | marks, not positions |
| 3 | add | then also which gate, second part of the page | trying single changes |
| 4 | add | all twelve at once: a folder, a line per student, and those with the same mistake together (no spec) | a class |
| 5 | add | a hint instead of the answer, in three steps: the part, the qubit, the kind of mistake (no spec) | teaching |
| 6 | Q | could two mistakes look like one (explain only) | limits of suspects |
| 7 | wrap | README for the students | — |

### S10 — Circuits that fall apart (refactor)
**Turn-1 intent:** parts/three.qc has 173 qubits, 150 belong to a code and have only easy gates, 12 and 11 do something else, and these three never meet. The program refuses it because of one t somewhere. Choosing one way for the whole circuit was a mistake, it should be chosen for each part, and where this is decided should be one place and not five. The counts have to stay the same number for number. docs/PARTS.md.
**Fixtures:** `docs/PARTS.md`, `parts/two.qc`, `parts/three.qc`
**Hidden checks:** parts of three circuits; counts for circuits whose parts are mixed line by line and whose conditions look at bits of others; two times twenty qubits in 300 MB; one part alone as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one machine of several |
| 2 | B? | qubit 40 has no gate and is in no part | parts of one |
| 3 | L | parts that only meet late: begin apart and join when the first gate between them comes; what does it save for their circuits (no spec) | joining states |
| 4 | support | a part with one single t among 200 qubits: carry it as two sets of rows with weights, up to ten such gates (no spec) | between the two ways |
| 5 | add | before it runs, say what it will need: each part, which way, how much memory, about how many steps (no spec) | a plan |
| 6 | T | the same circuits with renumbered qubits give renumbered results | a property test |
| 7 | wrap | README for the group, and a page on how to add a gate | — |

## Concerns

- Counts of shots depend on decimals only where a random number lies within 1e-12 of a probability; in none of the files does that happen, two programs with different arithmetic agree on every count.
- Simplifying has more than one right result. The check asks that the circuit does the same, that no rule fits any more and that it is not longer than a wide bound: rules applied in hundreds of random orders leave 62 to 78 gates of long.qc (bound 120) and 69 to 87 of cliff.qc (bound 140).
- `gates` is counted by the program itself; the tool refuses numbers below the measurements that have to be done.
- "Equal bytes for any number of threads" is checked on one computer. Another compiler may give another last digit.
- Mistakes tried and caught: comparison with ten digits, phases forgotten, gates in between ignored, every shot from the beginning, adding per thread, only the end compared, rules believed, one way for all parts.
