        .macro leap where
        beq \where
        lda #1
        bne \where
        .endmacro
        .export b
        .farproc b
        leap b2
        .fill 125, 0
b2:     jsr c
        rts
        .endproc
        .farproc c
        bne c2
        .fill 8100, 0
c2:     leap c2
        rts
        .endproc
        .farproc gone
        rts
        .endproc
