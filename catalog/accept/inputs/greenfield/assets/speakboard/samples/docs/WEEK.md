# Ms. Guidry's week

Ms. Guidry is her speech therapist, Tuesdays and Fridays. She wants one page per week:

`speakboard week FOLDER --monday 2026-03-02`

    Week of 2026-03-02

    Mon  34 said  112 words   first 07:41  last 19:20
    Tue   0 said
    ...
    Sun   8 said   21 words   first 09:02  last 17:45

    Said 201 times, 743 words, 118 different, 3.7 words at a time.
    Longest: I don't want to go to the dentist because it hurts (11 words, Thu 16:20)
    New words: boudin dentist hurts
    Most: i 88, want 61, more 33, no 30, can 24

* Numbers right-aligned as above: said in 3, words in 4. A day with nothing (or no file) ends after `said`.
* A word: letters, digits and `'`, small letters and capitals are the same; everything else separates. Words at a time: one decimal, a half goes up; with nothing said, `0.0`.
* Longest: most words; the first one of them. Without anything said the line is missing.
* New words: those that are in no file of the folder with an earlier date than this Monday; alphabetical, all of them; `New words: none`.
* Most: the five most frequent, then alphabetical.
* Files that are not named like a day are left alone.
