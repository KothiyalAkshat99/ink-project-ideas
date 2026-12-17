# Other languages

`words/ary.txt` next to the story, `ary` for Darija, `fr`, `amz`, what you like:

    "Gare routière" = "المحطة"
    "Taken: " = "خديتي: "
    way east = "ليمن"
    cmd take = "هز"
    cmd "buy ticket" = "شري تيكي"

`play STORY --lang ary`. On the left is what the story or the program says, on the right what to say instead; a text without a line stays as it is. The program's own
texts are: `You see: `, `Ways: `, `Taken: `, `Dropped: `, `You have: `, `You have nothing.`, `You cannot go that way.`, `There is no such thing here.`,
`You do not have that.`, `Not now.`, `I do not know how to do that.`, `Taken back: `, `Nothing to take back.` The `, ` and `.` in lists stay. Only the words are changed, not
their order on the line: a terminal that knows Arabic turns the line itself.

`way` changes the name of an exit in `Ways:` and lets the player type it; `cmd` does the same for `go`, `take`, `drop`, `look`, `things`, `undo` and for the words of a `do`. The
original words still work. Things are typed by their names in the file, in every language.

`fablelock words STORY --lang ary` prints the lines that are still missing, with `""` on the right, each once: the program's texts in the order above, then title, names and texts of
the story from the top of the file, then `way` lines, then `cmd` lines (the six, then the `do`s), or `nothing is missing`.
