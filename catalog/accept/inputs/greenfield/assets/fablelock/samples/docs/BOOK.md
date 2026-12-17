# A book

A folder with `book.txt` and one file per chapter:

    title "Seven nights in Rabat"
    chapter arrival "01-arrival.fab"
    chapter souk "02-souk.fab"

A chapter is a story of its own, with two more lines at the left edge and one more kind of ending:

    brings letter, owes            what can come in from the chapter before
    keeps letter, lamp             what goes on into the next one

    ending next out "Down the stairs" at gate
      needs have letter

What a chapter `keeps` and you hold (a thing) or that is so (a fact) when it ends with a `next` goes over. The next chapter takes of it what it
`brings`; the names have to be declared there too, usually `thing letter "a letter" nowhere`, and then the thing is in your hands, the fact is so. Everything
else stays behind. All other names belong to their chapter; `table` in one is not the `table` of another.

`play FOLDER`: the title of the book, an empty line, the title of the chapter, an empty line, the place, and so on. After a `next` ending (its stars and texts as
always) an empty line, the title of the next chapter, an empty line, its place. `good` and `bad` end the book, wherever they are. The last chapter has no `next`.

`prove FOLDER`: every chapter by itself, from every way it can begin:

    chapter arrival:
      begins 1 way
      can be finished in 12
      trap 5: drop letter (at roof)
      1 trap
    chapter souk:
      begins 3 ways
      cannot be finished with: owes
      can be finished in 9
      no traps

A way to begin is what comes in: each different set of brought names that some `next` of the chapter before can hand over counts once; the first chapter begins
with nothing. For a chapter `next` is as good as `good`. A beginning from which no such ending can be reached is listed (`cannot be finished with:` and the names
in the order of `brings`, or `nothing`; the lines in letter order), and is not a trap. Fewest commands and traps are over all beginnings together.
