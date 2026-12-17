        .import other
        .export one
start:  beq one                 ; over another .proc
        .proc one
loop:   bcs last
        .fill 100, 1
        jsr other
        rts
        .endproc
        .proc two
loop:   bne loop
        .fill 60, 2
        bcc one
last2:  rts
        .endproc
last:   .byte 1
