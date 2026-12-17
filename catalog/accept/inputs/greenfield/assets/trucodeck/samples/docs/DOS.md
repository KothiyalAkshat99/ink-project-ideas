# Two people, one keyboard; and what the machine is told

## The curtain

`trucodeck match --dos ...`: J1 and J2 are both people (`Joaco` and `Tincho`). When the keyboard changes hands the screen
is cleared and only says whose turn it is, until that person presses Enter. Then comes the view of that seat
(docs/VISTA.md) and the prompt. In a script there is no Enter to type.

`--screens FILE` writes every screen that was shown, one after the other, each under a line of its own:

    === J1
    (the view)
    === cortina
    (whatever it says)
    === J2
    (the view)

## The machine's eyes

Every decision a machine takes starts from the view of its seat, the same text, and from nothing else about the hand.
`--dump-ai DIR` (with `hand` and `match`) writes what it was given, one file per decision: DIR/0001.txt, DIR/0002.txt, ...
