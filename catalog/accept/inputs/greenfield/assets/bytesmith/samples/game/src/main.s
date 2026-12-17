; ПОДЗЕМИЯТА НА ФИЛИПОПОЛ
        .include "defs.s"
        .import PRNUMB
        .import room01, room02, room03, room04, room05, room06, room07, room08, room09, room10, room11, room12, room13, room14, room15, room16, room17, room18
        .export say
room    = $14
where   = $15

start:  lda #0
        sta score
        print title
        ldx #1
next:   stx room
        txa
        beq end
        asl
        tax
        lda table-2,x
        sta where
        lda table-1,x
        sta where+1
        jsr enter
        jmp next
enter:  jmp (where)
end:    print points
        lda score
        jsr PRNUMB
        lda #13
        jmp putc
table:  .word room01, room02, room03, room04, room05, room06
        .word room07, room08, room09, room10, room11, room12
        .word room13, room14, room15, room16, room17, room18
title:  .incbin "title.bin"
        .byte 0
points: .text "\nТочки: "
        .byte 0
say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
