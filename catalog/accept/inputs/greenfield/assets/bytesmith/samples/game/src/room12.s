; ВОДОСТОКЪТ
        .include "defs.s"
        .import say, coin, ring
        .export room12

        .farproc room12
        print name
        print picture
        print story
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
go_N:   ldx #13
        rts
go_S:   ldx #11
        rts
go_E:   ldx #15
        rts
go_W:   ldx #8
        rts
name:   .text "\n* ВОДОСТОКЪТ *\n"
        .byte 0
picture:
        .text ".                .                .   \n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "                                      \n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "                                      \n"
        .text "██████████████████████████████████████\n"
        .text "██████████████████████████████████████\n"
        .text "███████████████ . .       ████████████\n"
        .text "██████████                     ███████\n"
        .text "   .          .     .          .     .\n"
        .text "██████  ..               ..        ███\n"
        .text "████             .                .  █\n"
        .text "███            .   .            .   . \n"
        .text "██   .      .         .      .        \n"
        .text "                                      \n"
        .text "█   .        .       .        .       \n"
        .text "█                                     \n"
        .byte 0
story:
        .text "Гласът на баба ти рисува с тебешир по пода. "
        .text "Една котка знае пътя, но мълчи. "
        .text "Под плочата звъни кухо. "
        .text "Вратата на изток е заяла. "
        .text "В ъгъла лежи счупена амфора. "
        .text "Чуваш камбана, много далече. "
        .text "Вратата на изток е заяла. "
        .text "Гласът на баба ти не те поглежда. "
        .text "Старият пазач се смее тихо. "
        .text "\n"
        .byte 0
leave:  ldx #0
        rts
        .endproc
