# Estates energy team - method notes for AHU heat-recovery studies

Kept by A. Nowak, Energy Engineer, Estates & Facilities. Rev. 3, January 2025. These are the conventions the team
uses so that studies can be compared; consultants' reports are re-run on these before the capital panel sees them.

## Trend data
- BMS exports are Trend 963 point logs (one CSV per point, header block, then `Date,Time,Value`, dd/mm/yyyy,
  **local time** Europe/London, no offset written) or, for plant on the new Tridium JACE controllers, Niagara history
  exports (`Timestamp,Trend Flags,Status,Value`, the unit written after each value, GMT/BST suffix).
- Readings are instantaneous. Points log at different intervals (5 min, 15 min, or on change of value with a heartbeat).
- To put points side by side we use a **15-minute grid** (on the quarter hour). Each grid slot takes the **latest
  reading at or before the slot time, provided it is no older than 60 minutes**; otherwise the slot has no value.
- Niagara rows whose status is anything but `{ok}` are not readings.
- Airflow is used in m3/h (1 l/s = 3.6 m3/h). Temperatures in °C, humidity in %RH.

## Energy
- Air density fixed at **1.2 kg/m3**; specific heat **1.006 kJ/kgK**; latent heat **2501 kJ/kg**.
- Heating coil load (kW) = 1.2 × 1.006 × supply m3/h / 3600 × max(0, SAT − 1.0 − OAT). The supply fan sits after
  the coil and adds 1.0 K, so off-coil temperature is SAT − 1.0. All theatre AHUs are full fresh air.
- Humidification: supply is held at no less than 40 %RH at 19 °C (moisture content w_set). Humidifier load (kW) =
  1.2 × 2501 × supply m3/h / 3600 × max(0, w_set − w_outdoor).
- Psychrometrics at 1013.25 hPa: saturation pressure (hPa) = 6.112 × exp(17.62 T / (243.12 + T)) (Magnus, WMO
  coefficients, used over water below 0 °C too); w = 0.621945 × pw / (p − pw); pw = RH/100 × psat.
- Energy per slot = kW × 0.25 h. A day is a **local calendar day** (so 30 March has 92 slots and 26 October 100).
  Daily totals add up the slots that have a value; we always report how many slots that was.
- Gas: AMR exports are uncorrected m3 per half hour. kWh = m3 × 1.02264 × CV / 3.6 with the day's calorific value
  (MJ/m3). Seasonal boiler efficiency for the theatre block: **0.86**.

## Heat recovery options
- Effectiveness is on the smaller of the two air volumes (EN 308 convention): recovered heat (kW) = ε × 1.2 × 1.006 ×
  min(supply, extract) m3/h / 3600 × max(0, EAT − OAT), **capped at the coil load** of that slot (recovery never
  replaces cooling, and we do not count heat the coil would not have supplied).
- Plate exchanger: sensible only. Thermal wheel: sensible ε_s, plus moisture transfer ε_l × 1.2 × min(supply, extract)
  / 3600 × max(0, w_extract − w_outdoor), capped at the humidifier load of that slot (×2501 for kW).
- Run-around coil: supply-side effectiveness ε = (T_after_coil − OAT) / (EAT − OAT) on the supply volume.
- Gas saved = heat saved / 0.86. Humidifiers are electric steam (1 kWh electricity per kWh latent).

## Seasons
Heating season 1 October - 30 April; shoulder months May and September; summer June - August.
