# Other shapes

Lakshmi's kolams are not boxes. "1 to 7 and back": one dot, above and below it three, five, seven in the middle. She writes it as rows:

    --pulli "1 3 5 7 5 3 1"

Every row is centred under the one above it. So that the dots stand under each other, neighbouring rows differ by an even number; if not, `kolamgrid` says which row and stops, exit 2.
The longest row begins in column 1.

`make --pulli "1 3 5 3 1" --seed 4` instead of the size; above the picture `pulli: 1 3 5 3 1` instead of `size:`. In `list` it stands where the size would.
Everything else works as with a box: a place is only where two dots stand next to each other, `check`, `play`, `steps`, `draw`, `sheet`.

A dot without any neighbour is refused: the line around it could never be joined.
