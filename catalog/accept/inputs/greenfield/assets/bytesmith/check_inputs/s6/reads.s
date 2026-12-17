start:  jsr table
        lda table,x
        rts
        .farproc table
        rts
        .endproc
