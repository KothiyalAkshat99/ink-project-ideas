# Key logs

`saltmarsh play ... --record FILE` keeps a run that started from a map:

    saltmarsh-log 1
    rules 2
    map papanui
    seed 5
    keys jjjjnn..ddddd
    keys uukk
    end 21                      how many keys

Only keys that were a turn are in it, 60 to a line. `rules` is the number on the first line of a save of that time: 1 is the marsh of CREATURES.md, 2 is
Hana's. Under rules 1 the key `e` is still a turn and takes one tuangi out of the basket (a run from that time is full of them); nobody goes
hungry any more. A run under rules 1 has the fifty only for the basket, not for the day.

`saltmarsh replay LOG [--trace N] [--screen FILE]` plays it again and prints the census at the end. With `--trace N`, every N keys and
after the last one also

    key 200 turn 200 marsh 9f3a5c0011223344

`marsh` is FNV-1a, 64 bits (start cbf29ce484222325, times 100000001b3 after each byte xored in), 16 hex digits, over these lines, each with its
line end: `turn T`, `player X Y cold C basket B home H`, then every animal by number as `c 17 33 10 22`: its letter, number, column, line, food.

Two people whose lines differ know from which key on.
