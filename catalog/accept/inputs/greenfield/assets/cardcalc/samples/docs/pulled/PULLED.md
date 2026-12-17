# The card is pulled

(Service manual, section 9.4. This was the most frequent repair that was none.)

The motor needs two seconds for a side. Somebody pulls the card before it is through, or the battery gives up. What is on it then:

The machine writes the head (state 255), blocks 1 to 25, the head again (state 0): 27 writings, one after the other. Of the one in which it is interrupted the first 4 of the 9 bytes are new, the rest is old. What comes after is untouched.

`kidlat card write ... --pull N` pulls the card after N complete writings (0 to 26) and exits with 5: `pulled`. `--motor` makes the writing take as long as it did, two seconds for a side.
**And if the program itself is killed while it writes, the file is like one of these 28 states as well**, never shorter, never anything else, also the other side.

Reading a side:

- The head is no good: `ERROR 3`, as always. (Pulled in the first writing, or in the last one. The second is a pity: everything is there.)
- The head is good and says 255: the card was pulled. The machine takes the blocks from 1 on, as long as their check is right **with the writing number of this head**. Old blocks have an older number, so they do not pass. From a program that gives the first steps, the rest of the memory stays as it was before reading; from registers the first ones.
  stderr says `pulled: steps 000 to 047` (or `pulled: registers 00 to 11`, or `pulled: nothing`), and the machine goes on. No error.
- The head says 0: as before, every block must be right.
- `kidlat card list` shows of a pulled side what reading would take.
