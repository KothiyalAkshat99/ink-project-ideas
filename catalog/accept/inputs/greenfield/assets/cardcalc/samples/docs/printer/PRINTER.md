# The printer

(Manual, pages 60 to 71.)

It sits under the machine and has twenty characters in a line. `kidlat keys ... --tape FILE` writes what comes out of it, without blanks at the end of lines.

- `PRX` prints X as the display would show it, right in 16 places, then `***`:  `           12.50 ***`
- `PRS` prints the stack, four lines, T first, the letter, then right in 16 places: `T           0.00`
- `PRG` prints the registers that are not 0, the number, then right in 15 places: `05          12.50`
- `ADV` an empty line.
- A number that is being typed is ended by them. If the machine stops with an error, the printer prints it: `ERROR 0` right in 16 places.

**TRACE.** With `--trace` the printer writes each key and each step as it is done: the step number (or three blanks for a key from the keyboard), a blank, the key with its number, filled up to 9 places, then X right in 11 places as the display shows it afterwards:

    ...  4                  4
    001 -             3.50

(three blanks, not points, of course). If X needs more than 11 places, it takes them. PRX and the others print their line after that. With an error: `ERROR 0` in the place of X, and not a second time.
A key that only clears an error, and one that starts a program: printed like all others, X as it is at that moment, before the program runs. `LBL` is a step like any other.

**Worked examples** are in docs/printer/EXAMPLES.txt, with the tapes as they are in the manual. With pencil I have corrected one of them; the machine was right and the manual was not.
