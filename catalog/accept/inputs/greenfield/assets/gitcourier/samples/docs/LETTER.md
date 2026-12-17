# A letter

A stick is a folder. What belongs to us is in `courier/` on it; everything else on the stick (music, photos, homework) is not ours and stays as it is.

One school writes one letter: a file `courier/SCHOOL.NUMBER.letter`, for example `courier/manono.7.letter`.

    courier letter 1
    from manono
    number 7
    written 2026-03-02 14:05
    ref 4b825dc642cb6eb9a060e54bf8d69288fbee4904 refs/heads/main
    ref 9d5ab1c7e0a4f0c2b9a1c3f6a2a7a9b1d3e5f701 refs/heads/reading
    end

Each line ends with a line feed. Behind the line `end` comes a git pack to the end of the file, with everything the refs need. Refs in the order of their names. A reader skips lines whose first word it does not know: there will be more of them one day.

## Writing

`gitcourier send STICK`, inside a repository: one letter with all branches.

- The name of the school: `git config courier.school manono`. Small letters, digits and `-`, a letter first. Not set: `who are you? git config courier.school NAME`.
- Number: one more than the highest of this school that this repository has written or seen, beginning with 1.
- `written` is the clock, or the variable `COURIER_NOW` (`2026-03-02 14:05`) when it is set. **Nothing is ever decided by it.** In Apolima the clock says 2001 after each power cut. Only numbers count.
- When the letter is there, older letters of this school on this stick go away. Letters of others stay.
- It says `manono 7: 2 branches`.

## Reading

`gitcourier read STICK`: the letters of the other schools, schools in the order of the alphabet, of each the one with the highest number.

- The branches of manono are then here as `refs/remotes/manono/main` and so on. A branch that is not in the new letter any more goes away here too. My own branches and files are not touched.
- `manono 7: 4 new commits` (commits that no branch here had before), or `manono 7: nothing new` when that number, or a higher one, has been read already. `no letters` when there is none of another school.

Mistakes: one line on stderr, exit 1. `no stick at /media/usb` when the folder is not there.

## Tags

They go along: `ref ... refs/tags/term-1`, and `send` says `manono 7: 2 branches, 1 tags`, the second part only if there are any. When reading, a tag that is not here is made. If there is one with this name that is something else, the one here stays, and behind the line of the letter comes `tag term-1 is another one at manono`.

## Looking

`gitcourier look STICK`, also without a repository, schools in the order of the alphabet:

    manono          7  2026-03-02 14:05  main, reading
    salelologa     12  2026-03-01 07:40  main

Name in 12 characters, number to the right in 5, two blanks, written, two blanks, branches. An empty `courier/`, or none: `no letters`.

## A new school

`gitcourier open STICK FOLDER --as safotu`: makes the repository in FOLDER, for a school that has none: its name is set, all letters are read, and there is a branch `main` with its files: the `main` of the school that has the most commits in it, at the same number the first in the alphabet. It says what `read` says, then `main is the one of manono`. A FOLDER that is there already and not empty: `FOLDER is not empty`.
