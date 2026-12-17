# Branches

A branch reaches 127 bytes. For thirty years I have written by hand

            bne @near
            jmp far
    @near:

where it was not enough, and somewhere else where it would have been. This is work for a machine.

- A branch that does not reach its target becomes the opposite branch over a `jmp`: `beq far` is then `bne` +3, `jmp far`, five bytes instead of two. All others stay two bytes.
- **Not one too many.** A branch that grows pushes others, and they may not reach any more; and two that cross one another may both stay short, if nobody makes one of them long first. There is exactly one smallest solution, and I want that one.
- And quickly, without starting from the beginning each time: with `--stats`, `asm` and `link` print `looks N`, how often the program looked whether a branch reaches. At most 20 for each branch of a program, also in my file chain.s, where each one pushes the next.
- While we are at it: a number below 256 takes the short form wherever its `=` stands, above or below.
- A branch to a name in the same file, as before.
