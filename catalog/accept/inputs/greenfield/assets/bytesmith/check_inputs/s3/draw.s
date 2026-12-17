        .include "defs.s"
        .export draw, width, shown
        .export column
width   = 5
loop    = $20                   ; not the loop of main.s
shown:  .byte 0
        .proc draw
        ldx #width
loop:   lda #'*'
        jsr putc
        dex
        bne loop
        inc shown
        jsr column
        rts
        .endproc
        .proc column
loop:   lda #13
        jsr putc
        lda loop
        ldx $20
        bne done
done:   rts
        .endproc
        lda loop
