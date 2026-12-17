# Two hands and a face

Half of a sign is not in the right hand. So a sign can have three lines, like music, in any order, each at most once, at least one hand:

    PREGUNTA
      D  1/a/i@oj(4,-2,12) ( >150 @oj(4,-6,14) >150 @oj(4,-2,12) )*2 =100
      I  5/a/f@mano(-20,-10,0) =200 >200 @mano(-16,-8,0)
      C  ceja:+[0-500] boca:o[100-] cabeza:si[200-400]

* `I` is *izquierda*. Directions and distances are still the signer's real right and left; places with a star change sides by themselves.
* `I  =D` is the mirror of the right hand, whatever it does: x changes its sign, `d` and `i` change places. `=D+200`: the same, 200 ms later; until then it holds the first posture. Nothing else stands on that line. `D  =I` is for left-handed people.
* `( … )*3` does what is inside three times (2 to 20). The inside begins with a step. No brackets in brackets.
* `>300^a5`: the way there is a bow, 5 cm (1 to 30) to that direction in the middle.
* `@mano` is the palm of the other hand *at the moment when this posture is reached* (at the beginning: at 0). If the other hand is on its way then, it is on the straight line between its postures, evenly, bows not counted. If the other hand also says `@mano` anywhere, or is a mirror, that is a mistake at the
  second line's first `mano` (or at the `=`).
* The sign lasts as long as its longest hand. The other hand holds its last posture.

## The face

`what:how[from-to]` in ms, `[from-]` is until the end. `ceja` (brows) `+ -`; `ojos` (eyes) `+ -`; `boca` (mouth) `a o m s`; `cabeza` (head) `si no + -`; `mirada` (look) a direction. The same part twice at the same time is a mistake (at the second one), so is an end behind the end of the
sign (at the number), or an end that is not after its beginning (at the number). One may end where the next begins.

## read

As before, with all lines. Sorted by time; at the same time `D`, `I`, then `C`. A bow stands behind the posture it leads to in one more column: `^a5`. Places with `@mano` are worked out, with one decimal if needed. A mirrored hand is printed like any other, with the same letters in the order in which they were written.
The face:

    0	C	ceja:+	on
    500	C	ceja:+	off

At the same time first what ends, then what begins, in the order of the list above. `[from-]` ends at the end of the sign.

If `D` or `I` is missing it is not printed, it rests.
