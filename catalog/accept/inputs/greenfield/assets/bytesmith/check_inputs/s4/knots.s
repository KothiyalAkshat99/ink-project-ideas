; crossed
f0:
        lda #7
        lda #7
        bmi g0
        inx
        lda #7
        sta $0400
        lda #7
        .fill 40, $EA
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcc f0
        sta $0400
        inx
g0:
        lda #7
        inx
f1:
        sta $0400
        inx
        bcc g1
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        .fill 40, $EA
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        bvc f1
        lda #7
        inx
g1:
        sta $0400
f2:
        sta $0400
        inx
        bcc g2
        lda #7
        sta $0400
        sta $0400
        .fill 40, $EA
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        bmi f2
        lda #7
        lda #7
g2:
        sta $0400
f3:
        lda #7
        lda #7
        bcs g3
        lda #7
        inx
        sta $0400
        sta $0400
        .fill 40, $EA
        inx
        sta $0400
        .fill 40, $EA
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        inx
        inx
        bvs f3
        lda #7
g3:
        lda #7
        inx
f4:
        lda #7
        lda #7
        bvc g4
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        .fill 40, $EA
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bmi f4
        sta $0400
        lda #7
g4:
        sta $0400
f5:
        lda #7
        lda #7
        bne g5
        inx
        .fill 40, $EA
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        bmi f5
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
g5:
        sta $0400
        inx
