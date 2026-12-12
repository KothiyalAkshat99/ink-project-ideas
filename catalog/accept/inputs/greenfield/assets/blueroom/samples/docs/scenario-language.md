# Scenario language (draft, Dana's notes)

    scenario <name> v<version>
    actor <name> = user(dept=<d>) | user(any) | workstation(site=..., not=...)
    step <n> "<name>" at day <d> HH:MM..HH:MM | after <min>..<max>
      <type> <field>=<value> ... [after <min>..<max>] [repeat <n> every <min>[..<max>]]

Each event line is one injected event (repeat n = n events), labelled with the scenario and step; `after` offsets
are from the previous event (or step); durations in s/m/h. `{n4}`, `{b64}`, `{rand30..48}` are random fillers.
Packs: a folder of scenarios; from v2 a PACK file (name, version, requires, changes). See scenarios/pack-v1, pack-v2.
