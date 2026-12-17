# A paper

`papers/form2.paper`:

    title Form 2, forces
    lang so
    seed 14
    3 cart
    2 well

`marblebox paper FILE --kinds kinds --out P.txt --answers A.txt`

P.txt: the title, an empty line, then the problems in the order of the file, numbered from 1:

    Form 2, forces

     1. Gaadhi 12.0 kg ah ayaa karaarkiisu yahay 1.50 m/s2. Waa imisa
        xoogga loo baahan yahay?

* The number right-aligned in 2, a point, a blank, then the text. Lines have at most 72 characters, broken at blanks, as many words as fit; the following lines begin under the text. An empty line between two problems.
* No problem twice in a paper (the same kind with the same numbers).
* A.txt: the title and ` - answers`, an empty line, then ` 1. F = 18 N`, one line each.
* The same file gives the same paper, to the byte, on every computer. Without `seed` in the file: `--seed`.

## With names

`names 2b.txt` in the paper, a file in the same folder: one name per line. In the texts `{name}` becomes a name of the class, a different one for each problem until all have had a turn. Without `names`: `a pupil` in English, `arday` in Somali.
