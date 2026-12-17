# Like this one

`foley match TARGET.wav --evals N --out FILE.foley [--seed N]`

I have a recording, it makes me a patch that comes close; then I go on by hand. The result is an ordinary patch (up to four layers, no `vary`), valid for `foley render`.
One eval is one sound calculated and compared with the target. Not more than N of them. At the end on stderr: `stats: evals=E distance=D`. Same target, N and seed: the same patch.

**Distance**, so that we speak of the same thing. Both sounds (32000 Hz, 16 bits, divided by 32768) are cut into frames of 1024 samples that begin every 512 samples, as long as a frame begins inside the longer sound; after the end there are zeros. No window function.
For each frame the squared magnitudes of its FFT (without any scaling) are added in eight bands, bins from-to: 1-3, 4-6, 7-12, 13-25, 26-50, 51-102, 103-204, 205-409. Each sum S becomes `10 * log10(S / 1024 + 0.000001)`.
The distance is the mean of the absolute differences over all frames and bands, in dB. 0 is the same sound.

What I tried: going through our own patches and taking the nearest, and throwing dice N times and keeping the best. It has to be clearly better than both, with 1500 evals, or it is of no use to me. (Once it may have bad luck: of five seeds I look at the middle one.)
