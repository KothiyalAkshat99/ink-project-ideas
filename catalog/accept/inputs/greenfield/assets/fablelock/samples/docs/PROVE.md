# Can it always be finished?

`fablelock prove STORY [--scripts DIR] [--stats]`

A **situation** is where you are, where every thing and person is, and which facts are so. A **trap** is a command that leads from a situation from which a
good ending can still be reached to one from which none can, and nothing tells you. A bad ending is not a trap: it is honest, it says that it
is over.

    can be finished in 14
    trap 6: feed cat (at gare)
    trap 13: order tea (at cafe)
    2 traps

First line: the fewest commands to a good ending, or `cannot be finished` (exit 1 in that case, otherwise 0). Then each trap once: the same command in
the same place is the same trap, however you got there. The number is the length of the shortest script that walks into it, that command
included. Order: shortest first, then by the command, then by the place, letter by letter. Commands are written `go WAY`, `take THING`, `drop THING`, or the
words of the `do` in small letters. At the end how many, or `no traps`.

`--scripts DIR` writes `trap-1.txt`, `trap-2.txt`, ... in the same order: a script for `play` with exactly that many commands, the last one is the trap.

`--stats`, on stderr: `stats: situations=5082`, how many different situations the program has looked at.
