# The next word

The first row becomes six guesses. If the right word is there, it is two hits, however long it is.

`speakboard learn TALK --model FILE` learns from her talk, `speakboard guess FILE --ask QUESTIONS` answers. TALK here is days: a line `2026-03-02`, then the sentences of that day in their order, then an empty line.

QUESTIONS has one question per line: the sentences she has said today so far, separated by ` / `, then ` | `, the words of this sentence so far, then ` | `, the letters of the word she has begun (nothing, if she has not begun):

    good morning / can i have juice | can i have | p

The answer is one line with up to six words, separated by tabs, all different, all beginning with those letters, best first. Nothing to offer: an empty line.

**How good?** For every word of talk the program has not learnt from: count the letters she still has to hit until the word is among the six (none, if it is there at once; all of them, if it never is). Over two weeks that must be clearly less than

1. with the six most frequent words that begin with those letters,
2. with the six words that came most often after the word before (then those of 1.).

Clearly: at most 85 letters where the better one needs 100. What I know about her: she says things in pairs of words that make a third one certain, and what she wants in the morning she still wants at noon.
