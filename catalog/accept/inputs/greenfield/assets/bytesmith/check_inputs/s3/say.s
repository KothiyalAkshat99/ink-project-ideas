        .include "defs.s"
        .export say
say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
