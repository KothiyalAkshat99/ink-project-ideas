How posts land here (Ines)

Fusion 360 posts go to posts/ as <job>-<rev>_<part>_op<N>.nc. Haas post (NGC) for M03/M05, Fanuc post for the
Doosan (M08). Programs the setters changed at the control come back by USB into posts/edited_at_control/.
Every program says G20 or G21 near the top. Line numbers in reports: count lines in the file (the % line is
line 1), and give the N number too when the block has one - the setters search for N, I search for lines.
