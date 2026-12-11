/*
 * air_in_line.h - air-in-line detection
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef AIR_IN_LINE_H
#define AIR_IN_LINE_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void ail_init(void);
pump_status_t ail_set_limit_ul(uint16_t value);
uint16_t ail_get_limit_ul(void);
void ail_sample(uint16_t sample);
bool ail_limit_exceeded(void);
bool ail_cumulative_exceeded(void);
void ail_window_tick(uint32_t now_ms);

#endif /* AIR_IN_LINE_H */
