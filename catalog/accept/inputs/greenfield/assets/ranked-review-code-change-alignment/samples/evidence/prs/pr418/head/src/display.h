/*
 * display.h - main display
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef DISPLAY_H
#define DISPLAY_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void disp_init(void);
pump_status_t disp_set_dim_after_s(uint16_t value);
void disp_on_key(void);
bool disp_should_dim(void);
void disp_refresh(uint32_t now_ms);

#endif /* DISPLAY_H */
