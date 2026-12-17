; ИЗХОДЪТ КЪМ МАРИЦА
        .include "defs.s"
        .import say, coin, ring
        .export room18

        .farproc room18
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
go_N:   ldx #18
        rts
go_S:   ldx #17
        rts
go_E:   ldx #18
        rts
go_W:   ldx #14
        rts
name:   .text "\n* ИЗХОДЪТ КЪМ МАРИЦА *\n"
        .byte 0
picture:
        .text ".████ ████ ████ ████ ████ ████ ████ ██\n"
        .text "███ ████ ████ ████ ████ ████ ████ ████\n"
        .text "█ ████ ████ ████ ████ ████.████ ████ █\n"
        .text "████ ████ ████ ████ ████ ████ ████ ███\n"
        .text "██ ████ ████ ████ ████ ████ ████ ████.\n"
        .text " ████ ████ ████ ████ ████ ████ ████ ██\n"
        .text "███ ████ ████ ████ ████ ████ ████ ████\n"
        .text "█ ████ ████ ████ ████ ████ ████ ████ █\n"
        .text "████ ████ ████ ████ ████ ████ ████ ███\n"
        .text "██ ████ ████ ████ ████ ████ ████ ████ \n"
        .text " ████ ████ ████           ████ ████ ██\n"
        .text "███ ████ ███                 ████ ████\n"
        .text "█ ████ ███                      ████ █\n"
        .text "████ ████   .         .      .  ██ ███\n"
        .text "██ ████                          ████ \n"
        .text " ████ █        .   .            . █ ██\n"
        .text "███ ██.    .           .    .      ███\n"
        .text "█ ████           .                .█ █\n"
        .text "████   .  .             .  .        ██\n"
        .byte 0
story:
        .text "Вятърът шепне зад стената. "
        .text "Войникът пита за една монета. "
        .text "Тук някой е палил огън вчера. "
        .text "Войникът пита за една монета. "
        .text "Вратата на изток е заяла. "
        .text "Тук някой е палил огън вчера. "
        .text "\n"
        .byte 0
leave:  ldx #0
        rts
        .endproc
