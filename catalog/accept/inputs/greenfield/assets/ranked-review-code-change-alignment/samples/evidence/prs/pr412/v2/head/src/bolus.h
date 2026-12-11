/*
 * bolus.h - bolus delivery
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef BOLUS_H
#define BOLUS_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void bolus_init(void);
pump_status_t bolus_set_limit_ul(uint32_t value);
void bolus_request(uint16_t sample);
bool bolus_limit_reached(void);
void bolus_cancel(void);

#endif /* BOLUS_H */
