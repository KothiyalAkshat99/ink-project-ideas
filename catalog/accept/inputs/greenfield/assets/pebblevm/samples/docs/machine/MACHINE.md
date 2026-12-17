# The Pebble

A console that does not exist. 64 KB memory, eight registers, 64 x 48 dots. Everything is 16 bits, without sign, and wraps around (65535 + 1 = 0). Words lie in memory with the low byte first.

Registers `r0` to `r6`, and `sp`, the stack (it is register 7). At the start all are 0, `sp` is 0xE000, memory is the program from 0x0100 on and 0 everywhere else, and it begins at 0x0100.

Memory: 0x0000-0xDFFF free, 0xE000-0xEBFF the screen, one byte for a dot, row by row, only the low four bits are the colour. 0xEF00 the keys (see docs/tapes). The rest is ordinary memory.

## Instructions

Four bytes each: number, registers (a x 16 + b), then a word n. What is not used is 0.

    00  nop                     10  add a, b     a = a + b          20  addi a, n
    01  wait    end of frame    11  sub a, b                        21  subi a, n
    02  set a, n                12  and a, b                        22  andi a, n
    03  mov a, b                13  or  a, b                        23  ori  a, n
    04  halt    the end         14  xor a, b                        24  xori a, n
    05  rnd a                   15  shl a, b     by b               25  shli a, n
                                16  shr a, b                        26  shri a, n
    30  ldb a, [b+n]            17  mul a, b                        27  muli a, n
    31  ldw a, [b+n]            18  div a, b                        28  divi a, n
    32  stb a, [b+n]            19  mod a, b                        29  modi a, n
    33  stw a, [b+n]
                                40  jmp n
    50  push a                  41  jeq a, b, n      42  jne a, b, n
    51  pop a                   43  jlt a, b, n      44  jge a, b, n     (a < b, a >= b, without sign)
    52  call n
    53  ret                     60  fill a, b, n     n bytes from address a on become the low byte of b

- `stb a, [b+n]` writes the low byte of a to address b + n; `ldb` makes the high byte 0. Addresses wrap around too. `[b]` is `[b+0]`, `[b-2]` is allowed.
- Shifting by 16 or more gives 0.
- `push`: sp goes down by 2, then the word is written. `pop`: read, then sp up by 2. `call` pushes the address after itself. `push sp` writes the old value of sp.
- `rnd a`: the console has a number s, 1 at the start. `s = s xor (s << 7)`, `s = s xor (s >> 9)`, `s = s xor (s << 8)`, all 16 bits, then a = s.
- Every number that is not in the table does nothing, like `nop`. (My professor says that is a mistake. I say it is room.)
- Division or modulo by 0: the console stops with a fault, `fault: division by zero at 0x0124`.

`wait` ends a frame. 60 of them are a second.

## Source, NAME.s

    ; a dot that runs
    start:  set r0, 0xE000      ; a label ends with a colon, it may stand alone
            set r1, 7
    again:  stb r1, [r0]
            addi r0, 1
            wait
            jmp again
    speed:  .word 3, start      ; also .byte 1, 2, 'A'   .space 20   .text "HI"   (the bytes of the letters)

Numbers: 12, 0x1F, 'A', a label, and label+4 or label-4. Values from -32768 to 65535, for bytes -128 to 255. Case does not matter in instructions and registers; in labels it does.
A line has at most one instruction or directive. `.org N` goes on at address N, forward only.

## Running

`pebble run GAME.s --frames N [--screen FILE] [--state]`

Runs until N frames have ended, or `halt`, or a fault (exit 3, the fault on stderr, screen and state as they were then).
`--screen`: 48 lines of 64 digits 0-9a-f, the screen at the end. `--state` prints, after the run:

    frame 120
    pc 0x0110
    r0 0x0007
    ...
    r6 0x0000
    sp 0xe000

`frame` is the number of ended frames, `pc` the instruction that would come next (at `halt` and at a fault: that one itself).
A frame without `wait` gets cut after 1000000 instructions for now.
