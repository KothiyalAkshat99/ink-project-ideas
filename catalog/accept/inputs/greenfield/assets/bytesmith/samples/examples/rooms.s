; rooms.s: at most 3 banks. Two of the rooms are never entered
; what all files share
putc    = $F000
over    = $F003
getk    = $F006
p       = $10                   ; a pointer for say
score   = $12
        .macro point to, where
        lda #<\where
        sta \to
        lda #>\where
        sta \to+1
        .endmacro
        .macro print text       ; changes A and Y
        point p, \text
        jsr say
        .endmacro
        .macro wait n
        ldx #\n
@loop:  dex
        bne @loop
        .endmacro
start:  print hello
        jsr cellar
        jsr well
        jsr bridge
        jsr chapel
        jsr granary
        jsr gate
        rts
hello:  .text "СТАИ:\n"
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
        .farproc cellar
        point p, sign
        jsr say
        rts
sign:   .text "=CELLAR=\n"
        .byte 0
        .fill 2078, $EA
        .endproc
        .farproc well
        point p, sign
        jsr say
        rts
sign:   .text "=WELL=\n"
        .byte 0
        .fill 4080, $EA
        .endproc
        .farproc oldstair
        point p, sign
        jsr say
        rts
sign:   .text "=OLDSTAIR=\n"
        .byte 0
        .fill 2976, $EA
        .endproc
        .farproc bridge
        point p, sign
        jsr say
        rts
sign:   .text "=BRIDGE=\n"
        .byte 0
        .fill 4978, $EA
        .endproc
        .farproc chapel
        point p, sign
        jsr say
        rts
sign:   .text "=CHAPEL=\n"
        .byte 0
        .fill 5978, $EA
        .endproc
        .farproc lostroom
        point p, sign
        jsr say
        rts
sign:   .text "=LOSTROOM=\n"
        .byte 0
        .fill 6976, $EA
        .endproc
        .farproc granary
        point p, sign
        jsr say
        rts
sign:   .text "=GRANARY=\n"
        .byte 0
        .fill 3977, $EA
        .endproc
        .farproc gate
        point p, sign
        jsr say
        rts
sign:   .text "=GATE=\n"
        .byte 0
        .fill 3080, $EA
        .endproc
