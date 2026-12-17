# Cycles are the currency

What Pip makes costs two or three times what I write by hand, and 8000 cycles are 8000 cycles.

The measure is `cycles` of `--stats` for the five programs in this folder, which all halt by themselves. What I want to see, at most:

| | cycles |
|---|---|
| fib.pip | 70000 |
| life.pip | 600000 |
| sieve.pip | 29000 |
| sort.pip | 72000 |
| stars.pip | 325000 |

The result must not change: variables, screen, random numbers, and the debugger: the same lines in the same order, the same variables at each. Nothing may be left out because "nobody looks at it": `vars` can.
And it must be real: the programs are compiled like any other, no tricks for these five. I will try others too and expect the same sort of gain.

`--plain` still compiles as before, to compare.
