# Things in front of things

    solid 0,0, 20,0, 20,14, 0,14

draws the outline like `close`, and it is not transparent: it hides what was drawn **before** it and lies under it. What comes later lies on top of it.

A pen cannot paint white, so hidden lines must not be drawn at all. I have thrown away enough sheets to know what I want:

- First every point is rounded to a thousandth of a millimetre, as it will be in the file. From then on everything is exact. There is no "nearly" any more.
- Hidden is what lies strictly inside the solid. What runs along its edge is not hidden. Two houses wall to wall keep their wall.
- A stroke is cut exactly at the edge, to a thousandth. A stroke that nothing hides stays one stroke, in one piece, with its corners.
- A piece that is left over and is shorter than 0.05 mm is a crumb. The pen makes a dot out of it. Crumbs are not drawn.
- The shape of a solid may have corners that go in. It does not cross itself.
- Lines of every pen are hidden by solids of every pen.

## Ink twice

Wall to wall means the wall is drawn by both houses, and the paper gets wet there. With `--once` no place gets ink of the same pen twice: what an
earlier stroke already draws, a later one leaves out. Only straight pieces that lie exactly on the same line count.
