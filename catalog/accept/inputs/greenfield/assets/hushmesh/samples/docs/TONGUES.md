# Words people can read

Abdul Wali reads Urdu. His mother reads nothing and knows the pictures. The English words are in the code in forty places.

`HOME/words.txt`, if it is there, or `--words FILE` (wins): one line per phrase, `key = text`. The keys and what the program says without a file:

    help = HELP
    missing = (something before this is missing)
    fixed = (fixed)
    oldkey = (old key)
    removed = you were removed
    needs = needs
    goes = goes for
    goes-now = goes
    nobody = nobody yet
    too = too
    took = took {n} new
    refused = refused {n}
    hidden = {n} messages of {who} after the removal are not shown

`{n}`, `{who}` stand where the language wants them, or are left out. Keys that are not in the file stay English. An unknown key or a line without ` = `: `words.txt:4: ...`, exit 1, before anything is done.
Without a file every letter is as before. Names, times, numbers and messages themselves are never touched.
