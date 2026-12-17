; SURF - keep the board on the wave. left/right, the wave turns when it wants to.
; score at 0x0410, lives at 0x0412, board x at 0x0400, wave x at 0x0402, its way at 0x0404
        set r0, 30
        stw r0, [r6+board]
        stw r0, [r6+wave]
        set r0, 1
        stw r0, [r6+way]
        set r0, 3
        stw r0, [r6+lives]
loop:   call keys
        call sea
        call judge
        call draw
        wait
        ldw r0, [r6+lives]
        jne r0, r6, loop
        halt

keys:   ldb r1, [r6+0xEF00]
        ldw r0, [r6+board]
        mov r2, r1
        andi r2, 4
        jeq r2, r6, k1
        jeq r0, r6, k1
        subi r0, 1
k1:     andi r1, 8
        jeq r1, r6, k2
        set r2, 60
        jge r0, r2, k2
        addi r0, 1
k2:     stw r0, [r6+board]
        ret

sea:    rnd r0
        modi r0, 23
        jne r0, r6, s1
        ldw r0, [r6+way]        ; 1 or -1
        xori r0, 0xFFFF
        addi r0, 1
        stw r0, [r6+way]
s1:     ldw r0, [r6+wave]
        ldw r1, [r6+way]
        add r0, r1
        set r2, 60
        jlt r0, r2, s2          ; also after 0 - 1, that is 65535
        sub r0, r1
        xori r1, 0xFFFF
        addi r1, 1
        stw r1, [r6+way]
s2:     stw r0, [r6+wave]
        ret

judge:  ldw r0, [r6+board]
        ldw r1, [r6+wave]
        jge r0, r1, j1
        push r0
        mov r0, r1
        pop r1
j1:     sub r0, r1              ; how far from the wave
        set r1, 6
        jge r0, r1, fall
        ldw r1, [r6+score]
        addi r1, 1
        stw r1, [r6+score]
        ret
fall:   ldw r1, [r6+lives]
        subi r1, 1
        stw r1, [r6+lives]
        ldw r1, [r6+wave]       ; back onto it
        stw r1, [r6+board]
        ret

draw:   set r0, 0xE000
        set r1, 1
        fill r0, r1, 3072
        ldw r0, [r6+wave]
        set r1, 14
        set r2, 20
d1:     mov r3, r2
        shli r3, 6
        add r3, r0
        stb r1, [r3+0xE000]
        stb r1, [r3+0xE003]
        addi r2, 1
        set r3, 30
        jlt r2, r3, d1
        ldw r0, [r6+board]
        set r1, 10
        stb r1, [r0+0xE640]
        stb r1, [r0+0xE641]
        stb r1, [r0+0xE642]
        ret
        .org 0x0400
board:  .space 2
wave:   .space 2
way:    .space 2
        .org 0x0410
score:  .space 2
lives:  .space 2
