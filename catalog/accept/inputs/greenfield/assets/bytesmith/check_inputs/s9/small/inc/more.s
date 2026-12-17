table:  .word b, start   ; in here
        .macro both
        .byte 3
        nop
        .text "X"
        .endmacro
        both
        .macro only
        .byte 4
        .word table
        .endmacro
        only
