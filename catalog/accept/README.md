# Accepted pipeline shortlist

This folder contains the 250 accepted project cards (ranks 201–250 are the New 50 ideas). Each card has ten milestones and a build marker, and its project ID is its filename without `.json`.

| Contents | Path |
| --- | --- |
| Shortlist by rank and project ID | [Shortlist index](shortlist/index.json) |
| Ink roadmap JSON | [Ink drafts](inputs/ink/) |
| Greenfield idea Markdown and session plans | [Greenfield ideas](inputs/greenfield/ideas/) |
| Greenfield staging notes | [Fixture manifests](inputs/greenfield/assets/) |
| Fixture descriptions and expected outcomes | [Validation plans](inputs/validation/) |
| Compatibility checks | [Verification results](shortlist/compatibility.json) |

## Prepare an accepted project

Pick a project ID from the shortlist index. The example below uses the first ranked project. It renders both formats from its accepted card and generates a build marker and starter smoke test.

```sh
python3 -m review export ranked-cross-dock-transfer-rehearsal ink \
  --preview --with-starter --output /tmp/cross-dock-ink
python3 -m review export ranked-cross-dock-transfer-rehearsal greenfield \
  --preview --with-starter --output /tmp/cross-dock-greenfield
```

For live runs, replace `--preview` with `--runtime path/to/runtime.json`. Copy the [Ink runtime example](shortlist/runtime/ink.example.json) or [Greenfield runtime example](shortlist/runtime/greenfield.example.json) to a local file and fill in the machine settings. Stage the starter and project assets on the selected runner. Ink uses the generated roadmap and Greenfield uses the generated project entry, idea file, and staged assets. Keep the validation plans and reference results outside the coding agent’s starter directory. Implement the validation plans as native Greenfield checks before running that pipeline.

The Cross-dock pilot includes [one first-session sample](../../examples/cross-dock/samples/) and its [separate reference result](../../examples/cross-dock/truth/).

To regenerate the draft input tree from the current accepted cards, choose a new output directory.

```sh
python3 -m review export-accepted --output /tmp/accepted-pipeline-inputs
```
