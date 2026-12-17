# The model file

Plain text, so I can look at it and other tools can read it.

    sproutnet-model 1
    labels 5
    demalichcha             one label per line, in byte order
    ...
    input 32 x 1            steps x numbers per step ("input 32" in a net file means 32 x 1)
    layers 2
    dense 24 relu           the layer as in the net file
    0x1.8p-3 ... b 0x0p+0   one line per output: its weights, then b and the number that is added
    ...
    dense 5
    ...
    recipe 0                how many lines follow before end
    end

Weights are 32-bit floats written the way C's `%a` writes them (`float.fromhex` in Python reads them), one space between.

What the net computes, for anyone who wants to check it:

- the 0..255 numbers of a row are divided by 256 first
- dense: out = weights · everything that comes in + b; with `relu` a negative out becomes 0
- the label is the one with the highest last output; equal outputs: the first label
