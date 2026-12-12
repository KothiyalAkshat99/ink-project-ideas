# Shared idea catalog

The [accepted shortlist](accept/README.md) contains 250 ideas with ten milestones each and drafts for both pipeline formats. Each JSON card is the source for its exports and links to the original collection.

## Review ideas

From the repository root, start the local viewer with Python 3.10 or later.

```sh
python3 -m review serve
```

Open [the viewer](http://127.0.0.1:8765/). Search by project or collection, read the milestone checks, and choose **Accept** or **Reject**. Each click moves the card into `catalog/accept/` or `catalog/reject/` in this checkout. The Accepted and Rejected filters let you revise a decision. The pipeline exports use accepted cards by default. Commit the moved cards to share decisions with other checkouts.

```sh
python3 -m review validate
```

## What the pipelines share

| The idea card provides | Ink roadmap pipeline | Greenfield pipeline |
| --- | --- | --- |
| Stable id and first-person product brief | `project` and `about` | Idea filename and product thinking |
| Persona and offline starter | `persona`, `empty`, `marker` | Persona, stack, and starter description |
| Ten ordered outcomes and conditional follow-ups | `trajectories` with a theme, goals and style | Roadmap rows and `### S1` through `### S10` |
| Proposed fixtures and expected outcomes | Separate validation file for staging and review | Fixture manifest and validation file for writing native checks |

The canonical fields are `version`, `id`, `title`, `collection`, `source`, `about`, `persona`, `stack`, and `milestones`. Each milestone records a theme, session kind, opening intent, fixture description and expected check. Some include conditional follow-ups. Optional dependency suggestions are keyed by the milestone where they are first needed. Check the proposed toolchain and dependencies against the offline machine before staging.

### Preview both exports with Canlog

```sh
python3 -m review export canlog ink --preview --output /tmp/canlog-ink
python3 -m review export canlog greenfield --preview --output /tmp/canlog-greenfield
```

Each export uses a new output directory. For a reviewed handoff, accept the card and replace `--preview` with `--runtime path/to/runtime.json`. Keep runtime settings in a local file outside this public catalog.

### Ink roadmap export

Supply `server`, `chat_user`, the absolute VM `folder`, and the local checkout path `local`. Optional runtime fields are `model`, `writer_model`, `chat_prefix`, `min_turns`, `max_turns`, `default_wrap`, and `start_tree`.

Use the generated `roadmap-<idea>.json` with the roadmap runner after staging the matching starter in both locations. The exporter defaults to 4–10 turns per milestone, with uploads and pushes disabled. Use the separate validation file as an operator reference for preparing samples and checks.

### Greenfield export

Supply `project`, `machine`, `model`, `folder`, and `ses_prefix`. Optional runtime fields are `seed` and `prompt_engine`.

Copy `ideas/<idea>.md` into the Greenfield pipeline, merge `project-entry.yaml` into its existing project map, and use `assets/<idea>/ASSETS.md` to stage the workshop files. The export follows the supplied input notes. Use `validation/<idea>.json` to implement the pipeline's native action specs and adapters. Those executable checks and project-specific assets still need to be built and verified before a run. Keep hidden checks and truth outside the workspace opened by the model.

The [Canlog fixture example](../examples/canlog/README.md) supplies a small, testable Session 1 starting point.
