# Pares mínimos

For the class: two signs that differ in one single thing. Who sees the difference, can sign.

`signscore pairs FILE` compares the right hand, left hand and face of all signs. The five things are: **mano** (hand names), **dedos** (fingers), **palma** (palm), **lugar** (the places), **cara** (face). Two signs are a pair if everything is the same except one of them. Compared is what `read` prints: the same number of lines, the same times,
and column by column. Directions are the same if they mean the same (`af`, `fa`). Places are the same if they are at most 2 cm apart in x, y and z. Bows must be the same. For **cara** all `C` lines together are one thing. Two signs that are the same in everything are written with `igual`.

    BUENO	CLARO	mano
    LUNES	MARTES	lugar

Name, tab, name, tab, the thing; the two names of a pair by character codes, then the lines too.
