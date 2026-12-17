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
        .import home
        .export draw, tally, say
        .farproc draw
        print sign
        jsr home
        jmp home
sign:   .text "=DRAW=\n"
        .byte 0
        .fill 5000, 0
        .endproc
        .farproc tally
        ldx #4
@l:     lda home,x
        dex
        bne @l
        print sign
        rts
sign:   .text "=TALLY=\n"
        .byte 0
        .endproc
        .farproc draft
        jsr other
        rts
        .endproc
        .farproc other
        rts
        .endproc
say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
