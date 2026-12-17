; КАЗАРМАТА
        .include "defs.s"
        .import say, coin, ring
        .export room17

        .farproc room17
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
leave:  ldx #0
        rts
go_N:   ldx #18
        rts
go_S:   ldx #16
        rts
go_E:   ldx #18
        rts
go_W:   ldx #13
        rts
name:   .text "\n* КАЗАРМАТА *\n"
        .byte 0
picture:
        .text ".██████ ██████ ██████ ██████ ██████ ██\n"
        .text " ██████ ██████ ██████.██████ ██████ ██\n"
        .text " ██████.██████ ██████ ██████ ██████ ██\n"
        .text " ██████ ██████ ██████ ██████ ██████ ██\n"
        .text " ██████ ██████ ██████ ██████ ██████ ██\n"
        .text " ██████ ██████             █ ██████ ██\n"
        .text " ██████ ███                   █████ ██\n"
        .text " ██████ █                       ███ ██\n"
        .text " ██████       .     .          .  █ ██\n"
        .text " █████      .         .      .      ██\n"
        .text " ████                               ██\n"
        .text " ████                               ██\n"
        .text " ███                                 █\n"
        .text " ███           .   .            .   .█\n"
        .byte 0
story:
        .text "Търговецът гаси свещта. "
        .text "Търговецът чака от сто години. "
        .text "Капката мирише на тамян и мокър камък. "
        .text "Търговецът пита за една монета. "
        .text "Подът е мокър. "
        .text "Гласът на баба ти мирише на тамян и мокър камък. "
        .text "Старият пазач шепне зад стената. "
        .text "На север има светлина. "
        .text "\n"
        .byte 0
        .endproc
