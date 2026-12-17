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
start:  print hello
        ldx #0
@next:  stx i
        lda table,x
        sta q
        lda table+1,x
        sta q+1
        jsr go
        ldx i
        inx
        inx
        cpx #6
        bne @next
        lda #<late              ; taken apart, put together again
        sta q
        lda #>late
        sta q+1
        jsr go
        lda #3
        ldx #'X'
        ldy #'Y'
        jsr deep
        stx p
        sty p+1
        jsr putc
        lda p
        jsr putc
        lda p+1
        jsr putc
        jsr chooser
        rts
go:     jmp (q)
i       = $20
q       = $21
table:  .word alpha, beta, gamma
hello:  .text "ДОЛУ\n"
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
        .farproc alpha
        point p, sign
        jsr say
        jsr beta
        rts
sign:   .text "=ALPHA=\n"
        .byte 0
        .fill 4976, $EA
        .endproc
        .farproc beta
        point p, sign
        jsr say
        rts
sign:   .text "=BETA=\n"
        .byte 0
        .fill 5080, $EA
        .endproc
        .farproc gamma
        point p, sign
        jsr say
        jmp alpha
sign:   .text "=GAMMA=\n"
        .byte 0
        .fill 5177, $EA
        .endproc
        .farproc late
        point p, sign
        jsr say
        rts
sign:   .text "=LATE=\n"
        .byte 0
        .fill 2880, $EA
        .endproc
        .farproc deep
        cmp #0
        beq bottom
        pha
        txa
        pha
        tya
        pha
        point p, sign
        jsr say
        pla
        tay
        pla
        tax
        pla
        sec
        sbc #1
        jsr deeper              ; and that one comes back here
        rts
bottom: lda #'!'
        inx
        iny
        rts
sign:   .text "=DEEP=\n"
        .byte 0
        .fill 2755, $EA
        .endproc
        .farproc deeper
        jmp deep
sign:   .text "=DEEPER=\n"
        .byte 0
        .fill 3987, $EA
        .endproc
        .farproc ghost
        point p, sign
        jsr say
        jsr phantom
        rts
sign:   .text "=GHOST=\n"
        .byte 0
        .fill 1476, $EA
        .endproc
        .farproc phantom
        point p, sign
        jsr say
        jsr ghost
        lda spectre
        rts
sign:   .text "=PHANTOM=\n"
        .byte 0
        .fill 1571, $EA
        .endproc
        .farproc spectre
        .word ghost, alpha
sign:   .text "=SPECTRE=\n"
        .byte 0
        .fill 685, $EA
        .endproc
        .farproc chooser
        point p, sign
        jsr say
        lda list+2
        sta q
        lda list+3
        sta q+1
        jmp go
list:   .word nobody, hidden
sign:   .text "=CHOOSER=\n"
        .byte 0
        .fill 561, $EA
        .endproc
        .farproc nobody
        point p, sign
        jsr say
        rts
sign:   .text "=NOBODY=\n"
        .byte 0
        .fill 478, $EA
        .endproc
        .farproc hidden
        point p, sign
        jsr say
        rts
sign:   .text "=HIDDEN=\n"
        .byte 0
        .fill 378, $EA
        .endproc
