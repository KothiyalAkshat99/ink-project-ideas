# study

`recallrun study --now TIME --new 5 --keys FILE`. I sit, it asks. With `--keys` it takes keys from a file and prints plain text. Each line: seconds that pass, then the key: `6 space`.

    -- 1 of 2: pulse
    What do you feel when you feel a pulse?
    > The wall of an artery stretching with each heartbeat.
    good, next 2026-03-04T23:41:07+06:30

* The list is what `due` prints at the beginning.
* `space` turns the card over. Then `1` again, `2` hard, `3` good, `4` easy. `q` stops, at any time. Other keys, and keys at the wrong moment, do nothing, but their seconds pass.
* The review is written at the moment of the answer, not at the end. Power goes, only this card is lost. Seconds in the log: from the question to `space`.
* `again`: the card comes once more at the end of the list, as often as needed, ten minutes or not. It counts as one more: `-- 3 of 3: pulse`.
* An empty line after each card. At the end, or after `q`, or when the keys are over: `2 cards, 1 min 12 s, 1 again`. Cards: how many different ones I answered. Again: how many answers were `again`.
* Nothing to do: only `nothing to do`.
