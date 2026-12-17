# When there are only fifty molecules

In a cell there is no 0.37 of a molecule. With amounts that are whole numbers of molecules, Gillespie's way, 1976:

    brewkin random gene.net --until 100 --every 10 --runs 10000 --seed 3 --threads 8

- The amounts in the file are numbers of molecules and have to be whole. The propensity of `2 A -> B : k` is k times A (A-1) / 2, of `A + B ->` k A B, of `nothing ->` k; for n of the same k times A over n.
- Run number r (from 0) has its own chance: a 64-bit number which begins as seed * 1000003 + r, all modulo 2^64. The next u: add 0x9E3779B97F4A7C15; z = it; z = (z xor z>>30) * 0xBF58476D1CE4E5B9; z = (z xor z>>27) * 0x94D049BB133111EB; z = z xor z>>31; u = ((z>>11) + 1) / 2^53.
- In each step: a = the propensities added in the order of the file. If a is 0 nothing happens any more. Take u1, the waiting time is -ln(u1) / a. If the new time is later than `--until`, the run ends. Take u2: the reaction is the first whose propensities added up to it are not smaller than u2 * a.
- Printed for every time: t as `%g`, and for each substance the mean over all runs with six digits after the point and the variance (n-1) likewise, tabs. First line: `t`, `A`, `A var`, ... The value at time t is the one after all reactions up to and with t.
- With any number of threads the same bytes, also in the last digit. Sums of whole numbers are whole numbers.
- `--one 17` prints run number 17 alone: a line for each reaction, the time with `%.6f`, the number of the reaction (from 1) and the amounts after it, tabs.
