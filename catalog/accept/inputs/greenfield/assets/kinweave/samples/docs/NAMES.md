# Names

A clerk who spoke no Tamil wrote down what he heard, and that is how one man left five surnames. Which spellings are one name is something the family knows, not the program. So it goes into
`FAMILY/names.txt`, and we can all add to it:

    Ramsamy = Ramasamy = Ramasawmy = Ramaswami     # ராமசாமி
    Veerapen = Virapin = Veerappan

Every word of a name is compared by itself. Two words are the same name if they are equal after dropping capitals, accents, the letter h and doubled letters, or if
both are found that way on one line of `names.txt`.

`kinweave find FAMILY "WORDS"`: people with a mention in which every word asked for is found, in any order. One line each: `ID  NAME`.
