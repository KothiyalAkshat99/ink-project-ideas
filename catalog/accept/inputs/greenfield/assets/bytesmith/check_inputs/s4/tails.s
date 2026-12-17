        jsr one
        rts
        .tails on
two:    jsr one
        rts
        jsr one
here:   rts                     ; somebody may come here
        jsr one
        nop
        rts
        .proc three
        jsr one                 ; a remark does not matter

        rts
        .endproc
        beq two
        jsr one
        .tails off
        rts
one:    jsr two
        rts
