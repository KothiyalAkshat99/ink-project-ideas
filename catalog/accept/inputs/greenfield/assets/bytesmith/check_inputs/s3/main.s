        .include "defs.s"
        .org $0A00
        .import say, draw, width, shown
        .export start
start:  print hello
        ldx #3
loop:   txa
        pha
        jsr draw
        pla
        tax
        dex
        bne loop
        lda #width
        cmp width               ; long, also for a 5
        lda shown
        clc
        adc #'0'
        jsr putc
        rts
hello:  .text "ТРИ РЕДА:\n"
        .byte 0
