# Magnetic cards

(Manual, pages 50 to 58, and the service manual, section 9.)

A card has two sides. One side takes the whole program memory or all twenty registers. A card is a file of 468 bytes, 234 for each side; a new one is all 0.

A side is 26 blocks of 9 bytes: 8 bytes and a check. Block 0 is the head, 1 to 25 the content.

    head:  'K' '6'   kind (1 program, 2 registers)   steps of the program (registers: 20)   state (0 finished, 255 being written)   writing number   0 0
    check: (the sum of the 8 bytes + the writing number + the number of the block) mod 256

A program: two bytes for a step, the key and its number (0 if it has none; for labels A to E: 10 to 14), four steps in a block. Behind the program zeros.
Registers: one in a block, 00 first: 6 bytes with two digits each (d1 in the upper half), a byte for the exponent (as a signed byte), a byte that is 1 for a negative number. Blocks 21 to 25: zeros.
Keys: the digits 0 to 9 are 1 to 10, then in this order from 11 on:

    . CHS EEX ENTER CLX CLR XY RDN LASTX PI + - * / YX PCT SQRT SQ INV LN EXP INT FRAC ABS STO RCL STO+ STO- STO* STO/ CLRG FIX SCI LBL GTO GSB RTN RS X=0? X<0? X=Y? X<Y? DSZ PRX PRS PRG ADV

The writing number: one more than the one in the head of that side (after 255 comes 1), or 1 if that head is no good. It belongs to the side.
The order of writing: the head with state 255, blocks 1 to 25, then the head again with state 0.

    kidlat card write MY.card --side 1 --prog FILE.prog           makes the file if there is none
    kidlat card write MY.card --side 2 --keys "..." [--prog FILE]  presses the keys and writes the registers
    kidlat keys "..." --card MY.card [--card OTHER.card]           reads both sides of each card, one after the other, before the first key

A side that is all 0 is empty, reading skips it. A side with a bad head or a bad block: `ERROR 3`, exit 3, and nothing of that side is taken. A program overwrites the program, registers the registers.
