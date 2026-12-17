# Sound

The recordings are WAV, PCM, 16 bit, one channel; the rate is in the file. Time T in seconds is sample T × rate, rounded to the nearest (a half goes up).

`clip REF --out F.wav` writes the piece of the recording that belongs to the sentence, from the first time of `\au` up to but not including the second, with the same rate.
A sentence without `\au`, or one that ends after the recording: message, exit code 2, no file.

## The lesson

`lesson REF... --out F.wav` makes something to play in the minibus. For each sentence: the sentence, a silence as long as the sentence plus half a second, the sentence again, one second of silence.
Silence is samples of 0. A whole text (`lesson tavi`) takes the sentences that have a recording and leaves out the others. All recordings used must have the same rate.
