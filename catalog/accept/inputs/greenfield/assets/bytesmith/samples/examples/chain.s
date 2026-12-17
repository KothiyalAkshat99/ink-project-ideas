; each of these pushes the next one. It ends with nobody being short
        bcc t0
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        bcc t1
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
t0:
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        bcs t2
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        inx
t1:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl t3
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t2:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvc t4
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
t3:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bvs t5
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
t4:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvc t6
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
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
        sta $0400
t5:
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        bmi t7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t6:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne t8
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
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
        lda #7
        lda #7
        sta $0400
t7:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bne t9
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
t8:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvc t10
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t9:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        beq t11
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
t10:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bvs t12
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
t11:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bmi t13
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
t12:
        lda #7
        inx
        inx
        sta $0400
        inx
        lda #7
        inx
        beq t14
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
t13:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bvc t15
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
t14:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bcs t16
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
t15:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bvc t17
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
t16:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq t18
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
t17:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bcc t19
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
t18:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs t20
        lda #7
        lda #7
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        inx
        lda #7
        inx
t19:
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        bcc t21
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
t20:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvc t22
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
t21:
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        bpl t23
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
t22:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        beq t24
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
t23:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcs t25
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
t24:
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        bvs t26
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
t25:
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        bpl t27
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t26:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs t28
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
t27:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bmi t29
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
t28:
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        bpl t30
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
t29:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvs t31
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
t30:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bmi t32
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
t31:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        bmi t33
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t32:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bmi t34
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
t33:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bcc t35
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
t34:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvs t36
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        inx
        inx
        sta $0400
        lda #7
        lda #7
t35:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcs t37
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
t36:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bpl t38
        inx
        lda #7
        inx
        inx
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
t37:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        beq t39
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
t38:
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        bne t40
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
t39:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bcc t41
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
t40:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bmi t42
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
t41:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bcs t43
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
t42:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq t44
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
t43:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl t45
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
t44:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        beq t46
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
t45:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bne t47
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
t46:
        sta $0400
        inx
        inx
        inx
        sta $0400
        inx
        inx
        bvs t48
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
t47:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bne t49
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
t48:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bcs t50
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
t49:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bpl t51
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        lda #7
t50:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t52
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        lda #7
        inx
t51:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvc t53
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
t52:
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        bcs t54
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
t53:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl t55
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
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
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
t54:
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
        bne t56
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
t55:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq t57
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
t56:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs t58
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
t57:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcc t59
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
t58:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        beq t60
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t59:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bne t61
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
t60:
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        bvs t62
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
t61:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvc t63
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
t62:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs t64
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
t63:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bpl t65
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
t64:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq t66
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        inx
        lda #7
        sta $0400
t65:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi t67
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
t66:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bpl t68
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
t67:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bvs t69
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t68:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bvs t70
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
t69:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        beq t71
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
t70:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvs t72
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
t71:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq t73
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
t72:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bcc t74
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
t73:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bcc t75
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
t74:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bpl t76
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
t75:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvc t77
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
t76:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl t78
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
t77:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcs t79
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
t78:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs t80
        lda #7
        lda #7
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
t79:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcc t81
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
t80:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcc t82
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
t81:
        inx
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        inx
        bvs t83
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t82:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bne t84
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t83:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bvs t85
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
t84:
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bmi t86
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
t85:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bcs t87
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
t86:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs t88
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
t87:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne t89
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
t88:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bpl t90
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
t89:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bne t91
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
t90:
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        bvs t92
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
t91:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcc t93
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
t92:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs t94
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
t93:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        beq t95
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
t94:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs t96
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t95:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        beq t97
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
t96:
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        bmi t98
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        inx
        inx
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
t97:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq t99
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t98:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvc t100
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        lda #7
t99:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        beq t101
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
t100:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        beq t102
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
t101:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvc t103
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
t102:
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        bvs t104
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
t103:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bpl t105
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
t104:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bmi t106
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
t105:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        bvs t107
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
t106:
        sta $0400
        sta $0400
        inx
        inx
        inx
        lda #7
        bpl t108
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        inx
t107:
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bpl t109
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
t108:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bvc t110
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
t109:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvs t111
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
t110:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bcc t112
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
t111:
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        bne t113
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t112:
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        inx
        inx
        bpl t114
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
t113:
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        bmi t115
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
t114:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl t116
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
t115:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl t117
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
t116:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        bcc t118
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t117:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bcc t119
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
t118:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvc t120
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
t119:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs t121
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
t120:
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        bvc t122
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
t121:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bmi t123
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
t122:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bvs t124
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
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
        sta $0400
        inx
t123:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne t125
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
t124:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne t126
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
t125:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcc t127
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
t126:
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        bvs t128
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
t127:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvc t129
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
t128:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcc t130
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
t129:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bne t131
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
t130:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bvs t132
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
t131:
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        bmi t133
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t132:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bvs t134
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t133:
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        beq t135
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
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
        lda #7
        sta $0400
        lda #7
