# The log

    chiproll-log 60
    0 R0=AB R1=01 R2=A6 R3=02 R4=00 R5=00 R6=00 R7=B8 R8=0F R9=0F R10=00
    6 R4=1D R5=01 R10=08
    12 R0=53 R9=00
    18 R2=57 R3=03 R9=0A R10=00
    end 24

(That is pattern A from the other page, once.)

First line: frames in a second. Then for each frame in which something changes one line: its number (from 0) and the registers that get **another** value, in the order of their numbers, two hex digits. Frame 0 has all eleven. At the end `end` and the number of frames of the song.

The chip (AY-3-8910 in every MSX), as much as we need:

- R0 R1: the period of voice A, low byte and high 4 bits. R2 R3 for B, R4 R5 for C. The table is in PERIODS.txt: 1789772.5 / (16 * frequency), cut to a whole number.
- R6: noise period. 0 until we need it.
- R7: mixer. A bit that is 1 switches **off**: bits 0 1 2 the tones of A B C, bits 3 4 5 their noise. Bit 7 is always 1 and bit 6 always 0 (the MSX wants that, do not ask). So B8: tones on, noise off.
- R8 R9 R10: volumes, 0 to F.
- A silent voice has volume 0; its period stays as it was. Before its first note a period is 0.
