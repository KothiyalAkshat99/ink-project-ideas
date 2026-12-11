# chunkvault on-disk format (version 2)

Pieter's note from 2016, kept up to date by Bram. This is what `chunkvault` writes on the NAS under
`/tank/vaults/<name>/`. `rsync -a --exclude packs/` copies everything except the chunk data, which is all reclaim
ever needs. Everything is UTF-8 text with LF line endings unless said otherwise. Lines starting with `#` are comments.

## 1. Layout

    <vault>/VAULT              vault header (name, source share, chunker, compression)
    <vault>/catalog            one line per snapshot, in the order they were taken
    <vault>/chunks.idx         one line per stored chunk
    <vault>/manifests/<id>.mf  one manifest per snapshot
    <vault>/packs/             chunk data in pack files (not copied)

## 2. catalog

    <snapshot-id> <created> <kind> <parent>

- `snapshot-id` is `YYYY-MM-DD_HHMM` of the scheduled start (UTC). Manual runs use the minute they were started.
- `created` is the ISO 8601 UTC time the run finished writing its manifest.
- `kind` is `full` or `delta`; `parent` is the snapshot a delta is based on, `-` for a full.
- The catalog is the list of snapshots that exist. A run that crashes before its catalog line is written leaves no
  snapshot (but may leave chunks, see 4).

## 3. chunks.idx

    <sha256> <stored> <raw> <pack> <born>

- `sha256`: 64 lower-case hex digits, SHA-256 of the raw chunk. This is the chunk's identity.
- `stored`: bytes the chunk takes in its pack on disk (after zstd). `raw`: bytes before compression.
- `pack`: pack file the chunk lives in (`packs/<pack>.pk`). Packs are written per run, 32 chunks at most.
- `born`: the snapshot id of the run that first wrote the chunk.
- Lines are appended as runs write chunks. A run that retries after an I/O error can append the same line twice;
  the duplicate is harmless (same chunk, same pack).

## 4. Manifests (`manifests/<snapshot-id>.mf`)

Header, a `---` line, then the body.

    chunkvault-manifest 2
    snapshot <snapshot-id>
    created <ISO 8601 UTC>
    source <host>:<path of the share>
    kind full | delta
    parent <snapshot-id> | -
    files <n>                      (full)       or     changed <n> / removed <m>   (delta)
    ---

Body records:

    F <mode> <owner> <mtime> <size> <path>
    c <sha256>
    X <path>

- `F` starts a file: octal mode, owner user name, mtime (ISO 8601 UTC), size in bytes, then the path relative to the
  share root. The path runs to the end of the line and may contain spaces and any UTF-8 character except newline.
  Directories are not listed; a directory exists because files are under it.
- `c` lines that follow an `F` are that file's chunks, in order. The same chunk can appear more than once in one file
  (long zero runs in scans and Revit backups chunk to the same 128 MiB block). An empty file has no `c` lines.
- Files are listed in byte order of their path.
- A `full` manifest lists every file of the snapshot.
- A `delta` manifest (since chunkvault 2.3, `delta = nightly` in VAULT) lists only what changed since its `parent`:
  each `F` record adds the file or replaces the parent's record for that path completely; `X <path>` removes a path
  that the parent had. Everything else is as in the parent. The parent can itself be a delta; the chain always
  ends at a full manifest. A month's first run is always a full manifest.

## 5. Chunk sizes

Content-defined chunking: 16 MiB minimum, 48 MiB average, 128 MiB maximum. The last chunk of a file can be smaller,
and files under 24 MiB are one chunk. Compression is zstd level 6, per chunk; Revit and DWG compress well, PNG, JPG,
ZIP and MP4 hardly at all, zero blocks to almost nothing.

## 6. Pruning (for the record)

`chunkvault prune <id>` removes the catalog line and the manifest, then deletes every chunk whose last reference is
gone and rewrites packs that became mostly empty. Before 2.4 (fixed March 2025) prune forgot chunks that were only
referenced by the snapshot being pruned when that snapshot had been interrupted and resumed; those lines stay in
chunks.idx with nothing pointing at them.
