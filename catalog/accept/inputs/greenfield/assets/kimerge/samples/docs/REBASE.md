# 60 commits

The big one: twelve sunboxes on one panel, `boards/panel`. 2600 things, and the next one has 9000. Halima's branch has 60 commits. git calls merge 60 times.

## Looking

`--stats`, at the end of `merge`: after everything else one line on stderr, `compared=N`. N counts every time a thing of one file is held against a thing of another to see whether it is the same one, and every
time two parts are compared. A thing has an id. Nobody needs to look through 9000 to find one.

I want: below 60 times the number of things in OURS, for the big board. The things are the ones of docs/MERGE.md, pads not counted.

## Settled already

In a rebase I get the same question again at each commit. I answered it at the first one.

- `settle` remembers what I decided, in `kimerge.settled` in the folder where it runs, text, so that it can go into git and Halima has it too. How it looks is up to you; one that Halima's kimerge wrote has to work for mine, and two that were put together with `cat` as well.
- When `merge` finds a conflict with the same thing, part, base, and the same two values, whichever way round: it is settled the way it was. Not in silence, I had that: one line on stderr per
  conflict, `R5 property Value / words: "Value" "12k" again`, the thing written as in `recheck`. It does not count as a conflict. If that was the last one: exit 0.
- Same thing, part and base, but another value on one side: a new question.
- Decided twice, differently: the last one in the file counts.
- `kimerge forget ID`: drops everything remembered about the thing with this id. `forget --all`.
- Where it stands in the stderr: new numbers, `again`s, the `kimerge.rules` line, the number of conflicts, stats.
- For a net the line is `net N$1 name: VIN again`. For `all`: `R5 all: gone again`, or `kept`.
