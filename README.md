# Ink project ideas

181 ten-session, non-web project ideas for the live pipeline. Each one has a card, an idea file, assets and check specs.

| Set | Ranks | Ideas |
| --- | --- | --- |
| 101–200 batch | 101–200 | 96 (4 were dropped and never enriched) |
| New 50 | 201–250 | 50 |
| Next 50 | 251–300 | 35 carded so far |

- [Index of all 181 by rank](catalog/accept/shortlist/index.json)
- [How the catalog is laid out](catalog/accept/README.md), and the [card format and viewer](catalog/README.md)
- Original proposals: [New 50](new-ideas-50/README.md) and [Next 50](next-ideas-50/README.md). The accepted cards are the final versions. 15 of the Next 50 have no card yet.
- Original plans for some of the 101–200 batch: [greenfield](greenfield-ideas/README.md), [warp-draft](ideas/warp-draft.md), [trail-stitch](ideas/trail-stitch.md), [audio DSP language and embedded database](large-projects/systems.md)

To import an idea into the pipeline, run this from the pipeline folder:

```sh
python3 tools/import_card.py path/to/this/checkout <id>
```

## Run a milestone

1. Pick one project. Use one fresh Fable session per milestone and carry the same project files forward. Each project has ten milestones and yields ten trajectories.
2. Try the smallest useful workflow after each response. Use the fixture for repeatability, then try one variation of your own. The examples branch from a plausible result. If the build behaves differently, follow what actually happened.
3. For client collection, the contractor writes every actual prompt in their own words from firsthand observations. The prompts here are AI-authored planning examples. A practice session that uses them directly is AI-authored.
4. On the current Ink kit, complete at least four turns per chat. Wait for **saving project...** and then **next:** after each response. At the milestone boundary, verify the outcome, leave with `/exit`, and check `ink-report` for that session’s recorded turn count and delivery status. Keep the project folder in place until delivery is confirmed.
5. Start the next milestone in a fresh chat on the existing codebase. Verify the new session ID and that the previous milestone’s work is present. Use `ink resume` to continue an unfinished milestone.
