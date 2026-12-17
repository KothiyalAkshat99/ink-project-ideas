# Disk 14

Penka found the club's disks. Somebody read them in 2003 and put the files on a CD. 1988 to 1991, the assembler of the club (which I wrote, so I know how it was). A file whose name ends in `.A65` is one of those; `asm` and everything else takes it, also together with new ones.

- The text is in MIK, the code of our DOS machines: А-Я are $80 to $9F (32 letters as in Unicode, with Ы and Э), а-я are $A0 to $BF, from $C0 on it is frames and lines, they are only in remarks (what becomes of them I do not care). Lines end with CR LF. Byte $1A ends the file; what is behind it is rubbish from the disk.
- A line: label, instruction, operand, remark, with blanks or tabs between them. The label begins at the very beginning of the line and has no colon; a line that begins with a blank has none. The operand has no blanks in it (`ASC` may). After the operand, or after an instruction that needs none, everything is remark, with or without `;`. A line that begins with `*` or `;` is a remark.
- Instructions with nothing behind them: those that stand alone in OPCODES.txt. With `ASL`, `LSR`, `ROL`, `ROR` we always wrote the `A`.
- Large and small are the same everywhere, in names too, and **only the first six letters of a name count**. `PRINTER` and `PRINTEND` are one name. Seen from new files they are called with six large letters: `PRINTE`.
- Operands: `$`, `%`, decimal, `'A` (a quote only before it). `+`, `-`, `*`, strictly from left to right: `2+3*4` is 20. `<` is the **upper** byte and `>` the lower, yes, the other way round than everybody else. Both in front of everything.
- `EQU` is `=`, `ORG` is `.org`, `DFB` is `.byte`, `DW` is `.word`, `DS n` is n times 0, `ASC "text"` or `ASC 'text'` is `.text` (without \n and the like), `ENTRY name` is `.export`, `EXTERN name` is `.import`, `END` ends the source.
- Mistakes as always: the file, the line, why.
