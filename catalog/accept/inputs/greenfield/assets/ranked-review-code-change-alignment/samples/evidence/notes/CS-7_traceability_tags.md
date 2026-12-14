# CS-7 Traceability tags (excerpt from the VP-300 software coding standard, rev F)

7.1 Every function in `src/` carries an `Implements:` tag in the comment block directly above it. The block
    touches the signature line: no blank line between them.

7.2 Every Unity test function (`test_*` in `test/`) carries a `Verifies:` tag in the comment block (or the
    one-line comment) directly above it.

7.3 Tags list requirement ids from the SRS (`SRS-nnn`), separated by commas or spaces. A long list may continue on
    the next comment line; the line being continued ends with a comma:

        /*
         * Raise (latch) an alarm and re-select the presented one.
         * Implements: SRS-015, SRS-020, SRS-021,
         *             SRS-024
         */

7.4 Layout: the function signature starts at column 0 on one line, the opening brace is alone on the next line at
    column 0, and the closing brace is alone at column 0. (clang-format profile `vp300`, BreakBeforeBraces: Allman.)

7.5 A tag names the requirement the code realises, not the one it happens to touch. Smoke and boot tests may
    list many ids; reviewers decide what counts as evidence.

7.6 For review records, a function runs from the first line of the comment block directly above its signature to
    its closing brace: a change to the comment or the tag is a change to the function.
