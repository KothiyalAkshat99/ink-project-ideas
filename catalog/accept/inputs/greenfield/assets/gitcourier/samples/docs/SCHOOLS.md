# Many schools, many sticks

There are four sticks and six schools, and nobody plans who meets whom. The red one was in Manono before it was in Apia, the blue one the other way round. At the end of term every school has the same lessons, or it was all for nothing.

## Passing on

Who reads a letter passes it on. Behind our own refs, before `end`, a letter has for each other school whose letter we have read:

    news manono 7 2026-03-02 14:05
    ref 4b825dc642cb6eb9a060e54bf8d69288fbee4904 refs/heads/main

with number and time as they were in the letter of manono, and its refs; schools in the order of the alphabet. The pack has what these need, too.

`read` takes for each school the highest number, wherever it stands, in its own letter or in the news of another one. The line is the same (`manono 7: 4 new commits`). What stands somewhere about our own school is not read. Only the number is remembered: when the computer in Safotu died, the new one had to go on counting where the old one was.

## Joining

`gitcourier join` takes our `main` and the `main` of all others and makes one of them. `gitcourier join reading` the same for another branch; schools without it do not count.

Everybody who has the same news gets the same commit, **with the same id**, or the six schools join each other's joins until Christmas. So:

1. Heads that are contained in another one drop out. Two schools with the same head are one, under the name that is first in the alphabet.
2. One is left: our branch goes there.
3. Else by the names of the schools, ours among them: the first two become a commit, this one and the third the next, and so on. Parents in this order. Author and committer `gitcourier <gitcourier@stick>`, both dates the later committer date of the two parents, in `+0000`, message `join main`.

Files are joined as git does it, with three versions; two who have never had a common commit (the old computer of Falealupo) are joined all the same. Our files on the disk go along when the branch is checked out; if something there is not committed and in the way, nothing is done: `main has changes that are not committed`.

It says `joined manono, safotu`: the schools whose head we did not have in ours before; or `nothing to join`. Two changed the same lines: `can not join main: lessons/a.md`, exit 1, and nothing has changed.

## Both stay

Nobody at a school solves a conflict. When two have changed the same place in a file, both versions stay, whole: the file has the one of the side that comes first in the order above, and next to it lies the other one, with the name of its school before the ending: `lessons/bats.md` and `lessons/bats.safotu.md`; without an ending `README.safotu`. (A commit made by joining has the name of its first school.) If that name is taken by another text: `bats.safotu.2.md`, then 3. One has changed and one has deleted: the changed one stays. `join` then says under its line, by name: `two versions: lessons/bats.md`. Never a file with `<<<<<<<` in it.

## A visit

`gitcourier visit STICK`: read, join `main`, send. All one has to know in Apolima. It says what the three say. A school without any `main` gets it like `open` does.

I also want to see who was there. `visit` writes a line into `courier/visits.txt` on the stick: `2026-03-02 14:05 manono Losa Ah Kuoi` (the name is `git config user.name`), and each letter has a line `by Losa Ah Kuoi` after `written`, news too, behind their first line. `look` shows behind the branches ` (Losa Ah Kuoi)`, and below an empty line and the last ten visits as they are in the file.
