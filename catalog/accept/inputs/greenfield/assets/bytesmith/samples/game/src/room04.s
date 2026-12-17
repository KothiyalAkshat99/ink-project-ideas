; ЗАЛАТА НА МОЗАЙКАТА
        .include "defs.s"
        .import say, coin, ring
        .export room04

        .farproc room04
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
go_N:   ldx #5
        rts
go_S:   ldx #3
        rts
go_E:   ldx #7
        rts
go_W:   ldx #1
        rts
name:   .text "\n* ЗАЛАТА НА МОЗАЙКАТА *\n"
        .byte 0
picture:
        .text ".█████ █████ █████ █████ █████ █████ █\n"
        .text "█████ █████ █████ █████ █████ █████ ██\n"
        .text "████ █████ █████ █████ █████ █████ ███\n"
        .text "███ █████ █████ █████ █████ █████ ████\n"
        .text "██ █████ █████ █████ █████ █████ █████\n"
        .text "█ █████ █████ █████ █████ █████.█████.\n"
        .text " █████ █████ █████ █████ █████ █████.█\n"
        .text "█████ █████ █████ █████ █████ █████ ██\n"
        .text "████ █████ ████           ██ █████ ███\n"
        .text "███ █████                      ██ ████\n"
        .text "██ █████        . .              █████\n"
        .text "█ ████  ..               ..        ██ \n"
        .text " ███ .      .         .      .       █\n"
        .text "███                                   \n"
        .text "██     .  .             .  .          \n"
        .text "█                                     \n"
        .text "█                                     \n"
        .byte 0
story:
        .text "Ехото шепне зад стената. "
        .text "Чуваш камбана, много далече. "
        .text "Вятърът пита за една монета. "
        .text "Една котка рисува с тебешир по пода. "
        .text "Таванът е нисък и черен от сажди. "
        .text "Гласът на баба ти не те поглежда. "
        .text "На камъка пише: ФИЛИПОПОЛ. "
        .text "\n"
        .byte 0
leave:  ldx #0
        rts
        .endproc
