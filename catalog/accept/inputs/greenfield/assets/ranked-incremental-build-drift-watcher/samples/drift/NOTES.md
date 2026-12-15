# CI build notes (rc7/rcd)

Kept by Marek. What the CI artefacts are and how the two build jobs differ.

## Jobs
- `build:clean`: docker runner (`rc-build-03`, `rc-build-05`), fresh clone every time, `GIT_CLEAN_FLAGS: -ffdx`,
  image `rc7-build:2026.11.2`, `cmake -G Ninja -DCMAKE_BUILD_TYPE=Release` then `ninja -j16`.
- `build:warm`: shell runner `rc-warm-01` (main) / `rc-warm-02` (release branches) with a persistent build dir
  (`GIT_STRATEGY: fetch`, no clean), image `rc7-build:2025.09.1`, `ninja -j8`. This is the one that ships to the
  cells because it is fast.
- nightly: scheduled pipeline on `rc-build-07`, clean, `-j6`, with `RC_ENABLE_TRACE=ON`.
- Both jobs use `GIT_CLONE_PATH: $CI_BUILDS_DIR/rc7/rcd`, so the source dir is always `/builds/rc7/rcd` and the
  build dir `/builds/rc7/rcd/build`.
- `SOURCE_DATE_EPOCH` is the commit time on main; the release runners do not set it yet (RC-2299).
- Linker flag `-Wl,--build-id=uuid` (the crash-report server keys on it), so every link gets a new build-id.
- The old image on the warm runners has a binutils without deterministic archives: `ar` writes real member
  timestamps, uid/gid and mode.

## What a build artefact contains
`ci/pack-artifacts.sh` copies from the build dir: `build-info.json` (written last), `.ninja_log`,
`ninja-graph.dot` (`ninja -t graph`), `ninja-deps.txt` (`ninja -t deps`), `generated/`, every `*.o` under
`CMakeFiles/`, the static libraries and the two executables `rcd` and `rctool`. Old pipelines were packed as
`*.tar.gz`; since December the upload job rsyncs the tree into the drift inbox on the build NAS as
`<pipeline>-<job>/`.

## Inbox
`/srv/drift/inbox` on the NAS; I copy what I need into `drift/` here. `history.txt` is
`git log --first-parent --format='%H %cI %s' main`, newest first.
