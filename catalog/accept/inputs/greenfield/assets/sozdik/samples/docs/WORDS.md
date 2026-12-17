# Turning old word lists into honest ones

`sozdik words OLD --out NEW` copies a word list and replaces each `~` line by what it stood for: all plain roots of the
dictionary that become the same letters once ө ү ң are written о у н, one per line, in alphabetical order. It says so on the
screen, in the order of the list:

    ~озгочо -> өзгөчө
    ~кокочу -> ?

A `~` line that fits no root of the dictionary is kept as a comment, `# ~кокочу`, so that a person can look at it. All other
lines go over unchanged. The old list itself is not touched.
