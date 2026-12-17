# The old way: in turns

One folder is one estate. `estate.txt`:

    title: The flat in Sololaki
    people: Nino, Giorgi, Luka
    things:
      piano | salon | Piano, black, out of tune
      khati | salon | ხატი, grandmother's
      samovar | kitchen | Samovar, brass

`people` in the order that was drawn. A thing: short name, room, description. `wishes/nino.txt` (small letters): one line per thing, short name and points: `piano 180`. Everybody has 1000 points and gives them as they like, whole numbers. A thing that is not named has 0.

In this file I assume that everything is written properly. Wrong sums, unknown things: a message with the file, exit 1.

## `fairshare turns FOLDER`

One after the other in the order of `people`, again and again, each takes of what is left the thing they gave most points; the same points: the one that comes first in the list. Also things with 0 points: everything must go.

    The flat in Sololaki: 14 things, 3 people

    1 Nino: piano (180)
    2 Giorgi: samovar (210)
    ...

    Nino has 412 of 1000: piano, lamp, books
    Giorgi has 530 of 1000: samovar, carpet
    Luka has 498 of 1000: khati

Shares in the order of taking. Nobody got anything: `Luka has 0 of 1000: nothing`.

## The will

`will: khati Nino` in `estate.txt` (one line per thing, as many as there are): already given, before everything. It is in no turn and in no share, and the points somebody gave it count for nothing (they still belong to the 1000, so the share can be small). After the title line: `by will: khati to Nino`.

## `fairshare look FOLDER`

What everybody thinks of every share, for the split in `split.txt` (`Nino: piano, lamp`, one line per person, things in any order; `Luka: nothing`). In a table without lines:

    Nino: own 412, Giorgi 455, Luka 133
    Giorgi: own 530, Nino 300, Luka 170

Own first, the others in the order of `people`. A thing that is missing, or there twice, or given by will: exit 1 with its name.
