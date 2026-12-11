/*
 * watchdog.h - window watchdog
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef WATCHDOG_H
#define WATCHDOG_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void wdg_init(void);
void wdg_service(uint16_t sample);
bool wdg_window_ok(void);
void wdg_tick(uint32_t now_ms);

#endif /* WATCHDOG_H */
