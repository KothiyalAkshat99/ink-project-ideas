.include "parts/defs.s"
        lda #colour
        ldx #<font
        rts
font:   .incbin "parts/font.bin"
        .include "parts/tail.s"
