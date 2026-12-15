# Ready cards

Ideas from `cards/all` that are ready to run: all ten sessions open with one step and leave real work for later turns, the check specs validate, and the card imports into the live pipeline. Cards are added as they pass. **Ready: 1.**

"Ready" means checked on paper. These cards have not had an end-to-end run yet.

| Rank | Idea | Title |
| --- | --- | --- |
| 196 | `ranked-large-file-removal-simulator` | Large-file removal simulator |

Import one, from the pipeline folder:

```sh
python3 tools/import_card.py path/to/this/checkout <id>
```

- Work from one fixed commit of this branch, and do not re-import a card in the middle of its run.
- Libraries named in `deps_by_session` (`catalog/accept/inputs/greenfield/ideas/<id>.card.yaml`) are not in the assets. Put them on the machine before the session that needs them.