t134:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        beq t136
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
t135:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvs t137
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
t136:
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        beq t138
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
t137:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs t139
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t138:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcs t140
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
t139:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bmi t141
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
t140:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bcc t142
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
t141:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcc t143
        inx
        inx
        sta $0400
        sta $0400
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
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
t142:
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        inx
        beq t144
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
t143:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        bmi t145
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
t144:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bmi t146
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
t145:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bvs t147
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
t146:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcs t148
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        inx
        inx
t147:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvs t149
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        lda #7
t148:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bcs t150
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
t149:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bcs t151
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
t150:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bmi t152
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
t151:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        bpl t153
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t152:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bmi t154
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
t153:
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        bvc t155
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
t154:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bcs t156
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
t155:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bcs t157
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t156:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc t158
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t157:
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        bvc t159
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
t158:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bvs t160
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
t159:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne t161
        lda #7
        inx
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
t160:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl t162
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
t161:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t163
        lda #7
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
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
t162:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        beq t164
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
t163:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs t165
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
t164:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bpl t166
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
t165:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        bcs t167
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
t166:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        bpl t168
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t167:
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        bvs t169
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t168:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        beq t170
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
t169:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        beq t171
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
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
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t170:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl t172
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
t171:
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bcc t173
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t172:
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        beq t174
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
t173:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bvs t175
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
t174:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        bne t176
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
t175:
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        bne t177
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
t176:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bmi t178
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
t177:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bpl t179
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
t178:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        beq t180
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
t179:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq t181
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        inx
        sta $0400
        inx
t180:
        inx
        lda #7
        inx
        lda #7
        sta $0400
        inx
        inx
        bmi t182
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
t181:
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        beq t183
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
t182:
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        bcc t184
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
t183:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq t185
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
t184:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bcc t186
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        inx
t185:
        inx
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        bne t187
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
t186:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq t188
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
t187:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bcs t189
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
t188:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        beq t190
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
t189:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs t191
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
t190:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs t192
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
t191:
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        bpl t193
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
t192:
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        bvc t194
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
t193:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcc t195
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
t194:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        bpl t196
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
t195:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvs t197
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
t196:
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        beq t198
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
t197:
        inx
        sta $0400
        inx
        lda #7
        inx
        lda #7
        inx
        bvs t199
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
t198:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bcc t200
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
t199:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t201
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
t200:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        bne t202
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        inx
        lda #7
t201:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bcc t203
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
t202:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bvc t204
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
t203:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvc t205
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
t204:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bne t206
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
t205:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bcs t207
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
t206:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvc t208
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        sta $0400
t207:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t209
        lda #7
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
t208:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl t210
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
t209:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bcs t211
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
t210:
        inx
        inx
        lda #7
        sta $0400
        inx
        lda #7
        inx
        bcs t212
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
t211:
        inx
        lda #7
        inx
        inx
        lda #7
        inx
        lda #7
        inx
        bpl t213
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
t212:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        bcs t214
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
t213:
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        bcs t215
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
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
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
t214:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bne t216
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
t215:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bne t217
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
t216:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bne t218
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
t217:
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        bcc t219
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
t218:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne t220
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
t219:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bcc t221
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
t220:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bvc t222
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
t221:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t223
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
t222:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bpl t224
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
t223:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq t225
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
t224:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bne t226
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
t225:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc t227
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
t226:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        beq t228
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
t227:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bne t229
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
t228:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        bmi t230
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        inx
        lda #7
        inx
