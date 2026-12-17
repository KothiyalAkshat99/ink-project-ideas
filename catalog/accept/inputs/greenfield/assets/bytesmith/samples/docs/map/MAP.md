# Where did it all go?

`bytesmith map game.proj` says what each byte of the program is for. Not roughly. One line for each piece, main part first, then the banks, by address, no hole and nothing twice:

    main 0800-0802 code src/main.s:14 start
    main 0803-0807 code src/main.s:15 start +3 long 131
    main 0808-0827 data src/main.s:16 msg
    main 0828-0843 stub - draw
    bank0 A000-A002 code src/room01.s:9 draw
    bank0 BF10-BFFF free - -

- The fields: where, from-to (both included), what, FILE:LINE, name. Each source line that gives bytes is one piece. Where a macro is used, all it gives belongs to the line where it is used; what an included file gives belongs to the lines of that file. Files as seen from game.proj.
- what: `code`, `data` (all that comes from .byte, .word, .text, .fill, .incbin; a macro with at least one instruction is code), `stub` (everything bytesmith adds itself to get into banks: name is the .farproc it is for, or `-` if for all), `free` (the rest of a bank).
- name: the last label before it in the same part that has no @ (a .farproc's own name is one), `-` if none.
- A branch that had to grow says so: `+3 long 131`, the distance it would have had to reach, from the end of the first two bytes to the target, as things are now. In a macro more than one may follow.
- At the end for each part a line with sums: `total main code 5 data 32 stub 28 free 0`.
