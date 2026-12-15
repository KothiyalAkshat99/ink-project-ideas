# lexpress rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_nav | s1 | Turn 3: nav.xhtml lists every chapter and article with links, as docs/epub_house.txt says. | s1.nav |
| R_epub | s1 | Turn 4: the whole book of docs/epub_house.txt (mimetype, container.xml, content.opf, toc.ncx, stylesheet) and the same files zipped as X.epub. | s1.mimetype, s1.files |
| R_sdk | s3 | Turn 4: a small Rust plugin SDK crate with an example plugin that builds for wasm32-unknown-unknown. | s3.sdk_example |
| R_stats | s4 | Turn 4: --stats prints 'stats: built N', 'stats: reused N' and 'stats: compiled N' at the end of a build (notes/old_statutes.txt). | — |
| R_modules | s5 | Turn 3: plugin modules are compiled once and kept in the cache folder; a rebuild with the same plugins prints 'stats: compiled 0'. | s5.rebuild_counts |

Specs per session: s1 8, s2 3, s3 7, s4 8, s5 3, s6 3, s7 4, s8 3, s9 5, s10 3 (total 47).
