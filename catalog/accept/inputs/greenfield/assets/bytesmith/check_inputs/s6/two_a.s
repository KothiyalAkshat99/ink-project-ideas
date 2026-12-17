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
        .import draw, tally, say
        .export start, home
start:  jsr draw
        lda #<tally
        sta p
        lda #>tally
        sta p+1
        jmp (p)
        .farproc home
        print sign
        rts
sign:   .text "=HOME=\n"
        .byte 0
        .fill 5000, 0
        .endproc
        .farproc draft
        rts
        .endproc
