# About .tails

Penka's game stops in the third room since it was assembled with `.tails on`. She has a routine:

    need_key: lda keys
              bne @have
              pla             ; no key: back to whoever called the room,
              pla             ; not to the room
    @have:    rts

A room ends with `jsr need_key`, `rts`. With a `jmp` in between there is one address less on the stack, and the two `pla` throw away the wrong one. This is a good trick. I used it myself in 1987.
So "nobody can tell" was wrong, and an assembler must not do what I have not written.

- `jsr` stays `jsr` and `rts` stays `rts`, always.
- `.tails on` and `.tails off` stay allowed, sources have them. They do nothing. `asm` says on stderr, once for each file, at the first one: `FILE:LINE: .tails does nothing any more`, and goes on, exit 0.
- Anything else behind `.tails` is a mistake, as before.
