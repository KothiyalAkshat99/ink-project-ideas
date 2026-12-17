        .macro set a, b
        lda #\a
        sta \b
        .endmacro
        set 1, 2
        set 300, 2
        set 1
        set 1, nobody
        rts
