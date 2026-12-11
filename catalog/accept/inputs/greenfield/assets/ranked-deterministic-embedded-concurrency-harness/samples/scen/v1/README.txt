Scenario files from the 2024 bench scripts (format 1, before the priorities field existed).

  name        free text
  fw          build name (logger-fw/variants/<fw>.list)
  length_ms   run length in ms (last tick included)
  rtc         RTC at power-on, unix seconds (UTC)
  temp        initial TMP117 reading in 0.01 degC (480 = 4.80 degC)
  batt        initial battery in mV
  events      list of {"t": ms after power-on, "ev": "temp"|"button"|"adc"|"uart"|"power", "v": value}
              temp v = 0.01 degC, adc v = mV (DMA done), uart v = bytes (1 ms apart), power v = off time in ms

No priorities: the old bench runner treated every interrupt as equal, which is the NVIC reset state.
