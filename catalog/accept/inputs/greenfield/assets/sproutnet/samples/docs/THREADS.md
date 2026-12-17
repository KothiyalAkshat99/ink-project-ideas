# --threads

`train --threads N`: the rows of a step are shared between N threads. The model file does not depend on N, not by one
bit, and N is not written in the recipe because it does not matter.

`--stats` shows at the end of its line how many rows each thread did: `thread_rows=2,3,1,2`.
