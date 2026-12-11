/*
 * door_sensor.h - door switch
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef DOOR_SENSOR_H
#define DOOR_SENSOR_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void door_init(void);
pump_status_t door_set_debounce_ms(uint16_t value);
bool door_is_open(void);
void door_sample(uint16_t sample);
void door_tick(uint32_t now_ms);

#endif /* DOOR_SENSOR_H */
