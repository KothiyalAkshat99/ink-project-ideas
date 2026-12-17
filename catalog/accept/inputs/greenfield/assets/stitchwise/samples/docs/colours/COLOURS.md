# Colours, as in an aguayo

A picture in letters, one letter a stitch, as many lines as the pattern has rows, seen from the right side with the lowest row at the bottom, like the chart:

    RRBRRBRR
    RBBBBBBR

Only letters. All lines equally wide. In the pattern the line `colours llamas.txt` (a file beside the pattern) knits the whole picture: each of its lines is one row, the lowest first, the width repeated until the needle is empty. It must come out; if it does not,
it is a mistake at the line `colours`, with the row, as `to end` says it.

Right side rows are plain knit and begin at the **right** end of the line of the picture. In flat pieces the wrong side rows are plain purl, begin at the left end, and the picture still looks as it was drawn.

`sw knit` writes the colour after the stitches, `k3:R k2:B`; stitches are neighbours in a group when stitch and colour are equal. The chart shows the letters of the colours in these rows instead of the symbols (and they are not in the list below it).

## Loose threads

Behind the piece the colour that is not used runs along. More than five stitches and a child's finger hangs in it. `sw floats FILE` lists them, `--max N` for another number than 5:

    row 12 after stitch 9: R floats over 7

In a row, between one stitch of a colour and the next of the same colour, with more than N of others between. "After stitch 9": the number, in the order of knitting, of the stitch before the gap. In the round the row closes: the gap from the last one of a colour to the first one counts as well.
Flat, it does not. Sorted by row, then by stitch. Nothing too long prints nothing.
