start:  jsr a
        rts
        .farproc a
        lda b
        .fill 4200,0
        .endproc
        .farproc b
        .fill 4200,0
        .endproc
