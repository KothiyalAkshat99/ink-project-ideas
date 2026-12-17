putc = $F000
first:  ldx #3
@loop:  lda #'A'
        jsr putc
count = 2
        dex
        bne @loop
second: ldx #count
@loop:  lda #'B'
        jsr putc
        dex
        bne @loop
        beq @end
@end:   rts
