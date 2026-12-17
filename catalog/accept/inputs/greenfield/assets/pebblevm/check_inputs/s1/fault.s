set r0, 9
 set r1, 0xE005
 stb r0, [r1]
wait
here: mod r0, r6
 set r0, 1
 halt
