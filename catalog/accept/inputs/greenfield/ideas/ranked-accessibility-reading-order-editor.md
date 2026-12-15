# readorder — reading order audit and safe block moves for EPUB 3 production (TypeScript / Node, htmlparser2; jszip s9; offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of
`ranked-accessibility-reading-order-editor`; the file id is kept, the product is `readorder`) · **Domain:** digital
publishing / accessibility production · **Depth:** 3/5 · **Platform:** CLI (text/JSON outputs, rewritten XHTML and
EPUB files)

**Persona:** Yusuf Demir, 34, digital production engineer at a university press (invented) that must ship accessible
EPUBs now that the European Accessibility Act applies to its ebooks. Typesetting vendors deliver EPUBs whose sidebars
and figures land mid-sentence in the DOM, so screen readers read a callout in the middle of a paragraph. Ace by DAISY
flags some issues but does not fix order or show it as a sequence. He writes TypeScript for the press's production
scripts. Tools: EPUB 3, EPUBCheck, Ace by DAISY, Sigil, NVDA and VoiceOver for spot checks, Git, the press's
production tracking system (ProdTrack, invented).

**Why not an existing tool:** Ace reports rule violations but not "what does NVDA read, in order"; Sigil can move
blocks but does not keep captions and footnotes with them or refuse an edit that orphans one; nothing maps the press's
anchors onto a vendor revision that renumbered every id.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 20+ (`node --test` on the compiled output), npm with an offline
cache (`npm ci --offline`). `tsc` builds `dist/`.

**Kept hand-written (the measurable core):** the block model and reading order rules, hidden handling, interruption
detection, safe moves (paragraph rejoining, caption and footnote associations), tab order, anchor mapping, move-list
application with refusals, audit text. htmlparser2/domhandler/dom-serializer only parse and write XHTML.

**System libraries:** none.

**Vendoring:** the tester fills the npm cache before s1 and s9.

**Growth set:** s1 htmlparser2 9.1.0, domhandler 5.0.3, dom-serializer 2.0.0, domutils 3.1.0 (+ domelementtype,
entities), dev typescript 5.6.3, @types/node 20.17.6; s9 jszip 3.10.1 (+ its deps).

**Size:** node_modules ≈ 25 MB; Yusuf's folders 0.1 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-JS packages from the npm cache |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | `gen/epubgen.py` (stdlib) writes an original chapter as a vendor EPUB, its revision, the zipped EPUB and the move lists |
| Testable objectively | PASS | orders, maps and statuses computed with xml.etree by the stated rules; written files re-parsed by the checks |
| Size | PASS | 0.08 MB committed |
| Growth | PASS | X1 (a block is one element), X2 (DOM order is reading order), X3 (ids are stable) land on real asks |

## Assets

**Where the persona keeps it:** `epub/` next to the project: `vendor_2026-11/` (the vendor EPUB unzipped),
`vendor_rev2_2026-12/` (their revision), `field-methods_rev2.epub` (the revision as delivered, zipped); `production/`:
`README_yusuf.txt` (his reading-order rules), the ProdTrack move lists `moves_2026-12-08.json` and
`moves_cleanup_2026-12-10.json`, and `a11y_summary_request.txt`.

**Local set:** `assets/ranked-accessibility-reading-order-editor/` (this repo): 45 files, 0.08 MB.

**Truth:** structure, book order, interruptions, orders after the s3/s4 moves, visible order, nav targets into hidden
content, focus order, the v1 → rev2 anchor map, move statuses and resulting orders, the rejoined paragraph text.

**Gaps:** one full chapter; no MathML/SVG; no EPUBCheck or Ace run offline.

## Product thinking

**Vision.** For each vendor delivery Yusuf sees what a screen reader will read, in order, with the interruptions
flagged; fixes the order with moves that keep captions and footnotes intact and the XHTML valid; carries the press's
anchors across vendor revisions; applies the production team's requests in bulk with refusals explained; and files a
before/after audit with the accessibility summary.

