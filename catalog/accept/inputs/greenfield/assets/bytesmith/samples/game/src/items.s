        .include "defs.s"
        .include "bell.s"
        .import say
        .export coin, ring, oldmap
        .farproc coin           ; what a coin is worth depends on how many there were
        ldx score
        lda worth,x
        clc
        adc score
        sta score
        print found
        rts
found:  .text "Монета!\n"
        .byte 0
        .endproc
        .farproc worth
        .byte 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5
        .endproc
        .farproc ring           ; A times
        tax
@again: lda #bell
        jsr putc
        dex
        bne @again
        lda #13
        jsr putc
        rts
        .endproc
        .farproc oldmap         ; was a nice idea
        .text ".████ ████ ████ ████ ████ ████ ████ ██\n"
        .text "████ ████ ████ ████ ████ ████ ████ ███\n"
        .text "███ ████ ████ ████ ████ ████ ████ ████\n"
        .text "██ ████ ████ ████ ████ ████ ████ ████ \n"
        .text "█ ████ ████ ████ ████ ████ ████ ████ █\n"
        .text " ████ ████ ████ ████ ████ ████ ████ ██\n"
        .text "████ ████ ████ ████ ████ ████ ████ ███\n"
        .text "███ ████ ████ ████ ████ ████ ████ ████\n"
        .text "██ ████ ████ ████ ████ ████ ████ ████ \n"
        .text "█.████ ████ ████.████ ████ ████ ████ █\n"
        .text " ████ ████ ████ ████ ████ ████ ████ ██\n"
        .text "████ ████ ████ ████ ████ ████ ████ ███\n"
        .text "███ ████ ████ ████ ████ ████ ████ ████\n"
        .text "██ ████ ████ ████ ████ ████ ████ ████.\n"
        .text "█ ████ ████ ████         █ ████ ████ █\n"
        .text " ████ ████ ██            .. ██ ████ ██\n"
        .text "████ ████ █             .  .  ████ ███\n"
        .text "███ ████ █       .             ██ ████\n"
        .text "██ ████ █  .           .    .    ████ \n"
        .text "█ ████ ██      .   .            ████.█\n"
        .text " ████ ██                         ██ ██\n"
        .text "████ ███    .         .      .   █ ███\n"
        .endproc
