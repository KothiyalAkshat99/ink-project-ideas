# over the internet

everybody has the whole race on their own machine. what goes through the net is keys, nothing else. the problem: Rafa's keys come late, or not at all. waiting feels like mud. so nobody waits:

- in frame 47 my machine plays tick 47. my own keys are there. for the others i have what has arrived; where nothing has, i guess: **they press what they pressed in the last tick i know of** (nothing, if i know nothing yet).
- later the real keys arrive. if the guess was wrong, i go back to before the first wrong tick and play from there again, quickly, with what i know now. you see a small jump. in the end everybody has had the same race.

`driftcart net TRACK --keys a.keys,b.keys,c.keys --seed 7 --link FILE [--ticks N]` does this for all players in one program: every player has their own world and may only use what has arrived. the link file is what the net did (Bia wrote it down with a script, one evening in three flats):

    # frame to from newest
    58 1 3 47

in frame 58 player 1 gets a packet from player 3 in which are all keys of 3 up to tick 47. they come in the order of the file, late ones may arrive after newer ones, some are lost and stand nowhere.

frame f of a player: first the packets of this frame; then repair the past, if something was wrong; then tick f. N frames (as many as the longest key file, if it is not said), then everything that is missing arrives and is repaired. who has no keys left presses nothing.

at the end, for every player, `player 1` and their state (FIXED.md). all the same, and the same as `race` with these keys for N ticks. (a race over the net does not end early: N is N, also when everybody has finished.)

## what one sees

`--trace 30` prints in every 30th frame, after tick f, what each player sees: `frame 30 player 1 | X Y A | X Y A | X Y A`, the position and angle of every kart **in their world**.

## what is said

`--events`: the events of the race, after the states. each one once, in order, and only those that really happened; not what somebody saw for three frames and then it was not true.

## a bad net on order

`driftcart badnet --players 3 --frames 1800 --delay 7 --jitter 3 --loss 20 --seed 4 --out FILE` makes a link file: in every frame everybody sends a packet to everybody else; 20 of 100 are lost; the others take 7 to 10 frames. same seed, same file. what would arrive after the last frame is left out.
