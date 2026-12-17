# The language (Soraya's draft, third version of the week)

A story is one text file, `.fab`, UTF-8. One statement per line. A line that starts with two spaces belongs to the statement above it.
Empty lines do not matter, and everything from a `#` to the end of the line neither, unless the `#` is between quotes. Text is between
double quotes, always on one line; `\"` is a quote inside and `\\` a backslash. Names are small letters a-z, digits and `_`, and
start with a letter. Between words there may be any number of spaces.

## Places

    title "The last bus to Salé"
    start gare

    place gare "Gare routière"
      text "Rain on the glass roof. The last bus leaves at eleven."
      exit east cafe
      exit north quay needs have ticket

`exit WAY PLACE`: WAY is any name (`east`, `up`, `stairs`). An exit with `needs` is only there while its conditions hold.
A place can have several `text` lines, they are shown one under the other.

## Things

    thing coin "a ten-dirham coin" in cafe
    thing ticket "a bus ticket" nowhere
    thing phone "your phone" held

Where it is at the beginning: in a place, `nowhere`, or `held` by you. You can take what lies where you are, and drop what you hold.

## Endings

    ending good home "Home before midnight" at quay
      needs have ticket
      text "The bus smells of oranges."

`good` or `bad`, a name, a title. `at PLACE` can be left out. After every command, and once at the very beginning, the endings are looked
at from the top; the first one whose place and conditions are right ends the story.

## Conditions

After `needs`, separated by commas, all must hold: `have THING` (you hold it), `see THING` (it lies where you are), `is FACT`, and each of
them with `not` in front. Several `needs` lines in one statement count together.
