# The screen

`rainyday play FILE` (a file of ideas). Plain terminal, no colours needed, 80 characters wide is enough.

    no-job   prices +0,3 a month
      2026-12 ########............ 985.000,00
    > 2027-01 ######.............. 730.000,00
      2027-02 .................... -12.000,00 SHORT

First line: the idea, three spaces, and how far I have pushed inflation. Then one line per month: `> ` at the month I am looking at, otherwise two spaces; the month; 20 cells; the pesos. The fullest month has 20 `#`, the others in proportion, cut down to a whole
cell; below zero there are none. Dots fill up.

Keys: `j` next idea, `k` the one before (order of `ideas`, stops at both ends). `l` and `h` next month and the one before. `+` and `-` push inflation up or down by 0,1 points in **every** month. `0` puts it back. `q` quits.

I try things on the train where there is no real terminal and I want tests, so: `rainyday play FILE --keys KEYS.txt` reads the keys from a file (spaces and line ends are nothing), and prints the last screen as plain text.
