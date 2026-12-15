/*
 * kvo.h - keep-vein-open
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef KVO_H
#define KVO_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void kvo_init(void);
pump_status_t kvo_set_rate_x10(uint16_t value);
uint16_t kvo_rate_x10(void);
void kvo_enter(uint16_t sample);
void kvo_tick(uint32_t now_ms);

#endif /* KVO_H */
