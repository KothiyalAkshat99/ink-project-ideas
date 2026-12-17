# The figure

`signscore figure FILE NAME --at MS --out F.svg` draws the person at that moment, as you see them when you stand in front: the right hand is on the left side of the picture.

SVG, 300 wide, 260 high, only `<line x1 y1 x2 y2>` and `<circle cx cy r>` for the person, with black strokes. A point (x, y, z) of the body is at (150 − 3x, 150 − 3y) in the picture. One decimal is enough; half a unit more or less I do not see.

* Head: circle, middle (0,32), radius 10 cm. Back: line (0,20)–(0,−28). Shoulders: line (−18,14)–(18,14).
* Arms: shoulder to elbow 28 cm, elbow to wrist 26 cm. The shoulder joints are (±18, 14, 0). The wrist is 8 cm behind the middle of the palm, against the fingers (a direction is always taken with length 1). The elbow hangs as low as the
  arm allows; if shoulder and wrist are exactly one above the other, it goes back (−z).
* Hand: line from the wrist to the middle of the palm. Then five fingers. With F the fingers' direction, P the palm's, and Q = F × P for the right hand, P × F for the left (the thumb's side): index, middle, ring, little begin at palm + 3F + (2.4, 0.8, −0.8, −2.4)·Q and
  end at their beginning + 6·(9−n)/9·F + 4·n/9·P, n from data/hands.txt. The thumb begins at palm + 3Q and ends at that + 5·(9−n)/9·Q + 3·n/9·P.
* A hand that does nothing rests: `5/b/c@vi(12,-5,5)` on the right, with −12 on the left.

Between two postures the palm goes straight and evenly; hand and directions change when it arrives. After the end: the last posture. If the shoulder is more than 54 cm from the wrist, or less than 12: `NAME at 250: the right arm cannot reach`,
exit code 1, no file.
