# Endings of nouns

Kyrgyz words are built like trains: a root, then endings in a fixed order, each one coloured by the sounds before it.
I write an ending with capital letters where it changes.

## How `analyse` answers

One line per word, in the order given:

    тоолордо: тоо +PL +LOC
    ат: ат
    кушдар: ?

Root first, then a tag for each ending, one space between. `?` when there is no reading. A word with more than one
reading gives them all, separated by ` | `: the longest root first; among equal roots the one with fewer endings; then
by the root in alphabetical order (а б в г д е ё ж з и й к л м н ң о ө п р с т у ү ф х ц ч ш щ ъ ы ь э ю я); then by the
tags as written. The same reading is given once, also when two roots are spelled alike. Capital letters do not matter.

Roots are in `roots/nouns.txt`: a root, a tab, the meaning. A `!` after a root is explained in part 2.

## Part 1: number and case

Order: root, number, case.

| tag | ending | | examples |
|---|---|---|---|
| +PL | LAр | many | балалар, үйлөр, кыздар, күндөр, китептер, достор |
| +GEN | NYн | whose | баланын, кыздын, китептин, тоонун |
| +DAT | KA | to | балага, үйгө, китепке, доско |
| +ACC | NY | whom, what | баланы, үйдү, китепти |
| +LOC | DA | where | тоодо, үйдө, китепте |
| +ABL | DAн | from | балдан, үйдөн, китептен |

**A** and **Y** look at the nearest vowel before them, however far back:

| nearest vowel | A | Y |
|---|---|---|
| а ы я | а | ы |
| у ю | а | у |
| о ё | о | у |
| е э и | е | и |
| ө ү | ө | ү |

So куш gives куштар but дос gives достор. People from Russian schools get this wrong every day.

**L N D K** look at the letter just before them:

| letter before | L | N | D | K |
|---|---|---|---|---|
| a vowel | л | н | д | г |
| р й | л | д | д | г |
| б в г д ж з л м н ң | д | д | д | г |
| к п с т ф х ц ч ш щ | т | т | т | к |

## Part 2: whose it is

This ending stands between number and case. A letter in brackets is written only where it keeps two vowels or two
consonants apart: `(Y)` after a consonant, `(с)` after a vowel.

| tag | ending | | examples |
|---|---|---|---|
| +P1SG | (Y)м | my | балам, үйүм, досум |
| +P2SG | (Y)ң | your | балаң, үйүң |
| +P2POL | (Y)ңYз | your, politely | балаңыз, үйүңүз |
| +P3 | (с)Y | his, her, their | баласы, үйү |
| +P1PL | (Y)бYз | our | балабыз, үйүбүз |
| +P2PL | (Y)ңAр | your, several friends | балаңар, үйүңөр |

The cases change after some of them:

* after +P1SG and +P2SG: +DAT is only `A` (балама, үйүңө)
* after +P3: +DAT is `нA` (баласына), +ACC is `н` (баласын), +LOC is `нDA` (баласында), +ABL is `нAн` (баласынан)

Three things happen at the seam, when an ending begins with a vowel:

* п becomes б: китеп, китебим. к becomes г: жүрөк, жүрөгүм. Not for roots marked `!` (банк!, банкым).
* й and у together are written ю: бой, боюм. After that the nearest vowel is ю.

Words that lose a vowel (мурун, мурду) are a story for later. They are not in the list.
