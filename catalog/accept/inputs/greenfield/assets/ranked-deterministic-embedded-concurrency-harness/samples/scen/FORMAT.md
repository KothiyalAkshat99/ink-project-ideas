# Scenario files (format 2)

Written by hand or by `rtt2scen.py` from a field log. JSON, UTF-8.

```json
{
 "format": 2,
 "name": "bench_basic_0612",
 "firmware": "basic",                 # a build from logger-fw/variants/<name>.list
 "start_tick": 0,                     # optional: value of hal_tick() at power-on (default 0)
 "duration": "10min",                 # run until power-on + duration (that last tick included)
 "rtc_start": "2025-06-12T06:00:00Z", # RTC (UTC) at power-on
 "initial": {"temp_c": 4.80, "batt_mv": 3010},
 "priorities": "cube/logger_l476.ioc",  # optional: NVIC priorities from the CubeMX project (path from the project folder)
 "events": [ {"at": "00:01:01.250", "type": "button"}, ... ]
}
```

`at` is the time after power-on. Accepted forms: `HH:MM:SS.mmm` (or `HH:MM:SS`), `1500ms`, `4.5s`, `2min`, `3h`,
`1d`, or a plain integer number of milliseconds. Anything else is an error, and so is a time that is not a whole
millisecond. Events need not be in time order in the file (the converter appends); at the same time, file order wins.

| type | fields | means |
|---|---|---|
| `temp` | `temp_c` | the TMP117 reads this from now on (0.01 degC resolution) |
| `button` | | spot button pressed (EXTI0) |
| `dma_done` | `mv` | battery conversion finished with this value (DMA1 channel 1 interrupt) |
| `uart_rx` | `data`, optional `gap_ms` (default 1) | the docking station sends these bytes, one byte every `gap_ms` |
| `power_cut` | `off_ms` (default 500) | supply lost at this time, back after `off_ms` |

`initial.batt_mv` is what the ADC would read; the firmware only sees it after a `dma_done`.
