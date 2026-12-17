# Never twice the same step

    vary freq 6           # up to 6 percent higher or lower, both freq and glide by the same part; 0 to 50
    vary gain 20          # up to 20 percent of the gain louder or softer, never above 100; 0 to 50
    vary release 15       # up to 15 percent longer or shorter; 0 to 50
    vary start 12         # 0 to 12 ms later; 0 to 1000

in a layer, each at most once. What comes out is decided by `--seed N` (0 to 4294967295, default 0):

1. Same patch, same seed: the same bytes. On my machine and the tester's, today and next year, alone or with forty others in one command, in any order.
2. Other seed: other values for everything that varies, and other noise. A patch without `vary` and without noise sounds the same with every seed.
3. All values in the range come up about equally often, also the ends. Seeds one after another (1, 2, 3) must not be neighbours in sound.
4. Every layer and every strike has its own noise. `vary` is thrown once for a layer, not for every strike.
5. If I add a layer at the end of a patch, the layers before it sound exactly as they did with that seed.

`foley render A.foley B.foley ... --out-dir DIR --seed N` writes DIR/A.wav, DIR/B.wav.
