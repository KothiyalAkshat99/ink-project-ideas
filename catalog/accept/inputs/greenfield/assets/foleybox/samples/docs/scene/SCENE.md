# A scene

    scene alley_night
    length 60000                                   # ms
    play rain_tin   every 1900 gain 40
    play noodle     every 9000 from 2500 vary 1500 priority 7
    play dog_far    every 4000 chance 20 gain 35
    play scooter    at 31000

`length` comes before the first `play`. After `play PATCH` either `at MS` or `every MS` (then MS `from`, again and again, as long as it is smaller than the length), and in any order, all optional: `from MS` (0), `chance PERCENT` (100), `vary MS` (0: up to so much later), `gain` (100), `priority` (5).

`foley scene FILE --seed N --script OUT.txt` writes the script for `play`: for each start a line `MS PATCH SEED PRIORITY GAIN`, the times not going down, nothing that would start at the length or later.
Chance and delay are thrown anew for each start, and each start gets another seed for its sound. The same scene and seed: the same script. Another seed: another night.

`foley scene FILE --seed N --patches DIR --out FILE.wav` (or `--bank`) plays that script right away. A mistake in the file: exit 2 and `FILE:LINE: ...`.
