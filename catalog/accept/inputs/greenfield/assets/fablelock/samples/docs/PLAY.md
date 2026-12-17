# Playing

`fablelock play STORY.fab` asks with `> `. With `--script FILE` the commands come from a file, one per line, empty lines are skipped, and everything
is printed as if somebody had typed it. At the end of the script the program stops.

    The last bus to Salé

    Gare routière
    Rain on the glass roof. The last bus leaves at eleven.
    You see: a ten-dirham coin, Samira from the ticket office.
    Ways: east, north.

    > take coin
    Taken: a ten-dirham coin.

    > go east
    Café Atlas
    Three old men and one radio.
    Ways: west.

The title, an empty line, the place. Then for each command an empty line, the line with `> ` and the command as it was given, and the answer.

**A place** is its name, its texts, `You see: ` with what is there (things first, then people, each in the order of the file), `Ways: ` with the exits
that are there now, in the order of the file. `You see` and `Ways` are left out when there is nothing.

| command | answer |
|---|---|
| `look` | the place again |
| `go WAY`, or just `WAY` | the new place (the first exit with that name that is there now); without one: `You cannot go that way.` A word alone counts as a way when some exit in the story has that name |
| `take THING` | `Taken: a ten-dirham coin.`; if it is not here: `There is no such thing here.` |
| `drop THING` | `Dropped: a ten-dirham coin.`; if you do not hold it: `You do not have that.` |
| `things` | `You have: a bus ticket, your phone.` in the order of the file, or `You have nothing.` |
| the words of a `do` | its `says` lines, and after them the place if you are in another one now; if no `do` with these words is possible now: `Not now.` |
| anything else | `I do not know how to do that.` |

Capitals do not matter and several spaces count as one. THING is the name in the file. The words of a `do` are looked at first, then the commands of
this table.

**An ending**: after the answer an empty line, `*** Home before midnight ***`, the texts of the ending, and the program stops. The rest of a
script is not read.
