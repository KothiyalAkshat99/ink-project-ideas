# The exam in June

The exam is written here in Apia, in the branch `exam-june`. It has to be at all schools before the day, the ferry sees to that, and nobody may read it before. Sticks lie on tables. Sticks get lost. On the day at half past seven I say the password over the radio.

## Sealing

`gitcourier seal exam-june --password FILE` (its first line): from now on this branch leaves the house only sealed.

- In a letter there is no `ref` with `refs/heads/exam-june`, and not one object that belongs only to it. Instead `ref ... refs/sealed/exam-june`: a blob in the pack. In it is everything that is needed to get the branch back, encrypted with AES-256-GCM, the key from the password with PBKDF2 (SHA-256, 600,000 rounds) and fresh random salt. Go has all of this. Nobody here writes a cipher.
- Others pass it on as it is. `send` counts it apart: `apia 9: 2 branches, 1 sealed` (after tags).
- New commits on the branch: the next `send` needs the new version sealed. If the branch is further than what was sealed: `exam-june has changed, seal it again`, and no letter.
- It says `exam-june is sealed`.

`gitcourier unseal exam-june --password FILE` at a school: then there is `refs/remotes/apia/exam-june`, as if it had come in an open letter, and it says `exam-june of apia is open`. Wrong password, or somebody has changed one byte: `exam-june does not open`, exit 1, nothing has changed. None there: `nothing sealed with that name`.

What is open here goes on being passed on sealed.

## One for each

In April the password was on the board in the staff room of one school, and nobody said which. `seal exam-june --for FILE`: lines `manono PASSWORD`, one per school, the rest of the line is the password. Every school opens with its own; one that is not in the file can not. The exam is in the letter once, not six times: only the key is there for each. Our own school can always open.

## After the day

`gitcourier publish exam-june`, in Apia: the branch goes as it is from now on, the sealed one is not in our letters any more, and goes away at the others when they read. It says `exam-june is open for all`.
