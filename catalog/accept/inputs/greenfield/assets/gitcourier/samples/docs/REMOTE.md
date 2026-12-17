# The stick as a remote

Those who know git should not have to learn anything new.

    git clone courier::/media/usb lessons
    git remote add stick courier::/media/usb
    git fetch stick
    git push stick main

git looks for a program `git-remote-courier` for this; it lies next to `gitcourier` and is as good as the same program.

## Fetching

What git sees on the stick: the branches of every letter, with the school in front: `refs/heads/manono/main`, `refs/heads/salelologa/main`; tags as `refs/tags/term-1` (several schools have one: the one of the first school in the alphabet). `HEAD` is the `main` of the first school in the alphabet that has one.

`git ls-remote`, `git fetch`, `git clone` work with it, also for a single branch. An empty stick is an empty repository. A fetch is only git: it does not count as `read`, and `read` afterwards does what it always does.

## Pushing

`git push stick main` writes a letter of our school: what our last letter on this stick had, with the new `main`. Without a letter of ours there: only what was pushed.

- `refs/heads/main` and `refs/heads/OURS/main` are the same on the stick. Pushing to the name of another school: `that belongs to manono`, as git shows it, and nothing is written.
- Number, older letters and all the rest as with `send`.
- When the new one does not contain the old one, git says `[rejected]` (`non-fast-forward`), unless it is forced.
- `git push stick :reading` takes a branch out of our letter.
- Several at once make one letter.

## By name

`gitcourier stick NAME PATH` in a repository: adds the remote NAME with `courier::PATH`, so that `git fetch NAME` puts the branches of manono to `refs/remotes/manono/`, where `read` puts them too. It says `NAME is courier::PATH`. NAME is there already: the path is changed. After that `gitcourier send NAME`, `read NAME`, `look NAME` know the name; a folder with that name next to us counts first.
