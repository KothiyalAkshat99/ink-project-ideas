; the first one, as always
putc    = $F000

start:  ldx #0
next:   lda msg,x
        beq done
        jsr putc
        inx
        bne next
done:   rts
msg:    .text "HELLO, MARITSA\n"
        .byte 0
