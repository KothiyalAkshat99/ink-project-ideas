# Nobody reads what she says

The log goes: `--log`, and `week` with it. Both are refused, with the words `docs/FORGET.md`. `run` without `--log` is as it was, `--keep` too.

`speakboard forget FOLDER --model FILE` learns one last time from the day files in FOLDER and then deletes them. Only files named like a day; if the folder is empty then, it goes too. It prints `14 days learnt and gone`. If FILE is there already, what it knows stays and the days are added. If the power goes while it does this: no day is gone
that is not in the model, and starting it again counts no day twice.

What a model may know, from now on, also one that `learn` makes: how often, never what exactly.

* A word is only in the file if she said it on **three different days** at least. Two or three words in a row, the same.
* No sentences, no dates, no times of day. (The *number* of days is fine.)
* `guess` still answers, and over two weeks that nobody has learnt from she hits at most 60 letters where she needs 100 with the first simple way in docs/GUESS.md (which may have learnt from everything). Forgetting costs
  something, that is fine.

Models from before: `guess` can use them, as they are. `forget` and `learn` write the new kind.
