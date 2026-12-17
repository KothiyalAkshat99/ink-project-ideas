# Two hands

    carry 3

on a line of its own in the story: you can hold three things at most. `take` with three in your hands: `Your hands are full.` A `do` after which you
would hold more than three, and more than before, does not happen: `Your hands are full.` What is `held` at the beginning always fits.

# For the testers

`undo` takes back the last command that changed something: `Taken back: take coin.` and then the place again. Again and again, back to the beginning;
then `Nothing to take back.` What `look` and `things` answer changes nothing. What has been read stays read.

    text once "It smells of rain and diesel."

is shown only the first time you see the place in this game (`look` in between counts as seeing it).

`--keep FILE` writes every command given so far, one per line. A kept file is a script: `play STORY --script FILE` and go on.
