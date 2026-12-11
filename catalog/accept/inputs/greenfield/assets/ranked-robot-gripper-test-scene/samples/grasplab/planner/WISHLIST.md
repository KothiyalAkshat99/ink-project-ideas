# What the grasp-planner team needs from gripbench (Dominik, 2025-12-02)
- Link the contact model into our C++ tests without the CLI: one CMake target `gripbench::core`, headers under
  `include/gripbench/`.
- `gripbench/scene.hpp`: `gripbench::Scene gripbench::load_scene(const std::string& path);`
- `gripbench/simulate.hpp`: `gripbench::Result gripbench::simulate(const gripbench::Scene&);`
  with `result.first_contact_time()` (seconds), `result.push_mm()`, `result.slips()`.
- No exceptions escaping for a bad file: `load_scene` may throw `gripbench::SceneError` with the line number.
- Our example (planner_example.cpp) should build against it unchanged.
