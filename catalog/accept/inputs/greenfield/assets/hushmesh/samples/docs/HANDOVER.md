# The page for the hospital

When the helicopter comes there is one minute and one sheet of paper. `hushmesh sheet naseem/ --to rescue --from "2027-02-01 12:00" --at T`, plain text, 64 characters wide at most, for a small printer:

    RESCUE  2027-02-01 12:00 to 2027-02-01 18:40
    in it: gul, naseem, zarmina

    HELP (open)
    14:02 naseem: gully east of the hut, 1 broken leg
          @ 30.2871,67.3010

    STILL NEEDED
    blankets (nobody yet)
    rope to the east gully (zarmina goes)

    WHERE
    naseem  30.2871,67.3010  14:10

    SINCE THEN
    14:20 zarmina: at the hut
    ...

- Only messages with a time from `--from` up to `--at`, in the order of the story. `(old key)`, `(fixed)` and so on are left out, the fixed text counts.
- HELP: calls that nobody calmed, newest first. STILL NEEDED: needs where nobody goes first, then the others. WHERE: the newest place of each. WHERE only of people in the group now. SINCE THEN: all other messages that are text: say, calm, and help calls that are over. A place always stands in the next line, as above. A part with nothing in it is left out, with its title. Another day than that of `--from`: date and time, `02-02 00:10`.
- Lines longer than 64 characters go on in the next line, six spaces in, broken at a space; a word longer than a line is cut. A character is a character, not a byte.
- The sheet says nothing about who has not answered.
