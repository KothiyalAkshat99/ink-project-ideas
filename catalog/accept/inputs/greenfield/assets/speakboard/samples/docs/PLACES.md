# One kitchen, one school, one Maw Maw

I have three board files now and half of every file is the same. Last week I changed `all done` in two of them. Guess which one she had at school.

* `use FILE` at the beginning of a file (before any board, several are possible) brings in the boards of another file, the path beginning at the folder of this one. Files that are used may use others. A circle is a mistake.
* A board with a name that is there already replaces it, and stands where the old one stood.
* Inside a board, `row NAME: cells` gives a row a name. `board NAME from OTHER` begins with the rows and the dwell of OTHER (as it is at that point), and then: `row NAME: cells` replaces the row with that name, `row NAME: -` takes it out, `row NAME after OTHERROW: cells` puts a new one in behind it, other rows are added at the end.
* The first board of *this* file is where everything starts. If it has no boards, the first one of what it uses.
* A row name that does not exist, a board that does not exist, more than 8 rows at the end: a mistake, with the file and the line where it is.

`speakboard flat FILE` prints the boards as one file without `use`, `from` and row names: the first board first, the others in their order, one empty line between boards, `dwell` always written, cells with ` | ` between, `shown = says` only when they differ. All other commands take such files as well.
