start:  lda #256
        lda (msg),y
        ldq #1
        sta #1          ; no
        rts             ; fine
msg:    .text "FINE"
msg:    .byte 1
        .byte -129
        .word 65536
        jmp nobody
        .text "no end
        lda 5 5
        ldx msg,x
        lda #$1G
        .org $1000
        .byte
        .nothing 3
        rts
