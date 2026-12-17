; squares up to 20, in decimal, without a multiplication
putc    = $F000
n       = $10                   ; which one
sum     = $11                   ; two bytes
rest    = $13
        .org $0900

        lda #0
        sta n
        sta sum
        sta sum+1
row:    jsr number
        lda #13
        jsr putc
        lda n                   ; the next square is 2n+1 further
        asl
        sec
        adc sum
        sta sum
        bcc same
        inc sum+1
same:   inc n
        lda n
        cmp #[4*5]+1
        bcc row
        rts

number: lda sum
        sta rest
        lda sum+1
        sta rest+1
        ldy #0                  ; which digit
digit:  ldx #'0'
less:   sec
        lda rest
        sbc tens,y
        pha
        lda rest+1
        sbc tens+1,y
        bcc write
        sta rest+1
        pla
        sta rest
        inx
        bne less
write:  pla
        txa
        jsr putc
        iny
        iny
        cpy #size
        bne digit
        rts
tens:   .word 100, 10, 1
size    = 6
