# An opponent who thinks

`bao think GAME POSITION --depth N`: `best a3 value 5`. No feelings, no luck, always the same:

- It looks N moves ahead; every move counts as one, also a second one by the same player after `again`. It takes for granted that both always choose what is best for them.
- What a position is worth **for one player**, when the N moves are used up or the game is over: with `win most`, the seeds in the own store minus those in the other one (when it is over, with everybody's own side added).
  With `win last`, the own seeds on the board and in the hand minus the other's, and when it is over 100 or -100.
- `value` is for the player who is to move. If several moves are worth the same it is the first of them in the order of `bao moves`.
- The third time the same position: the thinking does not care about it.

`--all` prints every move with its value, `a1 -2`, a line each, in that order.

In a game: `bao play GAME --north computer --depth 4` (or `--south`, or both; 4 if it is not said). Its moves appear like the others. In the record: `north computer depth 4`.

## Easy

`--level easy` for my cousin Rehema, who is nine: every third move the computer makes in the game (its 3rd, 6th, ...) is the **worst** one instead, the lowest value and the first of these. In the record `north computer depth 4 easy`.
