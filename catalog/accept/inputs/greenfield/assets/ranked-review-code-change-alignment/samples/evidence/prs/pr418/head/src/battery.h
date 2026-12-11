/*
 * battery.h - battery monitoring
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef BATTERY_H
#define BATTERY_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void batt_init(void);
pump_status_t batt_set_minutes_left(uint16_t value);
uint16_t batt_minutes_left(void);
void batt_sample_mv(uint16_t sample);
bool batt_low(void);
bool batt_depleted(void);
void batt_tick(uint32_t now_ms);

#endif /* BATTERY_H */
