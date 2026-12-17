start:  nop
        jsr nothere
        .import missing
        lda missing
        .proc a
x:      nop
        .endproc
        jmp x
