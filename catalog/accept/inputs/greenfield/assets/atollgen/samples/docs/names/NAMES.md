# The names

Uncle Kimo sat with us on Friday. He teaches ʻōlelo Hawaiʻi at the school. He listened to me reading out the names the program makes from syllables and became very quiet. They sound like our language and they are not. One of them was something one does not say to one's grandmother. "You would not do this with Latin," he said.

So: **no names from syllables any more.** The players wrote names for the nine peoples in their own invented way, files `names/1.txt` to `names/9.txt`, one name in a line, `#` is a comment.

- A place has a name out of the list of the people that **founded** it. `--names DIR` for another folder, `names` without it.
- On one island no name twice. If a list is at its end, a word before a name from the list: `Little X`, `Far X`.
- The same place always has the same name, whatever box is asked, as long as the lists stay as they are.
- Names the players gave (`found`, `rename`) stay.

## What I have said already

My notes of two years have the old names in them. `atoll oldnames SEED --box X,Y,W,H` prints for every place in the files of that box what it was called before:

    old,place,x,y,name
    Kalumo,p17,140,96,Saltgate

It is for me. No other command shows an old name.