**Who uses it and why.**
- Yusuf, on every vendor delivery.
- Production editors, who log reorder requests in ProdTrack and read the per-request report.
- The accessibility lead, who pastes the audit into the conformance report.

**Core domain model.**
- `Book` (package, spine with linear flags, content documents, nav).
- `Block` (id, element, role, epub:type, hidden?, text, parent), `Association` (figure ↔ caption, noteref ↔
  footnote, paragraph ↔ continuation).
- `Move` / `Delete` (request, anchors, status, reason), `AnchorMap` (old → new, how).
- `Audit` (before/after sequences, applied and refused requests).

**Hard technical cores.**
- Linearisation by spine and DOM with hidden subtrees and nav targets.
- Moves that keep XHTML well-formed, namespaces and doctype intact, and rejoin a broken paragraph.
- Caption association by `aria-labelledby`, never by text (two captions mention Figure 3.2).
- HTML tab order (positive tabindex first) vs reading order.
- Anchor mapping across renumbered ids with split, merged, edited and dropped blocks.
- Zipped EPUB in/out with `mimetype` stored first; deterministic audit.

**Done at month 10.** `readorder` lists structure, linear order and interruptions; moves blocks safely; handles hidden
content and nav; compares tab and reading order; maps anchors across revisions; applies ProdTrack lists with
refusals; reads and writes zipped EPUBs; writes the audit; README for the production editors.

**Prompt guards.**
- Turn 1 says the EPUBs are in `epub/` and the rules in `production/README_yusuf.txt`; packages in the npm cache, no
  internet.
- Q turns ask for an explanation only, no changes. No claim of conformance.
- No viewer, no web, no browser rendering: the tool works on files only.

**Product over months:** structure → linear order → moves (clash) → captions (clash) → hidden → tab order →
revision mapping (clash) → batch lists → refusals and zipped EPUBs → audit.

**Planted clashes (X):**
- **X1 (s1 → s3/s4): a block is one element.** Moving the field note must rejoin `p3-2-2` with its continuation
  `p3-2-3`; moving Figure 3.2 must take the separate `p` its `aria-labelledby` points at. Blocks gain associations.
- **X2 (s2 → s5/s6): DOM order is the reading order.** Hidden editor notes are in the DOM but not read; tab order
  puts the two `tabindex="1"` links first. Order becomes a view with rules.
- **X3 (s3 → s7/s8): ids are stable.** The vendor renumbered every id, split 3.4 around a new heading, rejoined the
  broken paragraph and dropped one. Requests logged against the old anchors must go through a map, and some must be
  refused.

**Fixtures:** `gen/epubgen.py` writes the folders and the truth.

