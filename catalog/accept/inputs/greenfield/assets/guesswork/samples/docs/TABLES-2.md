# Tables have to be complete

The sentence "a row I did not write counts as flip(0.5)" is gone. See notes/retraction.txt.

- A table where a combination of values is missing is a mistake like the others in docs/ERRORS.md: `^` under the word `table`, and the message lists the missing rows the way one would write
  them (`yes, adult`), in the order of the values (as in an answer), the first column slowest. A combination counts if every column on its own can have that value.
- Who means "I do not know" writes it: `no, adult: flip(0.5)`, or `*, *: flip(0.5)` as the last row.

Old models must not change their meaning by accident:

    guesswork fill OLD.gw

prints the same model with the missing rows written out with `flip(0.5)`, each with the comment `# was not written`, right before the `}` of their table, and nothing else changed, not a space. It gives the answers it
always gave.
