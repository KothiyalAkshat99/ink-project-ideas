# The language

(R. Dimov. I have used nine assemblers since 1983, and each had one thing that was right. These are the right things.)

`bytesmith asm hello.s -o hello.m8` makes a program for the Maritsa 8: a 6502, RAM from $0000 to $9FFF.

**The file .m8:** the letters `M8`, the address it is loaded to (two bytes, low byte first), the number of bytes (two bytes), the bytes. The machine jumps to the first one.

**A line** has at most a label, then one instruction or directive, then a remark:

    loop:   lda msg,x       ; the next letter
            beq done

- `;` begins a remark (not inside quotes). Blanks and tabs are the same, how many is nobody's business. A label may stand alone, and at any place in the line as long as it is first.
- Names: letters, digits and `_`, no digit first. Large and small letters are different in names, not in instructions, directives, `,x`, `,y` and `a`.
- `name = value` gives a number a name.

**Directives**

    .org $0800              where the program is loaded; once at most, before everything that gives bytes. Without it: $0800
    .byte 1, $0A, 'A', <msg
    .word start, $F000      two bytes each, low byte first
    .text "HELLO\n"         one byte a letter: $20 to $5F as in ASCII, small letters become large ones. \n is 13, \" and \\ are themselves
    .fill 16, $FF           sixteen times this byte; the count must not depend on addresses

**Values:** `12`, `$0C`, `%1100`, `'L'` (the code of one letter), names, each also with a `-` in front, with `*` before `+` and `-`, and square brackets: `[rows+1]*40`. Round brackets belong to the 6502. `<` or `>` in front of everything: the low or the high byte of all that follows.
Values may be used before they are defined, also names for names. `#` and `.byte` take -128 to 255, `.word` -32768 to 65535, what does not fit is a mistake.

**Instructions** as in docs/source/OPCODES.txt, and nothing else. `asl`, `lsr`, `rol`, `ror` alone or with `a`.
Where there is a short form with one byte of address (zp), it is taken if the value is a number below 256 that has been given **above** this line, with `=`. Addresses of labels always take the long form, also below 256. `(zp,x)` and `(zp),y` have only the short one.

**Mistakes:** exit 2 and on stderr `FILE:LINE: why`, one line for every wrong line and not only the first. No file is written then. A branch reaches from -128 to 127 counted from the instruction after it; if that is not enough: `too far, 131`.
