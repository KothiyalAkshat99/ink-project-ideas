# --mem and --stats

`train --mem 16M` (or K, or plain bytes): what layers put out, and the slopes on the way back, together never take more
than this at any moment. All numbers are 32-bit floats. The weights, the data and the program itself are not counted.

`--stats` on `train` ends with one line on stderr:

    stats: peak_layer_bytes=10453376 layer_runs=1576

`layer_runs`: how often a layer was worked out, one row through one layer = 1. Eight rows through 66 layers once is 528.
