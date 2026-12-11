# stet (ranked-editorial-revision-restoration-lab) — asset set

Nnamdi's `manuscript/` folder: a critical edition of Ralph Waldo Emerson's *Essays* in Pandoc Markdown. The text is
public domain: *Essays: First Series* (Project Gutenberg #2944) and *Essays: Second Series* (#2945), fetched once on
2026-12-11 and kept unchanged in `gen/source/` (Project Gutenberg header and licence intact there). The samples use
the essay text only, without the Project Gutenberg name or licence, as the PG licence permits for public-domain text.
Chapters 1–12 are the First Series essays, 13 *The Poet*, 14 *Experience* (90,885 words). Mottoes are dropped.

`gen/make_all.py` (stdlib only, seed 1841) builds the editorial rounds so every edit is known:
- r1 (volume editor's draft): the clean text with seeded slips (straight quotes, `--` for em dashes, typos from a
  fixed list, a dropped comma before and/but/for/which).
- r2 (copy-edit): the clean text.
- Chapter 4 (*Spiritual Laws*): apparatus references added to ¶12 and ¶15 (hyphen ranges in r1, en dashes in r2);
  planted ¶3 (typo + comma + quotes), ¶5 (typo + comma), ¶7, ¶9 (typo, and moved after ¶10 in r2), ¶12; r3 (the
  volume editor's reply) re-drops the ¶5 comma and adds a sentence to ¶20.
- Chapter 9 (*The Over-Soul*): Headnote / Text / Notes sections; one definition appears in the Headnote and the first
  Note; the copy editor curled the quotes in the Notes copy only.
The press, persona and apparatus are invented. Truth is the sha256 of each expected output under the rules in
`notes/stet_rules.md`.

- Regenerate (from this folder): `python3 -I gen/make_all.py` (2 s).
- Placement: `samples/manuscript/` → `manuscript/` next to the project. `check_inputs/` is check-only, never staged.

## Files

| File(s) | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `manuscript/ch04/r1.md`, `r2.md`, `r3.md` | s1– three rounds of chapter 4 | Emerson via PG #2944 + generated rounds | public domain (text); own work (edits) | 0.13 MB | make_all.py |
| `manuscript/notes/stet_rules.md`, `house_style.md` | s2– counting rules, house style | written | own work | 2 KB | make_all.py |
| `manuscript/notes/ch04_author_note.txt` | s5 stet request | written | own work | <1 KB | make_all.py |
| `manuscript/ch09/r1.md`, `r2.md` | s7 sections with a repeated definition | Emerson via PG #2944 + written apparatus | public domain / own work | 0.09 MB | make_all.py |
| `manuscript/ch01`–`ch14/r1.md`, `r2.md` | s9 whole book | Emerson via PG #2944, #2945 | public domain | 1.2 MB total | make_all.py |
| `gen/source/pg2944.txt` (sha256 5d9d28c12da8bd9aaf3043e9a2d08fbd46116efd5a3736490a393599aef6d278), `gen/source/pg2945.txt` (sha256 2e7eb7281ade2ab623b9e4a790f79ed8e8b25dc1d95d31f9eda4f7a7dc471e6e) | generator input | https://www.gutenberg.org/cache/epub/2944/pg2944.txt, .../2945/pg2945.txt, fetched 2026-12-11 | public domain in the US; PG licence header kept | 0.8 MB | fetched once |
| `check_inputs/ch04_r2_crlf/r1.md`, `r2.md` | s1 hunt: round 2 saved with BOM + CRLF | generated | own work | 0.09 MB | make_all.py |
| `truth/truth.json`, `truth/checks.json` | expected output hashes and counts | generated | own work | 2 KB | make_all.py |

Samples contain no answers (the notes state conventions and requests only).
