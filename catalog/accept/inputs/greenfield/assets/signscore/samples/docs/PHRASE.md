# Sentences stand in space

In a story I put the grandmother left and the dog right, and from then on I only point there.

`signscore phrase SIGNS FILE` reads a story and prints it like `read`, all signs one after the other with 300 ms between them, as one long score. SIGNS is the dictionary. A story has one sentence per line, the signs with blanks between:

    ABUELA:1 PERRO:2 MIRAR(1,2) 2 CASA

* Places in space: `1` is (−25,0,35), `2` (25,0,35), `3` (0,10,45), `4` (0,−15,30), where the palm of a pointing hand is.
* `ABUELA:1` signs ABUELA there: everything is moved sideways by 0.6 times the x of the place, forward by 0, up by 0; only postures whose place is `es`; a hand at `mano` follows by itself. From now on 1 is the grandmother. Giving a place a second time changes it.
* `MIRAR(1,2)`: the sign goes from 1 to 2. The **first** posture of the right hand gets the place of 1, the **last** that of 2, all between keep their own. If the right hand has only one posture that is a mistake. In all its postures the fingers point where the whole movement goes, rounded to the nearest of the 26 directions
  (letters in the order a b d i f c; the one with the largest cosine; if equal, the one with fewer letters), and the palm: keep it if the angle is right, otherwise the first of `b i ai ad` that is. The other hand stays.
* `2` alone points: `1/f/b` at that place, `=300`, nothing else. The right hand.
* A place that nobody has been given: `FILE:LINE:COLUMN: nobody is at 3`. A sign that SIGNS does not have: `FILE:LINE:COLUMN: no sign PERO`. All of them, in order (a place is reported where its number stands), then exit code 1 and no score.

Between sentences it is 600 ms instead of 300. During the pause nothing is printed.
