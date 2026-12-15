# Owners from CODEOWNERS (our GitHub rules) — v1

Which CODEOWNERS file: at the mirror's HEAD commit, the first that exists of `.github/CODEOWNERS`, `CODEOWNERS`,
`docs/CODEOWNERS`. None → every path is `UNOWNED`.

Lines (a `\r` before the line end is ignored):
- blank lines and lines starting with `#` are ignored; on other lines a `#` token after the pattern starts a comment;
- `PATTERN OWNER...`; a pattern starting `\#` means a literal `#`;
- an owner is `@user`, `@org/team` (letters, digits, `-`; team names may also use `_` and `.`) or an e-mail address;
- a line with any other owner token, or a pattern using `!` negation or `[ ]` ranges (which GitHub does not
  support), is skipped as a whole;
- a pattern with no owners is valid and means "nobody" for what it matches.

The **last** matching line wins. Owners are reported sorted (ordinal), `;`-joined, or `UNOWNED`.

Patterns (paths are relative, `/`-separated, matched case-sensitively):
- a pattern ending in `/` names a directory: it matches every path below a directory of that name;
- a pattern starting with `/`, or containing a `/` elsewhere (not counting a trailing one), is anchored at the
  repository root; any other pattern matches at any depth (as if it started with `**/`);
- `*` matches any run of characters except `/`, `?` one character except `/`; a `**` segment matches zero or more
  whole directories (`/scripts/**/deploy.sh` matches `scripts/deploy.sh` and `scripts/a/b/deploy.sh`), and a final
  `/**` everything below;
- a pattern also matches every path below a directory it matches — unless its last segment contains `*` or `?`:
  `docs/*` owns `docs/a.md` but not `docs/deep/b.md`; `/apps/github` (no wildcard) owns all of `apps/github/`.

Check a few by hand: `credl owners --mirror M --paths FILE --csv OUT` (one path per line in FILE) writes
`path,owners` in the order of FILE.
