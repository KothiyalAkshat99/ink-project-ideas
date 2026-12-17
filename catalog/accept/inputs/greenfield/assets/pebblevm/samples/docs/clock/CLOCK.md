# 8000 cycles

Every instruction costs, and a frame has 8000 cycles, on every computer.

| cycles | |
|---|---|
| 1 | everything that is not in this table, also numbers that do nothing |
| 2 | ldb, ldw, stb, stw, push, pop, jmp |
| 2 | jeq, jne, jlt, jge, and 1 more if it jumps |
| 4 | mul, muli, call, ret |
| 12 | div, divi, mod, modi |
| 4 + one for every 8 bytes begun | fill |

1. A frame ends with `wait` (it costs 1), or when its cycles are used up: if after an instruction 8000 or more are used, the frame is over, and the program goes on in the next frame where it was. Such a frame is **late**.
2. What an instruction took beyond 8000 the next frame has less. A `fill` of everything may eat several frames: then each of these ends at once, late, until the debt is paid, and the keys are written for each.
3. If `wait` is the instruction that uses the 8000th cycle or goes beyond, the frame is not late. Cycles left over at `wait` are lost.
4. `halt` costs 1 and does not end the frame. A fault costs nothing.

`--stats` prints, after the run (after `--state`, if both are there):

    cycles 961200        all that was calculated, without those lost at wait
    late 3               late frames
    busiest 7612 at 88   the most cycles used in one frame that was not late, and the first frame with it (0 at 0 if there is none)

Cycles a frame takes over as debt count as used in it, and in `cycles` only once.
