# How we classify a generated file that differs between two builds

Compare the two copies of the same output path:

1. **identical** - same bytes.
2. **metadata** - the same once embedded build metadata is masked: the timestamp after `Generated on `
   (ISO 8601, e.g. 2026-03-03T02:09:47Z) and an absolute path after `source: ` (e.g. /var/ci/ws-7816/src/...).
   These are what break the remote cache without changing behaviour.
3. **formatting** - not metadata, but the same once metadata is masked, comments are removed (`//` to end of line
   in .hpp/.h/.cc/.cpp/.rs; `#` to end of line in .py/.csv/.yaml) and all whitespace is removed.
4. **content** - anything else. A content change needs a cause: changed inputs or a changed generator.

Report the strongest class (content over formatting over metadata).
