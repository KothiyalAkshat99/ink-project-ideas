; ЗАБРАВЕНИЯТ СКЛАД
        .include "defs.s"
        .include "bell.s"
        .import say, coin, ring
        .export room11

        .farproc room11
        print name
        print picture
        print story
        lda #2
        jsr ring
ask:    jsr getk
        cmp #0
        beq leave
        cmp #'N'
        beq go_N
        cmp #'S'
        beq go_S
        cmp #'E'
        beq go_E
        cmp #'W'
        beq go_W
        bne ask
leave:  ldx #0
        rts
go_N:   ldx #12
        rts
go_S:   ldx #10
        rts
go_E:   ldx #14
        rts
go_W:   ldx #7
        rts
name:   .text "\n* ЗАБРАВЕНИЯТ СКЛАД *\n"
        .byte 0
picture:
        .text ".                .                .   \n"
        .text "                                      \n"
        .text "                                      \n"
        .text "       .  .             .  .          \n"
        .text "                                      \n"
        .text "     .      .         .      .        \n"
        .text "        ..               ..           \n"
        .text " .              . .              . .  \n"
        .text "                                      \n"
        .text "                                      \n"
        .text "    .        .       .        .       \n"
        .text "  .            .   .            .   . \n"
        .text "   .          .     .          .     .\n"
        .text "                                      \n"
        .text "      .    .           .    .         \n"
        .text "                                      \n"
        .text "                                      \n"
        .text ".                .                .   \n"
        .byte 0
story:
        .text "По стената тече вода. "
        .text "Ехото гаси свещта. "
        .text "На камъка пише: ФИЛИПОПОЛ. "
        .text "Една котка се смее тихо. "
        .text "Гласът на баба ти брои стъпките ти. "
        .text "Една котка знае пътя, но мълчи. "
        .text "Капката шепне зад стената. "
        .text "Вятърът шепне зад стената. "
        .text "Гласът на баба ти мирише на тамян и мокър камък. "
        .text "Подът е мокър. "
        .text "Една котка рисува с тебешир по пода. "
        .text "\n"
        .byte 0
        .endproc
