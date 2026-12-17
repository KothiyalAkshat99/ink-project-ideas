; the large screen: a slope, copied down, and numbers with a sign
        .console 2
        set r0, 0xD000
        set r1, 95
a:      mov r2, r1
        divi r2, 6
        mov r3, r0
        add r3, r1
        stb r2, [r3]
        subi r1, 1
        set r4, -1
        jls r4, r1, a
        set r1, 63
b:      mov r3, r0
        addi r3, 97
        copy r3, r0, 95
        addi r0, 96
        subi r1, 1
        jne r1, r6, b
        set r3, 0xD000
        set r4, 0xD001
        copy r4, r3, 300        ; over itself
        set r5, 0x8000
        divi r5, 0
        set r0, 77
        mod r0, r6
        push r5
        wait
        halt
