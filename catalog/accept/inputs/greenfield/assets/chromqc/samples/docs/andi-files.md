# Chromatogram files (ANDI / AIA, what the CDS exports)

The chromatography data system exports each injection as an ANDI/AIA chromatography file (ASTM E1947), which is a
netCDF classic file: big-endian header with dimensions, global attributes and variables, then the data. Our exports:
- global attributes (text): sample_name, sample_type, injection_date_time_stamp, detector_unit (mAU),
  retention_unit (seconds), experiment_title (the batch), plus template bookkeeping;
- scalar float variables: actual_sampling_interval (s), actual_delay_time (s), actual_run_time_length (s),
  detector_maximum_value, detector_minimum_value;
- ordinate_values(point_number): float, the detector signal in mAU, one value per sampling interval.
Point i is at time actual_delay_time + i * actual_sampling_interval. The new HPLC-04 writes the 64-bit-offset
variant of the netCDF header (magic CDF 0x02) and is otherwise the same.

Peak table we want per injection: peak,rt_min,area,height - peaks in retention order, numbered from 1; rt in minutes
(3 decimals), area in mAU*s (2 decimals), height in mAU above the baseline (3 decimals). A peak counts when it is at least 0.02 mAU high and 0.10
mAU*s in area.
