# From tape

Most Maritsas had no card and no disk, they had a tape recorder. 1200 bits in a second, a program of 12 KB takes nearly two minutes, and then `ERROR`. So: smaller.

`bytesmith squeeze game.m8 -o small.m8` makes a program that unpacks itself and then is the old one. Prints `12000 bytes, now 7000`: both files with their heads.

- It is a normal .m8: loaded where its head says, started at its first byte.
- When the old program begins, its bytes are where they always were, all of them, and the machine starts it at its first address with the stack as it was. What else is in memory nobody may count on.
- For unpacking you have everything from $0200 to $9FFF, and $F0 to $FF. No ROM routines.
- If it does not get smaller, small.m8 is the old program as it was.
- .m8b cannot be squeezed: a mistake.

The programs in tape/ and what has to be reached, with the unpacker:

| | has | at most |
|---|---|---|
| story.m8 | 4722 | 1325 |
| pictures.m8 | 7134 | 1250 |
| cellar.m8 | 10147 | 2725 |

(My own one from 1991 made 10 percent more than these. I had 2 KB for the packer.)
