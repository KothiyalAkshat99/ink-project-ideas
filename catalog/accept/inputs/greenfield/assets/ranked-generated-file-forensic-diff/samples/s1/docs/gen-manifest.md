# gen-manifest.json (build tooling team, schema fernmoor.gen-manifest/1)

CI writes `gen-manifest.json` at the root of every build tree, next to the generated outputs.

- `build_id`, `source_rev` (git commit of r4-codegen the build used; `working-tree` for local builds),
  `workspace` (CI checkout directory), `finished_at` (UTC).
- `artifacts`: one entry per generated output file:
  - `output`: path relative to the build tree root.
  - `generator`: `{name, version}` - msggen, paramgen, msgbind (tools/ in r4-codegen) or protoc.
  - `inputs`: `[{path, sha256}]` - source paths relative to the r4-codegen checkout. Some emitters write them as
    `./proto/x.proto`; it is the same file as `proto/x.proto`. A path starting with `$BUILD/` is another generated
    output in the same build tree (msgbind reads the generated headers).
  - `command`: argv as run from the r4-codegen checkout; `$BUILD` is the build tree root.
  - `stage`: 1 for generators that read sources only, 2 for generators that read stage-1 outputs.
  - `output_sha256`: sha256 of the output as written.
  - `cache_hit` (warm builds only): true when the output came from the remote cache instead of running the generator.
- Everything under `include/`, `params/`, `gen/` and `bindings/` is generated. Other files in a build tree
  (CMakeCache.txt, build.ninja, obj/) are not generated code.
