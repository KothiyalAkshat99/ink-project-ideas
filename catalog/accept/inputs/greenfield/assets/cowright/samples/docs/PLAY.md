# A play is a list of lines

One folder = one person's copy. In the terminal, because I am on the ferry, in the bus and in the prop store.

    cowright start eilidh/ eilidh             my copy (a name: small letters)
    cowright add eilidh/ 0 "# 1. The slip"    after line 0, so at the top
    cowright add eilidh/ 1 "MOIRA: Is it running?"
    cowright change eilidh/ 2 "MOIRA: Is it running the day?"
    cowright cut eilidh/ 2
    cowright show eilidh/

`show`: numbers from 1, four wide, two blanks, the line as it is:

       1  # 1. The slip
       2  MOIRA: Is it running?
       3  (She looks at the board.)
       4  CALUM: No.

Three kinds of lines: a scene starts with `# `. Speech: a name in capitals (letters, blanks, `'`), a colon, a blank, the words. Everything else is a stage direction. Text is UTF-8, Gaelic has accents: `MÒRAG: Chan eil.` A line is one line. Empty text: exit 1. A number that is not there: exit 1. Commands that worked say nothing.

`show --scene 2`: the second scene only, with the numbers they have in the whole play.

## move

`cowright move eilidh/ 7 2`: line 7 goes behind line 2. Is line 7 a scene, the whole scene goes, up to the next scene (and it must not go behind a line of itself: exit 1).

## read

`cowright read eilidh/ old.txt`: every line of a text file (without empty ones, without blanks at the ends) is added at the end of the play, in order. That is how the first draft comes in.
