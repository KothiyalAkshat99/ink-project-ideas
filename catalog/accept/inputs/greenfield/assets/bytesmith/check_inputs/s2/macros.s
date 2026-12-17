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
start:  print one
@loop:  wait 3
        wait 4
        print two
        iny
        beq @loop
        .macro twice where
        bne \where
        bne @skip
@skip:  nop
        .endmacro
        twice @out
@out:   twice @out
        rts
one:    .text "ЕДНО "
        .byte 0
two:    .text "ДВЕ\n"
        .byte 0
say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
