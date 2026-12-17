# What the console can do

The sound thread gets called 250 times a second: give me the next 128 samples. It has no `malloc` and not much time. `foley play` has to work like that, so that the same C files can go into the game.
(If there is no `play` yet: SCRIPT lines are `MS PATCH SEED PRIORITY GAIN`, see docs/variation/play.txt.)

1. **64 voices.** One sound of the script is one voice, with all its layers, from its start to its last sample. The output is as play.txt says.
2. **Stealing.** Is a sound to start and all 64 are busy, the one that started first has to go (of two that started at the same ms, the one further up in the script). It does not stop dead: it fades to nothing within 4 ms
   (128 samples) while the new one already begins. A stolen sound that has not yet played a sample needs no fade.
3. **Nothing is allocated while it plays.** Load everything first, then no `malloc`, `calloc`, `realloc` until the end. A script of ten minutes has not one allocation more than one of two seconds, also for reading the script and writing the WAV.
   I count with my own `malloc` in front of libc, so link dynamically, as always.
4. **Counted work.** Work is one sample of one layer calculated. In no block of 128 may it be more than 65536 (64 voices + 64 that fade, 4 layers, 128 samples). Calculating a whole sound when it starts is not allowed for that reason.
5. Memory stays below 24 MB for any length of script.

`--stats` prints one line on stderr at the end: `stats: voices=V stolen=S dropped=D work=W`: the most voices at once (without fading ones), sounds stolen, sounds that were not played, the most work in one block.
