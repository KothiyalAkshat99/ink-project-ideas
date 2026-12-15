# Accepted pipeline shortlist

This folder contains the cards that are ready to run (listed in the [branch README](../../README.md)). Each card has ten milestones and a build marker, and its project ID is its filename without `.json`.

| Contents | Path |
| --- | --- |
| Shortlist by rank and project ID | [Shortlist index](shortlist/index.json) |
| Ink roadmap JSON | [Ink drafts](inputs/ink/) |
| Greenfield idea Markdown and session plans | [Greenfield ideas](inputs/greenfield/ideas/) |
| Samples, truth, generators and manifests | [Assets](inputs/greenfield/assets/) |
| Executable check specs and adapters | [Checks](inputs/greenfield/checks/) |
| Fixture descriptions and expected outcomes | [Validation plans](inputs/validation/) |
| Compatibility checks | [Verification results](shortlist/compatibility.json) from the original 200-card shortlist |

## Prepare an accepted project

Pick a project ID from the shortlist index. The example below uses `ranked-large-file-removal-simulator`. It renders both formats from its accepted card and generates a build marker and starter smoke test.

```sh
python3 -m review export ranked-large-file-removal-simulator ink \
  --preview --with-starter --output /tmp/ranked-large-file-removal-simulator-ink
python3 -m review export ranked-large-file-removal-simulator greenfield \
  --preview --with-starter --output /tmp/ranked-large-file-removal-simulator-greenfield
```

For live runs, replace `--preview` with `--runtime path/to/runtime.json`. Copy the [Ink runtime example](shortlist/runtime/ink.example.json) or [Greenfield runtime example](shortlist/runtime/greenfield.example.json) to a local file and fill in the machine settings. Stage the starter and project assets on the selected runner. Ink uses the generated roadmap and Greenfield uses the generated project entry, idea file, and staged assets. Keep the validation plans and reference results outside the coding agent’s starter directory. The native Greenfield checks are in `inputs/greenfield/checks/`.

`export-accepted` renders draft idea files from the cards. Never write its output over `inputs/`: the enriched idea files there are the current versions.

To regenerate the draft input tree from the current accepted cards, choose a new output directory.

```sh
python3 -m review export-accepted --output /tmp/accepted-pipeline-inputs
```
