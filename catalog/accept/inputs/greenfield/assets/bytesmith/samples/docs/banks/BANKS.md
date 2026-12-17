# The card with the chips

The Maritsa had a slot, and we made a card for it: up to 64 banks with 8192 bytes each. One of them at a time is at $A000 to $BFFF; writing its number to $C000 changes it. At the start it is bank 0. $A000 up is read only.
A bank cannot call into another: the moment it switches, the code that is running is gone. Everybody writes a little piece of code in RAM for that, by hand, and forgets one.

- `.farproc draw` ... `.endproc` is a `.proc` that does not go into the main part but into some bank. Into which is for bytesmith to say, not for me. Everything outside a .farproc is the main part, as before.
- `jsr draw` and `jmp draw` work from everywhere, I write nothing else. In the same bank directly, otherwise through a stub in the main part, which switches, calls, and switches back, also if that one calls a third. A, X, Y arrive as they were and come back as `draw` left them. The flags and $FE, $FF nobody may count on.
- An address that is taken (`.word draw`, `#<draw`, `#>draw`, `.byte >draw`) is used later, by somebody, from somewhere: it must be one that can be called from everywhere.
- `lda draw,x` and everything else that is not a call reads bytes out of it: a table in a .farproc. This only works from the same bank, so both must be in one bank, and if that does not fit: a mistake. From the main part it never works: a mistake, FILE:LINE:.
- A branch cannot leave its .farproc. One .farproc has at most 8192 bytes.
- **What nobody needs stays out.** Needed is each .farproc that the main part names (calls, takes the address of, anything), and each one that a needed one names. Everything else is not in the file, and nothing needed is missing, ever.
- Banks cost money. My test programs have a number in the table below that must be reached.

    examples/rooms.s       at most 3 banks
    examples/tables.s      at most 2 banks

**The file .m8b**, when there is at least one bank: the letters `MB`, address (2), number of bytes of the main part (2), number of banks (1), the main part, then each bank with all its 8192 bytes, zeros behind what is used. Without a .farproc that is needed: a .m8, as before.
The main part, with the stubs at its end, must end before $A000.
