; tables.s: at most 2 banks. scores reads names, music reads notes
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
        jsr intro
        jsr scores
        jsr music
        rts
hello:  .text "ТАБЛИЦИ:\n"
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
        .farproc intro
        point p, sign
        jsr say
        rts
sign:   .text "=INTRO=\n"
        .byte 0
        .fill 779, $EA
        .endproc
        .farproc scores
        point p, sign
        jsr say
        ldx #2
@l:     lda names,x
        jsr putc
        dex
        bpl @l
        rts
sign:   .text "=SCORES=\n"
        .byte 0
        .fill 3567, $EA
        .endproc
        .farproc music
        point p, sign
        jsr say
        ldx #2
@l:     lda notes,x
        jsr putc
        dex
        bpl @l
        rts
sign:   .text "=MUSIC=\n"
        .byte 0
        .fill 3368, $EA
        .endproc
        .farproc notes
        .text "АБВ"
sign:   .text "=NOTES=\n"
        .byte 0
        .fill 3888, $EA
        .endproc
        .farproc names
        .text "ЯЮЬ"
sign:   .text "=NAMES=\n"
        .byte 0
        .fill 3688, $EA
        .endproc
        .farproc unused
        point p, sign
        jsr say
        rts
sign:   .text "=UNUSED=\n"
        .byte 0
        .fill 2478, $EA
        .endproc
