# More than beeps

New lines in a layer, all may be left out:

    wave noise            # every sample another random value over the full range, all pitches equally loud; freq does not matter
    grain 8               # 1 to 64, noise only: each random value stays for 8 samples; rough, like an old machine
    low 900               # Hz: what is above gets softer, 6 dB an octave or a little more; what is far below stays
    high 300              # Hz: what is below gets softer in the same way
    glide 110 80          # from freq to 110 Hz in 80 ms, in a straight line, counted from the beginning of the attack; then it stays there
    repeat 3 120          # three strikes, a new one every 120 ms, each with its attack, hold and release and its own noise

With `repeat N MS` a layer is start + (N-1) x MS + attack + hold + release long. MS shorter than one strike is an error. N from 1 to 50, MS from 1 to 5000.
A filter begins at rest with every strike.

Noise is made by rule: the same patch gives the same file every time.

The man with the noodle cart in our alley knocks two pieces of bamboo: high, low, high high low. If I can make him with this, we are there.
