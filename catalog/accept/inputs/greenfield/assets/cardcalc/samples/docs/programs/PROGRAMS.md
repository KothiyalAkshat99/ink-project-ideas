# Programs

(Manual, pages 22 to 40.)

Program memory has 100 steps, 000 to 099. A key is one step, also with its number: `STO 05`, `LBL A`. Digits are one step each.

A program in a file, NAME.prog:

    # fare for a jeepney: 13 for the first 4 km, 1.80 for each after
    000 LBL A
    001 4
    002 -
    ...

Steps are numbered one by one from 000. `#` begins a remark.

`kidlat keys "7.5 A" --prog FARE.prog` loads it before the first key.

New keys:

- `LBL n`: a place, n is 0 to 9 or A to E. Does nothing.
- `A` `B` `C` `D` `E` on the keyboard: look for that label from step 000 on and run from there. In a program they do not exist.
- `GTO n`: goes on at LBL n. The machine looks for it **from where it is, downwards**, and at the end goes on at 000; the first one it finds counts. So one label may be there twice. On the keyboard: goes there and does not run.
- `RS`: in a program it stops. On the keyboard it goes on from where the machine stands.
- `RTN`: stops too, and the machine stands at step 000 afterwards. On the keyboard: to step 000.
- After step 099, and after the last step of the program, it stops and stands at 000. (What is not used is empty and stops the machine.)
- `X=0?` `X<0?` `X=Y?` `X<Y?`: if it is so, go on with the next step; if not, skip it.
- `DSZ`: takes 1 from register 00. If it is zero then, skip the next step.
- `PRX` `PRS` `PRG` `ADV`: for the printer. I have none yet; without it they end a number, like other keys, and do nothing else.
- No such label: `ERROR 2`. An error stops the program, and the machine stands at that step.

Numbers: a number in a program is typed digit by digit, as by hand. `RS` is the one key that does not end it; every other key that is not part of a number does, `LBL` and `GTO` and the questions too.

A program that is wrong (steps not one by one, a key that does not exist, no number where there must be one, more than 100 steps): exit 2 and FILE:LINE: on stderr, for every line that is wrong and not only the first.
After a million steps without a stop: exit 4, `still running at step 017`.
