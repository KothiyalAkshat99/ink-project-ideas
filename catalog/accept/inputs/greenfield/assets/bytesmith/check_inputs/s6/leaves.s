start:  jsr a
        rts
        .farproc a
        bne b
        bne start
        rts
        .endproc
        .farproc b
        rts
        .endproc
