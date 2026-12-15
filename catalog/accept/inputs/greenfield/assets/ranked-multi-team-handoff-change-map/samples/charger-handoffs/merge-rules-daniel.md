# How I want branch edits combined (Daniel, 13 Apr)

Two people edit the same handoff on branches all the time. git merges lines, and since someone's editor rewraps
paragraphs, git conflicts on things nobody actually changed. What I want instead:

- Compare each commitment field by field against the common ancestor of the two branches.
- A field only one side changed: take that side. Both sides made the same change: take it once.
- Both sides changed the same field differently: that is a conflict. Do NOT pick one, not even the newer one.
  Keep the ancestor value in the file and keep the conflict listed until someone resolves it.
- One side deleted a commitment that the other side edited: conflict as well.
- Scope text that only differs in line breaks/spaces is the same text.
- A commitment only one side added: add it.
