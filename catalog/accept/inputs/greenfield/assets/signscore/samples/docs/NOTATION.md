# How I write a sign

Video is for looking. I want to write. One sign, few signs on the paper, anybody can type it. My names are Spanish, short.

    CASA
      D  B/a/i@es(12,8,0) >300 @es(12,-5,0) =100

A file has many signs. Empty lines and everything after `#` mean nothing. The **name** begins in column 1: capital letters (also Ñ Á É Í Ó Ú Ü), digits, hyphens. Lines of a sign are indented.
`D` is *derecha*, the right hand of the one who signs.

## A posture: hand / fingers / palm @ place

* **Hand**: a name from data/hands.txt.
* **Fingers**: where the stretched fingers point. **Palm**: where the palm looks. Directions are letters: `a` up (arriba), `b` down (abajo), `d` right, `i` left (the signer's own), `f` forward, `c` to the body (cuerpo).
  Two or three together are between them: `af`. Opposite ones (`ab`, `di`, `fc`) or the same one twice are a mistake. Palm and fingers must stand at a right angle: as numbers, with d=(1,0,0), a=(0,1,0), f=(0,0,1) and the opposites
  negative, letters added up, the product is 0.
* **Place**: a name from data/body.txt, and perhaps how far from it in whole cm: (right, up, forward). It is the middle of the palm.

What does not change may be left out after the first posture: `>300 5` only opens the hand, `>300 //c` only turns the palm, `>300 @pe` goes to pe itself, without the old distance. The first posture has everything.

## Time

`>300` goes to the next posture in 300 ms. `=100` stays 100 ms. Both are whole numbers from 1 to 5000. Blanks between steps, none inside.

## read

`signscore read FILE NAME` prints the postures with their times, one per line, columns separated by tabs: time, `D`, hand, fingers, palm, place as `x,y,z` in cm on the body of data/body.txt.

    0	D	B	a	i	12,8,30
    300	D	B	a	i	12,-5,30
    400	D	B	a	i	12,-5,30

A line for the beginning, for every posture that is reached and for the end of every `=`. Letters of a direction as they were written. Without NAME: all signs, before each one its name on a line of its own.

## Mistakes

`FILE:LINE:COLUMN: what is wrong` on the error stream, one per sign, the first; LINE and COLUMN from 1, where the wrong thing begins (the letter group of a direction, the name of a hand or place, a step). For a right angle that is not right: the palm, or the fingers if there no palm is written.
A missing part of the first posture: the posture. Signs with a mistake are not printed, the others are; exit code 1. A name that does not exist: exit code 2. `data/` is looked for in the folder where signscore is started.
