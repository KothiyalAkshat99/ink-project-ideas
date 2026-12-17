# What came with the stick

Losa in Manono teaches, she does not read `git log`. `gitcourier news`, in the repository: a screen of 72 columns and 20 lines. With `--keys FILE` the keys come from a file, one name per line (`down up enter back t quit`, or `type TEXT`, for typing, the text exactly as it stands there), and at the end the last screen goes to stdout, without blanks at the ends of lines. An unknown key does nothing.

## The list

All commits of other schools' branches that we have not written ourselves (that is: not by our `user.email`), without those with two parents, newest first (committer date, then id). Line 1 `News` and, right, ending in column 72, how many are new: `3 new`. Line 2 empty. Lines 3 to 18 the list, 16 at most:

    > * manono      Losa Ah Kuoi        Reading 3: the flying fox
        salelologa  Ioane Tuilagi       Sums with breadfruit

Two characters `> ` where we are, two characters `* ` if it is new, the school in 12 (the first one in the alphabet that has it), author in 20, then the first line of the message; each cut where its column ends, name columns one character before, so that there is a blank. Line 20 the keys: `enter read   t thank   quit`. Nothing at all: line 3 `Nothing yet. The ferry comes.`

`down` and `up` stop at the ends. The list moves when we would leave it, by one.

`enter` shows the commit: line 1 its first line, line 2 school and author `manono, Losa Ah Kuoi`, line 4 and on its files, by name, `+` new, `-` gone, `~` changed: `~ lessons/bats.md  +4 -1` (lines; nothing behind the name for a picture). `back` goes back. What was shown like this is not new any more, the next day either. Line 20 here: `enter read   t thank   back   quit`. Three blanks between two keys, and the line is like this from the first day, also when a key does nothing yet.

## Reading a file

In the commit `down` and `up` choose a file (`> ` in front of the line, two blanks for the others), `enter` shows the file as it was in this commit: line 1 its name, lines 3 to 18 its text, long lines broken at 72 characters, `down` and `up` by one line while there is more. A picture: `A picture, 2418 bytes.` (anything with a zero byte). A file that is gone: `Gone.` Line 20: `back   quit`.

## Thanks

`t` in the list or in the commit, then one types a line and `enter` (`back` forgets it, and one is where one was). While typing: line 1 `Thanks for: ` and the first line of the commit, line 3 `> ` and what has been typed, line 20 `enter send   back forget`. An empty line is not sent. It goes into our next letter, behind our refs, and other schools pass it on with our news:

    thanks 4b825dc642cb6eb9a060e54bf8d69288fbee4904 Our children laughed. Malo!

In the list a commit that has been thanked for has a `+` instead of the blank behind `*` or its blank: `*+` or ` +`. In the commit, below the files and an empty line, one line per thanks, schools in order: `salelologa: Our children laughed. Malo!`. For this our own commits are in the list as well, when somebody has said thanks for them; they are new until we have looked at them.
