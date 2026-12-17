# How I write a theka down

One text file, UTF-8, one thing per line. `#` starts a comment. A line that begins with a blank goes on from the
line above it.

    taal teental 4+4+4+4 marks X 2 0 3
    tempo 96
    kit ../kits/practice.kit
    play dha dhin dhin dha | dha dhin dhin dha | dha tin tin na | na dhin dhin dha

- `taal NAME VIBHAGS marks ...`: 4+4+4+4 is four vibhags, 16 matras. One full round is a **cycle**; its first matra is
  **sam**. X is sam, 0 is khali (the empty wave), the numbers are claps.
- `tempo` is matras per minute. It can be 96 or 137.5.
- `kit` names the sounds. The path counts from the folder of the file that names it.
- `play` is the theka. Each bol takes one matra, `-` is a matra of rest. `[ ]` squeezes what is inside into one matra,
  evenly: `[dha ge]` is two bols in one matra, `[ti ra ki ta]` four, and a rest inside counts like a bol.
- `|` is a vibhag bar. It makes no sound and takes no time; it is there so that I see where I am. A bar that does not
  stand where a vibhag begins is a mistake in the file.
- `play` starts on the first sam and goes round for ever. How many cycles we hear is said on the command line. If the
  line is shorter or longer than a cycle it simply goes round in its own length.

## The sound

A kit says what each bol is made of.

    bol na
      partial 523 0.50 140
      noise 0.10 12
    bol ge
      glide 150 92 0.70 420
    bol dha = ge + na

- `partial FREQ LEVEL MS`: a sine that starts at zero with the stroke, as loud as LEVEL (1 is full scale), falling evenly
  in dB so that after MS it is a thousandth (60 dB down). After MS it is over.
- `glide FROM TO LEVEL MS`: the same, but the pitch slides. The bayan does this under the palm; how it slides is up to your ear.
- `noise LEVEL MS`: the touch of the skin, the same fall. Which noise is up to your ear, but the same every time.
- `bol dha = ge + na` is two hands together.

Everything that sounds is added up. I set levels by ear, so nothing turns the whole thing up or down behind my back; what goes
over full scale is cut flat. WAV, 48000 a second, 16 bit, one channel. The file begins exactly on sam of the first cycle
asked for and ends exactly where the last one ends, so that I can loop it.

## The list of strokes

When something sounds wrong I want to read it. `tala strokes FILE --cycles N` prints

    cycle,matra,bol,layer,level,sample
    1,1,dha,play,1.00,0
    1,11+1/2,ki,play,1.00,315000

one line per stroke, rests not shown. Cycles and matras count from 1. The matra is exact: a whole number, or a whole number plus a
fraction in lowest terms. `sample` is the moment of the stroke in samples from sam of cycle 1, rounded to the nearest
(a half goes up). `level` has two decimals, halves go up. Lines are in order of time; what falls together is in the order of the file.
`dha` is one line, though two hands play it.
