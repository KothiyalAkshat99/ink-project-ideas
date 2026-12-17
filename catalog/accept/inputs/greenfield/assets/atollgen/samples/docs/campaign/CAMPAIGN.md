# At the table

Keolu and the others may see what they have seen. Last time I shared my screen for one second and they knew about the second island.

A campaign is a folder with one text file that I can read and repair with an editor, `campaign.txt`:

    seed 7
    visit 128 128 12
    visit 140 117 8

- `atoll campaign DIR --seed N` makes it. If there is one already: exit code 2, nothing changes.
- `atoll visit DIR X Y R` adds a line: they were at (X,Y) and saw everything not farther than R cells from there ((x-X)² + (y-Y)² not greater than R²).
- `atoll handout DIR --box X,Y,W,H --out FILE`: only rows of characters, no head, no seed, no numbers: `?` not seen, `~` sea, `=` river, `^` land from 600 m on, `.` other land.
- A line that nobody understands is an error with its number, exit code 2.

## How much

`atoll seen DIR` prints two lines, `cells 1230` and `land 811`: how many cells they have seen, each counted once, and how many of them are land.
