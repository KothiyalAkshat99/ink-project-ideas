; every instruction there is
        BRK
        ora ($34,x)
        ora $34
        ASL $34
        php
        ORA #$12
        asl a
        ora $5678
        asl $5678
l16:   bpl l16
        ora ($34),y
        ORA $34,x
        asl $34,x
        CLC
        ora $5678,y
        ora $5678,x
        ASL $5678,x
        jsr $5678
        AND ($34,x)
        BIT $34
        and $34
        rol $34
        plp
        and #$12
        ROL a
        bit $5678
        AND $5678
        rol $5678
l48:   bmi l48
        and ($34),y
        and $34,x
        ROL $34,x
        sec
        AND $5678,y
        and $5678,x
        rol $5678,x
        rti
        eor ($34,x)
        EOR $34
        lsr $34
        PHA
        eor #$12
        lsr a
        jmp $5678
        eor $5678
        LSR $5678
l80:   bvc l80
        EOR ($34),y
        eor $34,x
        lsr $34,x
        cli
        eor $5678,y
        EOR $5678,x
        lsr $5678,x
        RTS
        adc ($34,x)
        adc $34
        ROR $34
        pla
        ADC #$12
        ror a
        JMP ($5678)
        adc $5678
        ror $5678
l112:   bvs l112
        adc ($34),y
        ADC $34,x
        ror $34,x
        SEI
        adc $5678,y
        adc $5678,x
        ROR $5678,x
        STA ($34,x)
        STY $34
        sta $34
        stx $34
        dey
        TXA
        sty $5678
        STA $5678
        stx $5678
l144:   bcc l144
        sta ($34),y
        sty $34,x
        sta $34,x
        STX $34,y
        tya
        STA $5678,y
        txs
        sta $5678,x
        ldy #$12
        lda ($34,x)
        LDX #$12
        ldy $34
        LDA $34
        ldx $34
        TAY
        lda #$12
        tax
        ldy $5678
        lda $5678
        LDX $5678
l176:   bcs l176
        LDA ($34),y
        LDY $34,x
        lda $34,x
        ldx $34,y
        clv
        lda $5678,y
        TSX
        ldy $5678,x
        LDA $5678,x
        ldx $5678,y
        CPY #$12
        cmp ($34,x)
        cpy $34
        cmp $34
        DEC $34
        iny
        CMP #$12
        dex
        CPY $5678
        cmp $5678
        dec $5678
l208:   bne l208
        cmp ($34),y
        CMP $34,x
        dec $34,x
        CLD
        cmp $5678,y
        cmp $5678,x
        DEC $5678,x
        cpx #$12
        SBC ($34,x)
        CPX $34
        sbc $34
        inc $34
        inx
        sbc #$12
        NOP
        cpx $5678
        SBC $5678
        inc $5678
l240:   beq l240
        sbc ($34),y
        sbc $34,x
        INC $34,x
        sed
        SBC $5678,y
        sbc $5678,x
        inc $5678,x
