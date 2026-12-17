# Sealed

Giorgi saw Nino's list on the table and gave the samovar 600 points, because he knew she wanted it. I have seen it in better families.

`sealed: yes` in `estate.txt`. Then:

1. `fairshare seal FOLDER nino my-wishes.txt`: reads the file (FORMS.md), writes `FOLDER/sealed/nino.txt` and `my-wishes.txt.key` beside the wishes. The key stays with Nino. She can take both home.
2. When everybody has sealed: `fairshare open FOLDER nino my-wishes.txt.key`: checks it against the seal and puts it into `FOLDER/opened/nino.key`.
3. When everybody has opened, all other commands work, from these wishes.

The key file: first line `salt ` and 64 hex digits, fresh random bytes each time; then for all things in the order of the list `piano 180`, the points as understood (sum 1000), also 0.
The seal file: one line, 64 hex digits: HMAC-SHA-256, the key is the 32 bytes of the salt, the message is the text of the key file from its second line on (lines end with a line feed).

- **Nobody can peek.** Before the opening nothing in the folder says anything about what is in the wishes: not a file, not a size, not a message.
- **Nobody can change theirs later.** A seal stays. A second `seal` of the same person: exit 1. `open` with something that does not belong to the seal: exit 1, `nino: this is not what was sealed`. If somebody changes a file in `opened/` afterwards, every command says so with the name, exit 1.
- **Nobody opens first.** `open` while a seal is missing: exit 1, says whose.
- While something is missing, `turns`, `split`, `wishes` and the rest: exit 1, `not sealed yet: Luka` or `not opened yet: Giorgi, Luka`. `wishes/` is not looked at in such a folder. If a file lies there: `wishes/giorgi.txt is open on the table`, exit 1, for every command. Before anything else.

## `fairshare seals FOLDER`

    Nino: sealed, opened
    Giorgi: sealed
    Luka: nothing yet

## Somebody does not open

`closed: luka` in `estate.txt`, written by the family after the day that was agreed: Luka's wishes count as if he had written nothing (all the same), whatever he sealed. Nobody has to wait for him. In `seals`: `Luka: sealed, does not open`.
