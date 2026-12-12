# Ink project ideas

Browse the Ink project plans and the Greenfield collection. For the Ink plans, the language, libraries, and target platform are open.

- [50 long-horizon project ideas](large-projects/README.md) — media-player-scale products with **10 milestones per project and 10 proposed turns per milestone**. Each milestone opens with a user need. Every proposed turn includes a hands-on check, and turns two and seven offer repair branches.
- [10 four-turn project plans](#choose-a-project) — smaller projects with an open-ended starter, three possible follow-ups, and a hands-on check after every prompt.
- [50 Greenfield project ideas](greenfield-ideas/README.md) — offline software project plans from KothiyalAkshat99.
- [50 new product ideas](new-ideas-50/README.md) — industry-specific, non-web products with month-long arcs (add, remove, fix, refactor, optimise, support); the original v2 proposal. Several ideas were reworked or replaced on audit; the final versions are the accepted cards ranked 201–250.

The [accepted pipeline shortlist](catalog/accept/README.md) contains 250 ten-session projects (ranks 201–250 are the New 50 ideas) with inputs for both runners. The [catalog](catalog/README.md) also includes a local viewer for reviewing ideas.

## Choose a project

| Project | Who it is for | First thing to try |
| --- | --- | --- |
| [Roomtone](ideas/roomtone.md) | Dialogue editors | Loop one second of clean ambience |
| [Foldproof](ideas/foldproof.md) | Bookbinders | Fold an eight-page paper proof |
| [Cue Rail](ideas/cue-rail.md) | Stage managers | Call three cues from the keyboard |
| [Warp Draft](ideas/warp-draft.md) | Weavers | Read a four-by-four cloth draft |
| [Tile Shelf](ideas/tile-shelf.md) | Potters | Match a photo to a physical tile |
| [Pad Scope](ideas/pad-scope.md) | Game developers | Replay a 150 ms button press |
| [Trail Stitch](ideas/trail-stitch.md) | Hikers | Join two tracks at a shared fix |
| [Flip Register](ideas/flip-register.md) | Stop-motion animators | Spot a three-pixel camera bump |
| [Benchfold](ideas/benchfold.md) | Software maintainers | Find the sample that reverses the comparison |
| [Tidal Post](ideas/tidal-post.md) | Puzzle players | Deliver a letter before the causeway floods |

## Run a milestone

1. Pick one project. Use one fresh Fable session per milestone and carry the same project files forward. A long-horizon project has ten milestones and yields ten trajectories.
2. Try the smallest useful workflow after each response. Use the fixture for repeatability, then try one variation of your own. The examples branch from a plausible result. If the build behaves differently, follow what actually happened.
3. For client collection, the contractor writes every actual prompt in their own words from firsthand observations. The prompts here are AI-authored planning examples. A practice session that uses them directly is AI-authored.
4. On the current Ink kit, complete at least four turns per chat. Wait for **saving project...** and then **next:** after each response. At the milestone boundary, verify the outcome, leave with `/exit`, and check `ink-report` for that session’s recorded turn count and delivery status. Keep the project folder in place until delivery is confirmed.
5. Start the next milestone in a fresh chat on the existing codebase. Verify the new session ID and that the previous milestone’s work is present. Use `ink resume` to continue an unfinished milestone.
