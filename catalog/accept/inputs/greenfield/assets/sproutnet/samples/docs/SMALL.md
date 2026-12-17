# The small model

    sproutnet shrink MODEL --out SMALL

Every weight becomes one signed byte, layer by layer:

- scale = (largest weight of the layer, without its sign) / 127, as a double. A layer of only zeros has scale 1.
- byte = weight / scale, rounded to the nearest whole number, halves away from zero
- the b numbers stay floats

The file is the model file with `sproutnet-small 1` on top, a line `scale 0x1.9p-7` under each layer that has weights, and
bytes where the weights were. Labels and recipe come along unchanged.

When it is used, a weight is byte x scale. `eval` and `info` take a small model like any other.
