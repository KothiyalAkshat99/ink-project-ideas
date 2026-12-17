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
        .tails on
start:  lda #'A'
        sta keys
        jsr room
        lda #0
        sta keys
        jsr room
        print bye
        rts
room:   print enter
        jsr inside
        print leave
        rts
inside: jsr third               ; the third room
        print gold
        rts
third:  jsr need_key
        rts
need_key: lda keys
        bne @have
        pla                     ; no key: back to whoever called the room,
        pla                     ; not to the room
@have:  rts
gold:   .text "ЗЛАТО "
        .byte 0
keys:   .byte 0
enter:  .text "ВРАТА "
        .byte 0
leave:  .text "ПАК\n"
        .byte 0
bye:    .text "КРАЙ\n"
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
