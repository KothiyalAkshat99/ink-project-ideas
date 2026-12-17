# The leaflet

Half of our knitters live in El Alto. When the road is blocked nobody can ask in the workshop, so the sheet that goes with the wool must say everything, in Spanish, and the shop in Utrecht wants the same in English.
`sw write FILE --lang es` or `--lang en`.

    Cast on 84 stitches.                                          Montar 84 puntos.
    Row 1 (right side): [knit 2, purl 2] 21 times. 84 stitches.   Vuelta 1 (derecho): [2 derecho, 2 revés] 21 veces. 84 puntos.
    Row 2 (wrong side): knit, purl 3. 4 stitches.                 Vuelta 2 (revés): derecho, 3 revés. 4 puntos.
    Bind off all stitches.                                        Cerrar todos los puntos.

- One line per row, in the order of the hands. The number at the end is what is on the needle after the row.
- The words come from the stitch file, `en` and `es`, with blanks for the `_`. How many: after the word in English, before it in Spanish; nothing for one. Commas between.
- `[ ... ] 21 times`, `[ ... ] 21 veces` for what repeats; brackets may stand in brackets. How much is put into brackets is up to the program, as long as the hands do the same.

## Reading it back

`sw read LEAFLET` takes such a sheet, either language, and prints the list of `sw knit` for it. `sw prove FILE LEAFLET` says `same` (exit code 0), or the first place where pattern and sheet differ, `differs at row 7` (exit code 1);
`differs at cast on` and `differs at bind off` can happen too. This is for sheets that somebody has touched by hand after printing. A wrong number of stitches at the end of a row is also a difference. With `--size` and `--sizes` as for `sw knit`.
