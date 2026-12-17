# The wall map

The convention in Hilo wants a world on the wall: 8192 cells wide. The program does it by making one gigantic map, and my laptop with 4 GB went down.

`atoll atlas SEED --box X,Y,W,H --scale N --out FILE`: every N x N cells become one. W and H are multiples of N.

    atoll atlas
    seed 7
    box -4096 -2048 8192 4096
    scale 16
    [high]      the highest height in the block
    [land]      how many land cells are in it
    [flow]      the largest flow in it

Each part as in a map file, H/N lines with W/N numbers.

The numbers are exactly those that come out when the cells of `atoll map` are taken together. The program must not need more than **150 MB** for 8192 x 4096 cells, and it should not matter how large the world is, only how large the atlas.

## Where people live

`--places yes`: one more part `[places]`, how many living places there are in the block.
