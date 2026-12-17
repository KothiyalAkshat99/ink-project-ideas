# diff, in words

For Halima, for the review, for me in four weeks. Every line has to be true, and nothing that matters may be missing.

`kimerge diff OLD NEW`, boards. No difference that counts: `no changes`, exit 0. Differences: exit 0 too. Compared like in docs/MERGE.md: by id, nets by name.

Order of the lines: nets, then parts in the order of `show` (by the new reference; parts that are gone by their old one), then tracks, then the rest. In a part the order is the one below.

## Nets

    net N$1 is now VIN
    net TX2 is new
    net RX2 is gone

- renamed as in docs/MERGE.md; by the old name. Then new ones by name, then gone ones by name. After a rename the pads and tracks of it have no line: nothing happened to them.

## Parts

    everything moved 10 mm right, 2.5 mm down
    R12 is new: 10k, R_0805_2012Metric, front, at 120,80
    R7 is gone
    R5 is now called R15
    R5: value 10k -> 12k
    R5: footprint R_0805_2012Metric -> R_0603_1608Metric
    R5: moved to the back
    R5: moved 2.54 mm right, 1 mm up
    R5: turned 90 degrees left
    R5 pad 2: net VIN -> GND
    R5: 3 other changes

- `everything moved` is the first line of all, when every footprint that is in both has moved by the same amount, not zero, and there are at least two. Then no part has a line for moving, and tracks, zones and drawings that moved by just as much have none either.
- y goes down in KiCad. `right`/`left` first, then `down`/`up`; what is 0 is left out. Short numbers, up to four decimals.
- `turned`: the shorter way, 180 is `turned 180 degrees`. KiCad counts against the clock, so from 0 to 90 is 90 `left`. **The angle of each pad and each text in the file contains the part's own.** Turning a part changes all of them, and that is one change, not nine.
- To the back: KiCad mirrors. Layers F.x of pads, texts and lines become B.x, texts get `(justify mirror)`, and the y of everything inside changes its sign. That is all the same one change. Rotation is compared as it stands in the two `at`s.
- A new reference: `is now called`, the other lines with the new name.
- `R5 pad 2: net`: no net is `nothing`. Pads in the order of the file.
- `other changes`: how many other parts (docs/MERGE.md: pad / size, fp_text / at, property, ...) are different, when all the above is taken away. Never left out. `1 other change`. Positions inside a part count relative to the part.

## Tracks

Per net, by the new name, one line:

    VIN: 3 tracks and 1 via new, 2 tracks gone
    VIN: 4 tracks now 0.5 mm, were 0.25
    VIN: 2 tracks changed
    GND: zone changed

- New and gone by id; say only what there is: `1 track`, `2 tracks`, `1 via`, `2 vias`; tracks (segments and arcs) before vias, new before gone.
- Tracks in both where only the width is different, by new width, then old width, smallest first.
- Every other difference of tracks: `2 tracks changed`, of vias `1 via changed`. Zones: `zone new`, `zone gone`, `zone changed`, for each zone.
- A thing that came to another net is `changed`, under the new one.

## The rest

`drawing: 2 new, 1 gone, 3 changed` for every other thing with an id. `title: rev 3 -> 4` for each line of the title block that is different, in the order title, date, rev, company; no text is `nothing`. `settings: 2 changes` for everything else without an id that differs, counted like the parts in docs/MERGE.md. `general`, `generator` and `version` do not count.
