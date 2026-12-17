        .import PUTKEY, GETKEY, PRINTS, PRNUMB
putc = $F000
start:  ldy #0
@in:    lda keys,y
        beq @out
        jsr PUTKEY
        iny
        bne @in
@out:   jsr GETKEY
        beq @end
        jsr putc
        jmp @out
@end:   lda #42
        jmp PRNUMB
keys:   .text "МАРИЦА"
        .byte 0
