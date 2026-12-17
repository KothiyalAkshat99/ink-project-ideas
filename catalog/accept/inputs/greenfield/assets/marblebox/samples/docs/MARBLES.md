# The marble box

In class it is a real box. Twenty marbles in five colours, each colour a kind of problem. You draw one, you solve it. Right: the marble is yours. Wrong: it goes back, and one more of its colour with it. The box is empty or the lesson is over.

`marbles/forces.box`:

    lang en
    red cart 3
    blue well 2

`marblebox play FILE --kinds kinds --shared shared --seed 5 --keys ANSWERS`. ANSWERS has one line for each thing somebody types; without `--keys` from the keyboard.

    In the box: red 3, blue 2
    You draw red.
    A cart of 12.0 kg gets faster by 1.50 m/s2. Which force does that need?
    > 18 N
    Right. The marble is yours.

    In the box: red 2, blue 2
    You draw blue.
    ...
    > 2.94 J
    No: the point is in the wrong place
    It is 29.4 J. The marble goes back, and another red one with it.

* What was typed stands behind `> `. An empty line after each round.
* Right is: the number, rounded like in docs/TRACE.md, in any unit that fits. The wrong number of digits is right here, we are playing.
* `No: ` and what `trace` says, the first one only (or the first pair); if it says nothing: only `No.`
* Every marble in the box has the same chance. Never more than 5 of one colour: then `The marble goes back.` No problem twice in a game while there are others.
* A colour that is at 0 is not in the line any more. All gone: `The box is empty. 7 drawn, 5 right.` A line `q`, or no more lines: `5 left in the box. 7 drawn, 5 right.`