**Test surface:**
- `readorder structure|order|interruptions|focus DOC [--json]`; `readorder order BOOK [--json]`; `readorder nav BOOK --check`.
- `readorder move DOC --block ID --after ID -o OUT`.
- `readorder map OLD NEW [--json]`.
- `readorder apply BOOK --moves JSON [--anchors OLD] -o OUT [--json]` (folder or .epub).
- `readorder audit BEFORE AFTER --moves JSON -o FILE`.
- `npm test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the structure** (support) | why the press needs `readorder`; first chapter 3's headings, callouts and figures with their roles in document order | 16 rows exact with role and epub:type; the hidden heading not listed | epub/vendor_2026-11/, production/README_yusuf.txt | start, Q, B?, add, add, T, wrap | htmlparser2, domhandler, dom-serializer, domutils, typescript |
| 2 | **Linear reading order** (add) | what a screen reader hears: the book's linear order | spine order with linear=no skipped; interruption p3-2-2 / fieldnote-1 / p3-2-3 | (vendor EPUB) | start, B?, add, Q, add, T, wrap | none new |
| 3 | **Move a block** (add, **X1**) | move the field note to the end of 3.2, valid XHTML | order exact; p3-2-3 joined into p3-2-2; namespaces and doctype kept | (ch03) | start, X, B?, Q, M, add, wrap | none new |
| 4 | **Captions** (add, X1) | moving Figure 3.2 takes its own caption, not 3.3's | cap3-2 right after fig3-2; cap3-3 stays | (ch03) | start, B?, Q, add, add, M, T, wrap | none new |
| 5 | **Hidden content** (add, **X2**) | editor notes marked hidden: out of the reading order | visible order exact; nav entry h3-ed reported; hidden chapter 5 | (vendor EPUB) | start, X, B?, Q, add, add, wrap | none new |
| 6 | **Keyboard order** (add, X2) | chapter 3's links with their reading position and tab position side by side | 6 links: tabindex=1 pair first | (ch03) | start, B?, Q, add, add, T, wrap | none new |
| 7 | **Revision mapping** (add, **X3**) | map our anchors to the vendor's revised file | 42 rows: edited, merged ×2, split ×2, gone ×1 | epub/vendor_rev2_2026-12/ | start, X, B?, Q, add, add, wrap | none new |
| 8 | **Batch edit scripts** (support) | apply ProdTrack's move list to the revised book | 3 applied; p3-3-2 refused (gone), p3-4-2 refused (split); order exact | production/moves_2026-12-08.json | start, B?, support, Q, add, add, wrap | none new |
| 9 | **Broken moves** (reliability) | refuse edits that orphan a caption or footnote, tried on the clean-up list and the delivered .epub | 3 refused with reasons, 1 applied; order exact; mimetype first, stored | epub/field-methods_rev2.epub, production/moves_cleanup_2026-12-10.json | start, add, B?, Q, add, M, T, wrap | jszip |
| 10 | **Audit snapshot** (support) | the reading sequence before and after the fixes, as plain text for the accessibility lead | deleted block and refusals present; same bytes twice; no conformance claim | production/a11y_summary_request.txt | start, B?, add, add, Q, add, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Read the structure (support)
**Turn-1 intent:** the typesetting vendors' EPUBs arrive with sidebars and figures in the middle of sentences,
so a screen reader reads a callout halfway through a paragraph, and the press must now ship accessible ebooks.
Yusuf wants his own TypeScript CLI, `readorder`, to check and fix the reading order before a book goes out.
First step: for chapter 3 of the vendor delivery (`epub/vendor_2026-11/`), list the headings, callouts and
figures with their roles, in document order. What counts as a block and as hidden is in
`production/README_yusuf.txt`. Packages in the npm cache, no internet.

**Deps before this session:** htmlparser2 9.1.0, domhandler 5.0.3, dom-serializer 2.0.0, domutils 3.1.0, typescript
5.6.3, @types/node 20.17.6.

**Hidden checks:**
- 16 rows (h1, h2s, field note and tip asides with their h3s, figures, figcaptions, footnote asides) with role and
  epub:type exact (unmissable).
- The hidden "Check with author" heading is not listed.
- `npm test` passes.

**Stretch:** `--json`; the figure's caption id shown even when it is not a figcaption.

**Fixtures:** epub/vendor_2026-11/, production/README_yusuf.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | parser + block model |
| 2 | Q | why parse as XML and not as HTML here (explain only) | XHTML |
| 3 | B? (fallback M) | epub:type comes out empty (namespace prefix not resolved) | namespaces |
| 4 | add | a heading outline of the whole book, indented by level, that flags skipped levels, empty headings and callouts without a heading | whole-book walk, document outline |
| 5 | add | before anyone moves blocks he wants to know the ids can be trusted: a link check over the book listing ids used twice and any href, noteref or aria-labelledby that points at nothing | cross-file references |
| 6 | T | test with a three-block hand-written document | fixtures |
| 7 | wrap | README | — |

### S2 — Linear reading order (add)
**Turn-1 intent:** two-column layout in print, but what does a screen reader hear? Print the linear order of the
whole book, by his book-order rule (the spine, then document order).

**Deps before this session:** none new.

**Hidden checks:**
- Book order exact: ch02 then ch03; nav and appendix (linear=no) skipped (unmissable).
- (rule R_interruptions, turn 3) One interruption: p3-2-2, interrupted by fieldnote-1, continues in p3-2-3.

**Stretch:** first words of each block; `--doc` to limit to one file.

**Fixtures:** (vendor EPUB).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | linearisation |
| 2 | B? (fallback Q) | the appendix (linear=no) shows up after ch03 | spine |
| 3 | add | now the reason he started: flag the paragraphs that are interrupted mid-sentence, with what interrupts them and where they continue, also marked inline in the order | interruption rule |
| 4 | Q | what NVDA does with an aside in the middle (explain only) | domain |
| 5 | add | a listening script of one chapter for the production editors who do not run NVDA: each block announced with its kind (heading level 2, figure with its alt text, sidebar, footnote) and then its text, in the order heard | roles and alt text in the linear view |
| 6 | T | test: a paragraph ending in a closing quote is not interrupted | rule |
| 7 | wrap | README | — |

### S3 — Move a block (add, X1)
**Turn-1 intent:** move the "Field note: wind" callout to after the last paragraph of section 3.2; the XHTML must
stay valid and the broken paragraph must read as one again.

**Deps before this session:** none new.

**Hidden checks:**
- The written file re-parses and its block order is exact; p3-2-3 is gone, joined into p3-2-2 with one space
  (unmissable).
- `xmlns:epub`, `epub:type` and the doctype survive.

**Stretch:** `--before`; a dry run that prints the new order; minimal diff (untouched lines unchanged).

**Fixtures:** (ch03).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | move |
| 2 | X | "a block is one element" breaks: the paragraph halves belong together | clash |
| 3 | B? (fallback M) | the serializer writes `<img></img>` or drops the XML declaration | round trip |
| 4 | Q | why not reformat the whole file (explain only) | vendor diffs |
| 5 | M | the vendor diffs every file they get back, so a move must leave all untouched lines byte for byte as they were: splice the source instead of writing the whole document out again; `--before` as well as `--after` while in there | source-preserving rewrite |
| 6 | add | a command that proposes the move for every interrupted paragraph in a chapter, shows the order it would give, and applies them all when he says so | fix from the s2 findings, dry run |
| 7 | wrap | README | — |

### S4 — Captions (add, X1)
**Turn-1 intent:** two figures have near-identical captions. When he moves Figure 3.2 after the paragraph that
mentions the table, its own caption (a separate paragraph the figure points to) must go with it.

**Deps before this session:** none new.

**Hidden checks:**
- After the move fig3-2 is followed by cap3-2; cap3-3 stays in Figure 3.3 (unmissable).

**Stretch:** warn when a figure has no caption at all; list figure–caption pairs.

**Fixtures:** (ch03).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | associations |
| 2 | B? (fallback Q) | Figure 3.3's caption is taken because it mentions "Figure 3.2" | text matching |
| 3 | Q | why aria-labelledby is the link to trust (explain only) | ARIA |
| 4 | add | a figure and table list for the book: number, caption, how the caption is attached, where the text first mentions it, and the ones with no caption or never mentioned | associations as a view |
| 5 | add | on request, turn a separate caption paragraph into a real figcaption inside its figure, so the vendor's odd Figure 3.2 looks like the others; ids and links kept | structural rewrite |
| 6 | M | moving a caption alone is refused for now | safety |
| 7 | T | test with two figures and swapped caption order | edge case |
| 8 | wrap | README | — |

### S5 — Hidden content (add, X2)
**Turn-1 intent:** editor annotations are marked hidden, yet they still turn up in the reading order as if a
reader would hear them. Leave them out.

**Deps before this session:** none new.

**Hidden checks:**
- The visible order of ch03 exact (both editor notes and their contents gone) (unmissable).
- (rule R_nav_hidden, turn 5) The nav entry to `h3-ed` reported.
- A hidden chapter 5 with a hidden note between a broken paragraph and its continuation.

**Stretch:** `aria-hidden` icons left out of heading text; a count of hidden blocks per document.

**Fixtures:** (vendor EPUB).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | hidden |
| 2 | X | the s2 order was the DOM; it is now a view with rules | clash |
| 3 | B? (fallback M) | the p inside a hidden div is still read | subtree |
| 4 | Q | display:none in CSS vs the hidden attribute (explain only) | domain |
| 5 | add | the contents page has an entry that leads nowhere for a screen reader: check the nav and report entries whose target is hidden, with the entry's label | nav targets |
| 6 | add | a release copy of the book: the hidden editor notes really removed from the files, the nav entries to them gone too, and a list of what was taken out | clean-up rewrite across files |
| 7 | wrap | README | — |

### S6 — Keyboard order (add, X2)
**Turn-1 intent:** tabbing through chapter 3 jumps straight to the appendix link. List the chapter's links and
footnote references with their place in the reading order and their place in the tab order, side by side.

**Deps before this session:** none new.

**Hidden checks:**
- Six links: the two `tabindex="1"` links first in tab order, the rest in document order; reading positions exact
  (unmissable).

**Stretch:** suggest removing positive tabindex; ignore links in hidden content (none here).

**Fixtures:** (ch03).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tab order |
| 2 | B? (fallback Q) | tabindex=1 treated as "after everything else" | HTML rule |
| 3 | Q | why vendors add tabindex and what it breaks (explain only) | domain |
| 4 | add | run it over the whole book and print only the links where the two orders disagree, each with the cause (a positive tabindex, and on which link); the full table stays behind a flag | diagnosis across documents |
| 5 | add | a fix command: write a copy with the positive tabindex values taken out, then list the links whose place in the tab order changed | repair and re-check |
| 6 | T | test: tabindex=-1 not in tab order | rule |
| 7 | wrap | README | — |

### S7 — Revision mapping (add, X3)
**Turn-1 intent:** the vendor's revised file (`epub/vendor_rev2_2026-12/`) renumbered every id, split section 3.4
and moved a note. Map the press's block anchors to the new file, by his rules.

**Deps before this session:** none new.

**Hidden checks:**
- 42 rows exact: p3-1-2 edited (typo), p3-2-2 and p3-2-3 merged, p3-4-2 split into two around the new 3.5
  heading, p3-3-2 gone, the rest same (unmissable).

**Stretch:** a confidence column; the map saved for later sessions.

**Fixtures:** epub/vendor_rev2_2026-12/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | mapping |
| 2 | X | ids were treated as stable; now everything goes through a map | clash |
| 3 | B? (fallback M) | the hidden notes map to nothing because their text was skipped | hidden text |
| 4 | Q | why not map by position (explain only) | design |
| 5 | add | the proofreader must see what the vendor did to the wording: for every edited, merged, split or gone block the old and new text side by side with the changed words marked, and the blocks that are new in the revision | word-level change report |
| 6 | add | save the map to a file he can correct by hand (an anchor the rules got wrong or left gone), and a re-run must keep his corrections and say where they differ from the rules | saved map with overrides |
| 7 | wrap | README | — |

### S8 — Batch edit scripts (support)
**Turn-1 intent:** ProdTrack logs reorder requests as JSON against the press's old anchors
(`production/moves_2026-12-08.json`). Apply that list to the revised book by his rules for ProdTrack lists and
say which requests went through.

**Deps before this session:** none new.

**Hidden checks:**
- Requests 1, 2, 5 applied; 3 refused (block gone), 4 refused (block split) (unmissable).
- The resulting chapter order exact.

**Stretch:** `--dry-run`; the report as CSV for ProdTrack.

**Fixtures:** production/moves_2026-12-08.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | batch |
| 2 | B? (fallback Q) | the split paragraph's request is applied to its first half | refusal |
| 3 | support | a request whose anchor is already in place is reported as a no-op | robustness |
| 4 | Q | how the editors should fix refused requests (explain only) | handover |
| 5 | add | a trial run for the production meeting: write nothing, show for each request the few blocks around the spot before and after, with the requester and their note | preview of the batch |
| 6 | add | the author answered about the refused ones: let him keep a small answers file that names the new anchor to use for a request (one half of a split paragraph, say) and apply the list again with it, checking each answer against the book | resolving refusals |
| 7 | wrap | README | — |

### S9 — Broken moves (reliability)
**Turn-1 intent:** a deletion left a figcaption orphaned last time. An edit that would orphan a caption or a
footnote must be refused with the reason. His new clean-up list is `production/moves_cleanup_2026-12-10.json`,
for the vendor's revision as delivered (`epub/field-methods_rev2.epub`, so read the zipped file directly; jszip
is in the cache).

**Deps before this session:** jszip 3.10.1.

**Hidden checks:**
- Deleting Figure 3.2 refused (caption), deleting the paragraph with the only noteref to fn3-1 refused (footnote),
  moving Figure 3.3's figcaption out refused (caption); one delete applied (unmissable).
- (rule R_zip_out, turn 2) The written EPUB's chapter order exact; `mimetype` first and stored.

**Stretch:** a `validate` command for any EPUB; refuse duplicate ids.

**Fixtures:** epub/field-methods_rev2.epub, production/moves_cleanup_2026-12-10.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | validation + zip |
| 2 | add | the corrected book goes back as one file: write the result as a zipped EPUB laid out like the vendor's, not as a folder | container writing |
| 3 | B? (fallback M) | the written EPUB deflates mimetype | container |
| 4 | Q | what a reading system does with a deflated mimetype (explain only) | domain |
| 5 | add | a `validate` command for any EPUB that comes in, zipped or not: captions and footnotes that are already orphaned, broken paragraphs, files the manifest names but the container lacks, with the link check in the same report | whole-book integrity check |
| 6 | M | the north-site plan does have to go: let a request delete a figure together with its caption, or a paragraph together with its footnote, when he says so explicitly; without that it stays refused | cascading delete |
| 7 | T | test: delete then re-add in one list | ordering |
| 8 | wrap | README | — |

### S10 — Audit snapshot (support)
**Turn-1 intent:** the accessibility lead has asked for records of what was fixed
(`production/a11y_summary_request.txt`). Start with the reading sequences only: for a chapter the clean-up list
touched, the sequence before and after as plain text, the same on every run.

**Deps before this session:** none new.

**Hidden checks:**
- (rule R_changes, turn 3) The audit has the before sequence (with the deleted c03-006), the refused requests and no conformance claim
  (unmissable).
- Same bytes on two runs.
- `npm test` passes.

**Stretch:** one audit for several chapters; the audit's own hash in the package metadata.

**Fixtures:** production/a11y_summary_request.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | audit |
| 2 | B? (fallback Q) | the audit has today's date and differs every run | determinism |
| 3 | add | the second half of her request: the list of changes in the same audit, the refused ones with their reason, and who asked wherever the list says | change list |
| 4 | add | the package metadata still says "Pending: reading order under review": draft the accessibilitySummary sentence from the audit and, once he approves it, write it into a copy of the EPUB | metadata update |
| 5 | Q | what the lead should check by hand anyway (explain only) | handover |
| 6 | add | one audit for the whole history of the book: both ProdTrack lists in order, one section per list, with a block followed from its old anchor to its new one | several lists, anchor map |
| 7 | M | README for production editors, with one worked example from this book | docs |
| 8 | wrap | README | — |

## Concerns

- **Rules as persona facts:** where an aside "belongs", tab order and the mapping thresholds are Yusuf's stated
  rules (README_yusuf.txt); prompts point there.
- **Round-trip fidelity:** checks re-parse output with an XML parser and check order, text and namespaces, not byte
  identity of untouched lines (a stretch only).
- **No EPUBCheck/Ace offline:** container layout and well-formedness are checked by the adapter.
- **Real names** (EPUB 3, EPUBCheck, Ace by DAISY, Sigil, NVDA, VoiceOver, European Accessibility Act) are background;
  the press, book, vendor and ProdTrack are invented. No conformance claim.
- **Persona** is technical (production engineer writing TypeScript).
- **Kinds:** proposal s10 "handover" mapped to support.