t229:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvs t231
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        inx
t230:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bpl t232
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
t231:
        inx
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        beq t233
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
t232:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        bcc t234
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
t233:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        beq t235
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        inx
t234:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bvc t236
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t235:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        inx
        bcc t237
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
t236:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcc t238
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
t237:
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        bne t239
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        inx
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
t238:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        beq t240
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
t239:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bcc t241
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
t240:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bvs t242
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
t241:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        bcs t243
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
t242:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bvs t244
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
t243:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bpl t245
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
t244:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        beq t246
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
t245:
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        bvc t247
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
t246:
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        inx
        beq t248
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
t247:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc t249
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
t248:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        bmi t250
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
t249:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bne t251
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
t250:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bmi t252
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
t251:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bvc t253
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
t252:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcc t254
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
t253:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl t255
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
t254:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bne t256
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
t255:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        beq t257
        inx
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
t256:
        inx
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        bne t258
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
t257:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvc t259
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
t258:
        lda #7
        .fill 40, $EA
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
t259:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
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
        .fill 40, $EA
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
u0:
        .fill 40, $EA
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
u1:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bpl u0
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
u2:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bpl u1
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u3:
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        beq u2
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u4:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        bcc u3
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u5:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        bmi u4
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
u6:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bne u5
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u7:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bcs u6
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
u8:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvc u7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
u9:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc u8
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u10:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bne u9
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
u11:
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        bpl u10
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
u12:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bne u11
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
u13:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bvc u12
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
u14:
        sta $0400
        inx
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        beq u13
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
u15:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcs u14
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
u16:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        bcs u15
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u17:
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvc u16
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
u18:
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        bne u17
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
u19:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs u18
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u20:
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bne u19
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u21:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvc u20
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
u22:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        lda #7
        beq u21
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
u23:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        beq u22
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
u24:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bpl u23
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u25:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcs u24
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
u26:
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bne u25
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
u27:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
        inx
        beq u26
        inx
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
u28:
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        bne u27
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
u29:
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        inx
        bvs u28
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u30:
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        bpl u29
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        inx
u31:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        bvc u30
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u32:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bcc u31
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u33:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        bvc u32
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
u34:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvc u33
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u35:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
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
        beq u34
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
u36:
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc u35
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u37:
        inx
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bcs u36
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u38:
        inx
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs u37
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
u39:
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        bcc u38
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
u40:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        bcc u39
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
u41:
        inx
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        bmi u40
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
u42:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bcc u41
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
u43:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        lda #7
        bcs u42
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u44:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bcc u43
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
u45:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bcc u44
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
u46:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bne u45
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
u47:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        inx
        sta $0400
        lda #7
        lda #7
        bvc u46
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
u48:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        inx
        bvc u47
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        inx
u49:
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bpl u48
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
u50:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        bcc u49
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
u51:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bcs u50
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
u52:
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        bcc u51
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u53:
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvs u52
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
u54:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        lda #7
        inx
        inx
        lda #7
        bne u53
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
u55:
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        bmi u54
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u56:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bcs u55
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
u57:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        lda #7
        inx
        lda #7
        sta $0400
        inx
        bvc u56
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        inx
u58:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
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
        sta $0400
        bmi u57
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
u59:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        bvs u58
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u60:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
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
        bpl u59
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
u61:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        bcs u60
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
u62:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        bmi u61
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
u63:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bpl u62
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
u64:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        bpl u63
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
u65:
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        bmi u64
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u66:
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        lda #7
        bvs u65
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u67:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        bvs u66
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
u68:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        beq u67
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
u69:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        inx
        bvc u68
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u70:
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvs u69
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
u71:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        bcs u70
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
u72:
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        bcc u71
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u73:
        lda #7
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
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bvs u72
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u74:
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc u73
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        inx
u75:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        beq u74
        lda #7
        inx
        inx
        lda #7
        inx
        lda #7
        lda #7
        inx
u76:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        beq u75
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u77:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        inx
        bvc u76
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
u78:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        bcc u77
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u79:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        bcs u78
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
u80:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        inx
        beq u79
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
u81:
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcs u80
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u82:
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        inx
        bmi u81
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
u83:
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        inx
        bpl u82
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u84:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        inx
        sta $0400
        lda #7
        bvs u83
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u85:
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        bne u84
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
u86:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        beq u85
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
u87:
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bvc u86
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
u88:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcc u87
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u89:
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bpl u88
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u90:
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        bpl u89
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
u91:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bne u90
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u92:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bvs u91
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u93:
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bvs u92
        lda #7
        inx
        lda #7
        lda #7
        inx
        sta $0400
        inx
