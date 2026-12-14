# Show files, format 1

Jonas, January 2026. A show file is plain UTF-8 text, one statement per line. The engine reads it; the edit console
writes it back (EDITING.md, later). Everything here is what the old Python prototype understood, minus its bugs.

## Lines

```
cuelite show 1                                   first line, always
title "Foyer"
universe U1 net 0 subnet 0 uni 0                 Art-Net address parts, see ARTNET.md
type PAR4 dim r g b                              channel names in DMX order, one slot each
fixture F01 PAR4 U1 1                            name, type, universe, DMX start address (1-512)
group FRONT F01 F02 F03                          an ordered list of fixtures
cue 1 "Doors" fade 0                             cue number, label, fade time in seconds
  F01 dim 255 r 200                              a level entry: fixture, channel/level pairs
  @FRONT dim 128 b 40                            the same for every fixture of a group
```

- Blank lines and lines whose first non-blank character is `#` are comments. There are no comments at the end of
  a line.
- Names (universes, types, fixtures, groups) are letters, digits, `_` and `-`. Labels and the title are in double
  quotes and contain no double quote.
- Levels are whole numbers 0-255.
- Cue numbers and fade times are a number with at most one decimal (`4.5`, `2.5`, `10`).
- A fixture occupies one slot per channel from its start address; it must fit in 512 slots. Fixtures may share
  slots only if you really mean it (the engine does not check).
- Indented lines belong to the cue above them. A level entry for a group needs every fixture of the group to have
  each channel named.
- Universes, types, fixtures and groups come before the first cue and are used only after they are defined.

## What a cue means

A cue is a complete look: every patched channel not set by the cue's entries is 0. Entries apply in file order,
so a later entry for the same fixture and channel wins (`@FRONT dim 128` then `F01 dim 255` gives F01 255).
Cues are played in the order of their numbers, whatever order the file lists them in.

## Errors

A show with a mistake is refused as a whole: `error: FILE:LINE: what is wrong` on stderr, exit status 2. The line
is the line of the statement that is wrong, counted from 1 (for an unknown fixture in a cue, the entry's line).

## Canonical form

When the engine writes a show (from the edit console, later the upgrade), it writes this form and nothing else:

1. `cuelite show 1`, then `title "..."`.
2. `universe` lines, `type` lines, `fixture` lines, `group` lines, each in the order they were defined.
3. Cues sorted by number: `cue N "label" fade F`, then the cue's level entries in their order, then its effect
   lines (EFFECTS.md) in their order, each indented by two spaces.
4. Numbers without trailing zeros (`fade 3`, `fade 2.5`, `cue 4.5`); in an entry, the channel/level pairs in the
   order of the fixture type's channels (for a group: its first fixture's type); one space between words.
5. No comments, no blank lines, LF line ends, a newline after the last line.

Every show in shows/ is already in canonical form, so reading and writing one without changes gives the same bytes.
