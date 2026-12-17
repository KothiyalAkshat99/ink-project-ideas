# Drawing the family

`kinweave up FAMILY MENTION`: the person, then father and mother, then theirs, two spaces deeper each time:

    Savitri Ramsamy (PL-1936-118/1)
      father: Soobramanien Ramsamy (PL-1893-077/1)
        father: Veerapen Ramsamy (PL-1866-031/1)
          father: not known
          mother: not known
        mother: not known
      mother: Anjalay Pillay (PL-1936-118/3)
        father: not known
        mother: not known

When the papers name different fathers each gets a line, in the order of the papers: the second and later ones start `father or:`.
Somebody who already stands on the line of descent above is written once more with ` (above)` and not followed.

`kinweave down FAMILY MENTION`: the person, then the children two spaces deeper, in order of ID, and theirs. A child is anybody whose father or
mother this person is. ` (above)` works the same way.

## kin

`kinweave kin FAMILY A B` says in words what B is to A, and through whom:

    Jean-Claude Appadoo (RE-2024-001/1) is the second cousin once removed of Savitri Ramsamy (PL-1936-118/1)
    through Moutou Appadoo (PL-1891-214/3)

Count the steps up from A and from B to the nearest person above both (fewest steps together, then fewest from A, then first ID).

| steps from A, from B | B is the |
|---|---|
| 1, 0 / 2, 0 / 3, 0 | father or mother / grandfather or grandmother / great-grandfather or great-grandmother, one more `great-` per step |
| 0, 1 / 0, 2 / 0, 3 | son or daughter / grandson or granddaughter / great-grandson or great-granddaughter, and so on |
| 1, 1 | brother or sister (I do not count halves) |
| 2, 1 / 3, 1 | uncle or aunt / great-uncle or great-aunt, and so on |
| 1, 2 / 1, 3 | nephew or niece / great-nephew or great-niece, and so on |
| m, n, both 2 or more | cousin: `first cousin` when the smaller is 2, `second` when it is 3, `third`, `fourth`, `fifth`, `sixth`; then, by the difference, nothing, ` once removed`, ` twice removed`, ` 3 times removed` |

If the papers do not say man or woman: `parent`, `grandparent`, `child`, `grandchild`, `sibling`, `uncle or aunt`, `nephew or niece`.
Straight lines have no `through` line. Nobody above both, but one is named as the other's spouse: `X is the husband of Y` (`wife`, `spouse`).
Otherwise `no link known`. The same person twice: `the same person`.
