# On the chip

    sproutnet chip MODEL --calib FILE.csv --out DIR

writes three files. FILE is only used to see how large the numbers between the layers get.

The chip has no floats and no divide. A multiplication goes through a routine of ours and costs as much as 40 additions.

## The arithmetic

- What comes in and what goes from layer to layer is one unsigned byte per number (the input as it is in the CSV).
- A weight is one signed byte, rounded exactly as in docs/SMALL.md. `b` is a 32-bit whole number in the same units as
  weight x byte.
- sum = b + all weight x byte, 32 bits.
- Between layers: next byte = (sum x m + 2^(s-1)) >> s, below 0 is 0, above 255 is 255. `m` (16384 to 32767) and `s` are
  one pair per layer, chosen so that the largest number FILE produces there is about 255. This is relu and scaling in one.
- The last layer's sums are the scores. The highest wins, the first of equals.
- pool is the largest byte. No multiplication.
- A zero byte coming in costs no multiplication.

## `sprout_net.h` and `sprout_net.c` (C11, compiles with the board file and nothing else)

    #define SPROUT_INPUT 120          numbers in a row
    #define SPROUT_LABELS 6
    #define SPROUT_RAM_BYTES 480      what `ram` must hold; not more than the ram line of docs/FITS.md

    uint8_t sprout_guess(const uint8_t *in, uint8_t *ram, int32_t *score);    /* returns the number of the label */

    /* the board gives these two, in its own assembly */
    int16_t sprout_mul(int8_t weight, uint8_t value);
    uint8_t sprout_scale(int32_t sum, uint16_t m, uint8_t s);                 /* the line above, with the clamping */

Only these two multiply numbers of the net. No floats, no 64-bit numbers, no malloc, no variables outside `ram` except
on the stack (a few bytes; the stack is 120 bytes deep). Tables are `const`.

## `sprout_net.txt`, the same numbers to read

    sproutnet-chip 1
    layer 12 27 3 scale 21034 17     outputs per step, weights per output, numbers per step of what comes in; m and s
    -3 17 127 ... b 1520             one line per output
    pool 4
    layer 6 12 12 scores             the last layer has no m and s
    ...
    end

A `dense` is a layer whose weights reach over everything that comes in; its third number is the numbers per step of what
comes in, as for `conv`.
