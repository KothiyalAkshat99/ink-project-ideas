# Newsroom system: wire import format (version 1)

The newsroom system imports wire stories from a watched folder (`outbox/`). One UTF-8 JSON file per story,
named `<AGENCY>_<item id>.json` (e.g. `KWS_KW0401.json`). Writing a newer version of a story replaces the file; the
newsroom system re-imports it. Write files atomically (temporary name, then rename): the importer picks up anything
that appears in the folder. Deleting a file pulls the story from the desks' queues.

| field | type | meaning |
|---|---|---|
| agency | string | agency code: KWS, NGS, OPX |
| item | string | the agency's item id |
| guid | string | the agency's global id (NewsML guid, or a made-up id for text wires) |
| version | integer | the agency's version |
| status | string | `usable` (only usable stories are written) |
| received | string | when it reached us, UTC, ISO 8601 with `Z` |
| versionCreated | string | the agency's time, UTC, ISO 8601 with `Z` |
| urgency | integer | 1 (flash) … 8 |
| slugline | string | |
| headline | string | plain text |
| byline | string | plain text, empty if none |
| dateline | string | place, upper case |
| subjects | array of string | IPTC Media Topic qcodes (`medtop:…`) |
| desk | string | target desk; `news` if not routed |
| body | array of string | paragraphs as plain text (no markup), in order |
| embargo | string or null | the embargo that applied, UTC, ISO 8601 with `Z` |
| correction | boolean | true if this version is a correction |
| edNote | string or null | the agency's note to editors |
| photos | array | `{ref, caption, credit}` for pictures belonging to the story (`ref` = picture guid) |

Unknown fields are ignored by the importer.
