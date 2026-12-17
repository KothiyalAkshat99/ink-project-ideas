# 7. No more allowances

`allow` switches nothing off any more. Nobody in my house is cut off by a number.

Old house files keep their `room` and `allow` lines and they still say something: at the end of `day` the line `kitchen used 1310 Wh, 410 more than 900` or `kitchen used 610 Wh, of 900`. Information. That is all.

`can` and `when` do not know allowances any more either.

## What to do instead

`sunhoard tips HOUSE DAY`: for each load with `can wait` behind it in the house file (`load iron 1100 W rank 5 can wait`), every stretch of the day in which it was on is tried at every earlier or later start, whole ten minutes, and the one that leaves the house with the fewest dark minutes, then the fewest shed minutes (counted per rank), then the most in the battery at 24:00, then the earliest start, is named, if it is better than now in one of the first two: `iron at 19:30 for 40 minutes: better at 11:00`. One line per stretch in order of time, each tried alone. Nothing better: `nothing to move`.
