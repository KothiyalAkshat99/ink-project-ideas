# i18nmod assets: a Jakarta marketplace's monorepo slice, three more repos and the migration notes

`gen/build_all.py` (Python 3.10+, standard library only) builds everything:

- `python3 -I gen/build_all.py` (about 8 s) builds the 5,003-file slice `samples/repo/` with its locales, tsconfig
  and type stubs, plus `repo-mitra/`, `repo-backoffice/`, `repo-laporan/`, the notes, `check_inputs/` and `truth/`.
- `python3 -I gen/build_all.py --big` (about 25 s) also builds `samples/repo-50k/`: 50,015 files, 23 MB,
  gitignored.

Regeneration is byte-identical. MANIFEST.json holds every file's sha256 and command.

**Real material.** None. The API names, rules and catalogs are invented for the card. ICU MessageFormat plural
syntax and the IANA zone names Asia/Jakarta, Asia/Makassar and Asia/Jayapura are public standards.

**Generated / written for the card.** Everything: the company, its packages, code, catalogs (English and Indonesian
UI texts), the teams (Dimas, backoffice) and every note.

**The truth.** Every source file is assembled from fragments that carry their own expected text for each rule set:

- O: the original;
- B: the s2 rules, with dynamic keys on the compat shim;
- C: after s8, with msgDynamic and no shim;
- the s3, s6 and s7 rules on their own repos.

The hash lists, example files, explain tables (line numbers in the original files), catalogs and the unused-key list
come from the same objects. A bracket-balance and leftover-call pass over all repos and states finds no problem.
`tsc --noEmit` was not run while carding: there is no TypeScript offline on the carding machine.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/repo/` (packages/×10, `locales/en.json`, `locales/id.json`, `tsconfig.json`, `types/kedai.d.ts`, `package.json`) | the 5,003-file slice: 3 barrels (146 cart importers), 67 dynamic-key files, plurals, traps (comments, strings, tracker.t) | s1–s10 | generated | CC0 | 2.4 MB | make_monorepo(), catalogs() |
| `samples/repo-mitra/` | 120 .ts/.tsx: 24 aliases, JSX, shadowed t, 17 CRLF, 11 BOM | s3, s5, s7 | generated | CC0 | 0.4 MB | mitra_repo() |
| `samples/repo-backoffice/` | 80 .js/.ts: require destructuring, require namespace, import * as | s6 | generated | CC0 | 0.2 MB | backoffice_repo() |
| `samples/repo-laporan/` | 60 reports with fmtDate and WIB/WITA/WIT | s7 | generated | CC0 | 0.2 MB | laporan_repo() |
| `samples/repo-50k/` (not committed) | 50,015 files, 100 packages | s9 | generated | CC0 | 23 MB | make_monorepo() with `--big` |
| `samples/notes/*` | Arif's notes and the teams' reports | s1–s10 | written for the card | CC0 | 10 KB | constants |
| `check_inputs/edits/` | three merged files (two leaves, the cart barrel) | s4 | generated | CC0 | 2 KB | main() |
| `check_inputs/bad/repo-rusak/` | a cut-off file and a binary file | s1 hunt | generated | CC0 | 1 KB | main() |
| `truth/promo_*.csv`, `repo_*.csv`, `mitra.csv`, `backoffice.csv`, `laporan.csv` | hash lists (B and C states, edited repo) | s1–s8 | reference | CC0 | 2.3 MB | hashes() |
| `truth/*_example*.ts*` | example files exactly | s1, s2, s7, s8 | reference | CC0 | 4 KB | render() |
| `truth/en.icu.json`, `id.icu.json`, `id_dropped.txt` | catalogs and dropped Indonesian .one keys | s2 | reference | CC0 | 0.1 MB | icu() |
| `truth/explain_*.csv` | location → rule | s5 | reference | CC0 | 1 KB | annotations() |
| `truth/unused_keys.csv`, `truth/i18nmod.json` | unused keys; facts quoted by the specs, the 50k digests and bounds | s4, s9, s10 | reference | CC0 | 3 KB | main() |
