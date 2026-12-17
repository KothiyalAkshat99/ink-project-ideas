; my first one: a dot that the arrows move, with a tail that fades
        .org 0x0100
start:  set r0, 32              ; x
        set r1, 24              ; y
frame:  ldb r2, [r6+0xEF00]     ; r6 stays 0, that is my way to say "address"
        mov r3, r2
        andi r3, 4
        jeq r3, r6, noleft
        subi r0, 1
noleft: mov r3, r2
        andi r3, 8
        jeq r3, r6, noright
        addi r0, 1
noright: mov r3, r2
        andi r3, 1
        jeq r3, r6, noup
        subi r1, 1
noup:   mov r3, r2
        andi r3, 2
        jeq r3, r6, nodown
        addi r1, 1
nodown: modi r0, 64
        modi r1, 48
        mov r4, r1
        shli r4, 6
        add r4, r0
        set r5, 7
        stb r5, [r4+0xE000]
        wait
        jmp frame