u94:
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bvs u93
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u95:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        bcs u94
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u96:
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        bvs u95
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u97:
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        bcc u96
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
u98:
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        bcs u97
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        inx
u99:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bne u98
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u100:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bvc u99
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
u101:
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs u100
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
u102:
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        bmi u101
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u103:
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcc u102
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u104:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        inx
        bmi u103
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
u105:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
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
        inx
        sta $0400
        sta $0400
        sta $0400
        bmi u104
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u106:
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        inx
        bne u105
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
u107:
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bvs u106
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
u108:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bpl u107
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u109:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        bcs u108
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u110:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        inx
        inx
        bmi u109
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
u111:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        bpl u110
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u112:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        bcc u111
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u113:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        beq u112
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
u114:
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        bvs u113
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u115:
        inx
        sta $0400
        inx
        inx
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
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
        inx
        bvs u114
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u116:
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bpl u115
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
u117:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        beq u116
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u118:
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        bcc u117
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
u119:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        bmi u118
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u120:
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bvc u119
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
u121:
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        inx
        lda #7
        bvc u120
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
u122:
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        bmi u121
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
u123:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bne u122
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
u124:
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi u123
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
u125:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcc u124
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
u126:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        bpl u125
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
u127:
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        inx
        sta $0400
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
        lda #7
        inx
        bvc u126
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
u128:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bmi u127
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
u129:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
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
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        bne u128
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u130:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bvs u129
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
u131:
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bvc u130
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
u132:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bpl u131
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u133:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        bvc u132
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
u134:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        bvc u133
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
u135:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bmi u134
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
u136:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        beq u135
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
u137:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        bmi u136
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u138:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        bpl u137
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
u139:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        bcc u138
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
u140:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        bne u139
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
u141:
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
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcs u140
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u142:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        bcc u141
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
u143:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bne u142
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
u144:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bpl u143
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
u145:
        sta $0400
        inx
        inx
        inx
        lda #7
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bcc u144
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
u146:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bmi u145
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
u147:
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bpl u146
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
u148:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        inx
        bmi u147
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u149:
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        bcs u148
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
u150:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcs u149
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
u151:
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        beq u150
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
u152:
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bvs u151
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
u153:
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcc u152
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u154:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc u153
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
u155:
        sta $0400
        inx
        inx
        lda #7
        inx
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        beq u154
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
u156:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        bvc u155
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
u157:
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bpl u156
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
u158:
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        beq u157
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
u159:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bcc u158
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u160:
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bpl u159
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
u161:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bpl u160
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
u162:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        beq u161
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
u163:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bmi u162
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u164:
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi u163
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
u165:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        bvc u164
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u166:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        bvc u165
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u167:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bvs u166
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
u168:
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        beq u167
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u169:
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bvs u168
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
u170:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcs u169
        inx
        inx
        inx
        inx
        sta $0400
        lda #7
        inx
        lda #7
u171:
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        bvc u170
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u172:
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        bvc u171
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u173:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        bpl u172
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u174:
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        beq u173
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u175:
        lda #7
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bne u174
        sta $0400
        inx
        lda #7
        lda #7
        inx
        sta $0400
u176:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        bcs u175
        inx
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
u177:
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bcc u176
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
u178:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bvs u177
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
u179:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bne u178
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
u180:
        inx
        inx
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bvc u179
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
u181:
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        bvc u180
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
u182:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        bcs u181
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
u183:
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bpl u182
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
u184:
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        lda #7
        inx
        bne u183
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
u185:
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        beq u184
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
u186:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        bcs u185
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        inx
        inx
u187:
        sta $0400
        sta $0400
        sta $0400
        lda #7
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
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bvs u186
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
u188:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi u187
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u189:
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bne u188
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u190:
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        bcc u189
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
u191:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvs u190
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u192:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        bmi u191
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u193:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bcs u192
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
u194:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        beq u193
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
u195:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        beq u194
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u196:
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        bvs u195
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u197:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        beq u196
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u198:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        bne u197
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        inx
u199:
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        bmi u198
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
u200:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcc u199
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
u201:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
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
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs u200
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u202:
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        bcs u201
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
u203:
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        bmi u202
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u204:
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        bmi u203
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
u205:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl u204
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        sta $0400
u206:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        beq u205
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u207:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl u206
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u208:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        bpl u207
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
u209:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq u208
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
u210:
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        beq u209
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
u211:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        beq u210
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
u212:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi u211
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
u213:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        bvs u212
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u214:
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc u213
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
u215:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcc u214
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
u216:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        bmi u215
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
u217:
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvs u216
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
u218:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs u217
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
u219:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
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
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bcs u218
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        lda #7
u220:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        bpl u219
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
u221:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        bne u220
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u222:
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        bpl u221
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
u223:
        sta $0400
        sta $0400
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
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        bvs u222
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
u224:
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        bvs u223
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
u225:
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        inx
        bne u224
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u226:
        sta $0400
        inx
        inx
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        beq u225
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
u227:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bvc u226
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
u228:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        beq u227
        lda #7
        sta $0400
        lda #7
        inx
        inx
        lda #7
        inx
u229:
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bpl u228
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
u230:
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bmi u229
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        lda #7
u231:
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs u230
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        lda #7
u232:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        bcc u231
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u233:
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvs u232
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        lda #7
u234:
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        bpl u233
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
u235:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        bpl u234
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
u236:
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcs u235
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u237:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcs u236
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u238:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcc u237
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
u239:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        bmi u238
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u240:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bcs u239
        sta $0400
        sta $0400
        sta $0400
        sta $0400
u241:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcc u240
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u242:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bvc u241
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
u243:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        inx
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        beq u242
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
u244:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        bmi u243
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
u245:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bvc u244
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
u246:
        sta $0400
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bcs u245
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
u247:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        bpl u246
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
u248:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs u247
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
u249:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        bvc u248
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
u250:
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcs u249
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
u251:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bmi u250
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        inx
u252:
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bcc u251
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
u253:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bpl u252
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
u254:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        bmi u253
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
u255:
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        beq u254
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
u256:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq u255
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
u257:
        sta $0400
        inx
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        bcc u256
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
u258:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bne u257
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        lda #7
u259:
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvc u258
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        bpl u259
