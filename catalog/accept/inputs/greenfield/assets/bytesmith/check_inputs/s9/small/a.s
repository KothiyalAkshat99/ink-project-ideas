        .macro leap where
        beq \where
        lda #1
        bne \where
        .endmacro
        .import b
        .byte 1
start:  leap end
        .fill 120, $EA
mid:    bcs end
@x:     jsr b
        .fill 30, $EA
end:    leap start
        leap mid
        lda #<table
        .include "inc/more.s"
        rts
