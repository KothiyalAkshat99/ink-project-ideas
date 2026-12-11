/*
 * pressure.h - downstream pressure sensor
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef PRESSURE_H
#define PRESSURE_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void pressure_init(void);
uint16_t pressure_counts_to_mmhg(uint16_t raw_counts);
void pressure_filter_sample(uint16_t raw_counts);
uint16_t pressure_filtered_mmhg(void);
uint16_t pressure_read_mmhg(void);
pump_status_t pressure_calibrate_zero(void);

#endif /* PRESSURE_H */
