# hrcompare assets (ranked-heat-recovery-design-comparer): Aleksandra's ahu/ and gas/ folders

Everything is generated (own work, CC0). Kingsmead General Hospital, its trust, contractors and people are
fictional; MPRN and meter serial are made up. Trend 963 and Niagara (Tridium JACE) export layouts and the UK gas
conversion (× 1.02264 × CV / 3.6) are real conventions.

Regenerate everything (≈ 20 s, Python 3.10+ with numpy; deterministic, seeded):
```
python3 -I gen/make_assets.py --out .
```
The generator simulates a 2025 weather year and the theatre AHUs minute by minute (occupied 07:30-19:30 local on
weekdays, setback otherwise; SAT control, extract moisture gains varying by day), samples each point the way the
BMS logs it (5 min, 15 min at an offset, change of value with a 30-min heartbeat), writes the exports, then reads
them back with `gen/hrref.py` (the conventions in `gen/ESTATES_METHOD.md`, copied to `samples/ahu/`) to make truth.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/ahu/ESTATES_METHOD.md` | the team's conventions: grid/hold rule, ρ, cp, fan gain, EN 308, caps, gas, seasons | s1+ | hand-written | CC0 | 4 KB | copied from gen/ |
| `samples/ahu/AHU-T3_2025-01/AHU-T3_{OAT,OARH,SAT,EAT,EARH,SAF,EAF,HTV}.csv` | January Trend 963 exports; EAF in l/s; humidity COV-logged | s1-s4, s9 | generated | CC0 | 0.76 MB | make_assets.py |
| `samples/gas/theatre-block_HH_2025-01.csv` | AMR half-hourly uncorrected m3, daily CV | s2 | generated | CC0 | 16 KB | make_assets.py |
| `samples/ahu/AHU-T3_2025-02/` | February: EARH dead 10 Feb 08:00 - 19 Feb 08:00; OAT dropout 24 Feb 13:10-16:50 | s5 | generated | CC0 | 0.66 MB | make_assets.py |
| `samples/ahu/AHU-T1_trial_2025-03/` + `trial_note.txt` | run-around coil trial (true ε 0.47), pump tripped 8-10 Mar | s6 | generated | CC0 | 0.37 MB | make_assets.py |
| `samples/ahu/AHU-T3_2025/` (**not committed**) | full year, both clock changes in local time | s7, s10 | generated | CC0 | 8.6 MB | make_assets.py |
| `samples/ahu/AHU-T5_2025-02/` + `README_controls.txt` | Niagara export; SAF in l/s; SAT °C → °F after the 11 Feb swap; `{down}` rows at 0.0 | s8 | generated | CC0 | 0.57 MB | make_assets.py |
| `samples/ahu/sensor_accuracy_AHU-T3.csv` | standard uncertainties and calibration groups | s9 | hand-written | CC0 | 1 KB | make_assets.py |
| `check_inputs/AHU-T3_degF/` | 6-7 Jan with the EAT export header in degF (check-only) | s8 checks | generated | CC0 | 70 KB | make_assets.py |
| `truth/s1_grid_jan.csv` | the 2,976-slot grid | s1 | hrref.py | CC0 | 0.2 MB | make_assets.py |
| `truth/s2_daily_jan.csv`, `s3_plate_jan.csv`, `s4_wheel_jan.csv` | coil, gas, plate, wheel per day (+ totals) | s2-s4 | hrref.py | CC0 | 6 KB | make_assets.py |
| `truth/s5_wheel_feb.csv` | sensible, slots, latent low/high | s5 | hrref.py | CC0 | 2 KB | make_assets.py |
| `truth/s6_fit.csv`, `s6_test_week.csv` | ε (pump-off excluded, ΔT ≥ 5 K) and test week | s6 | hrref.py | CC0 | 1 KB | make_assets.py |
| `truth/s7_periods.csv`, `s7_dst_days.csv` | seasons; 92/100-slot days | s7, s10 | hrref.py | CC0 | 1 KB | make_assets.py |
| `truth/s8_daily_t5_feb.csv`, `s8_unit_changes.csv`, `s8_degf_plate.csv` | T5 per day, the unit change, degF check | s8 | hrref.py | CC0 | 2 KB | make_assets.py |
| `truth/s9_uncertainty_jan.csv`, `truth.json` | values and σ (shared vs independent calibration) | s9 | hrref.py | CC0 | 2 KB | make_assets.py |

Staging: `samples/ahu/` → project `ahu/` (each folder at its session), `samples/gas/` → `gas/`. `check_inputs/` and
`truth/` are never staged.
