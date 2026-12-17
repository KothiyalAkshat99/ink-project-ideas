; ПЕЩТА НА ГРЪНЧАРЯ
        .include "defs.s"
        .import say, coin, ring
        .export room07

        .farproc room07
        print name
        print picture
        print story
        jsr coin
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
go_N:   ldx #8
        rts
go_S:   ldx #6
        rts
go_E:   ldx #10
        rts
go_W:   ldx #3
        rts
name:   .text "\n* ПЕЩТА НА ГРЪНЧАРЯ *\n"
        .byte 0
picture:
        .text ".██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ ██ █\n"
        .text "██████████████████████████████████████\n"
        .text "█.██ ██ ██ ██ ██.██ ██ ██ ██ ██ ██ ██ \n"
        .text "██████████████████████████████████████\n"
        .text "██ ██ ██ ██.██ ██ ██ ██.██ ██ ██ ██ ██\n"
        .text "██████████████████████████████████████\n"
        .text " ██ ██ ██ ██ ██ ██    ██ ██ ██ ██ ██ █\n"
        .text "███████████████           ████████████\n"
        .text "█ ██ ██ ██ ██  .   .         ██ ██ ██ \n"
        .text "███████████              ..   ████████\n"
        .text "██ ██ ██ █                     █ ██ ██\n"
        .text "██████████                     ███████\n"
        .text " ██ ██ ██                       █ ██ █\n"
        .text "█████████ .             .  .    ██████\n"
        .text "█ ██ ██                          █ ██ \n"
        .byte 0
story:
        .text "Сянката чака от сто години. "
        .text "Гласът на баба ти брои стъпките ти. "
        .text "Една котка мирише на тамян и мокър камък. "
        .text "Вятърът брои стъпките ти. "
        .text "В ъгъла лежи счупена амфора. "
        .text "Чуваш камбана, много далече. "
        .text "Търговецът знае пътя, но мълчи. "
        .text "Някой пита за една монета. "
        .text "Гласът на баба ти чака от сто години. "
        .text "В ъгъла лежи счупена амфора. "
        .text "\n"
        .byte 0
        .endproc
