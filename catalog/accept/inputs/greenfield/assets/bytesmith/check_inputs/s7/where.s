; what all files share
putc    = $F000
over    = $F003
getk    = $F006
p       = $10                   ; a pointer for say
score   = $12
        .macro point to, where
        lda #<\where
        sta \to
        lda #>\where
        sta \to+1
        .endmacro
        .macro print text       ; changes A and Y
        point p, \text
        jsr say
        .endmacro
        .macro wait n
        ldx #\n
@loop:  dex
        bne @loop
        .endmacro
        .include "where_more.s"
start:  jsr say
        rts
        .macro quit to
        jsr \to
        rts
        .endmacro
        quit say
        .tails on
        jsr over ; x

        rts
        jsr over
here:   rts
        jsr start
        .byte 1
        rts
say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
