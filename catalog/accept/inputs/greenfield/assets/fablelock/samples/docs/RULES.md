# Facts, people, and things to do

    fact strike true
    fact paid

Something that is so or not so. Without `true` it is not so at the beginning.

    person samira "Samira from the ticket office" in gare

Like a thing, only that nobody can take her. `see samira` works, `have samira` is nonsense. She can be `nowhere`, not `held`.

    do "buy ticket" at gare
      needs have coin, see samira, not is strike
      takes coin
      gives ticket
      sets paid
      says "Samira counts the coin twice. She prints a ticket."

The player types the words between the quotes. `at PLACE` can be left out, then it can be done anywhere. What can be in it:

- `needs` conditions, as everywhere
- `gives THING` it is in your hands now, wherever it was
- `takes THING` it is nowhere now; `takes PERSON` too
- `puts THING in PLACE`, `puts PERSON in PLACE`
- `sets FACT`, `clears FACT`
- `goes PLACE` you are there now
- `says "..."` what the player reads

They happen in the order they are written, `says` lines are shown in their order. The same words may have several `do`: the first from the
top whose place and needs are right happens, the others not.

## Texts that change

    text when is strike "Nothing moves. A cat sleeps on timetable four."
    text when have ticket, not see samira "The window is shut."

`when` with conditions, as after `needs`. The text is shown only while they hold.
