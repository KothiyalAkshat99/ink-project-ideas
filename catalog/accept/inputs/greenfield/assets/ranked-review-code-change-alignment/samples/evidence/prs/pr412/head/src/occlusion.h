/*
 * occlusion.h - downstream occlusion detection
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef OCCLUSION_H
#define OCCLUSION_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

typedef enum
{
    OCCL_STATE_IDLE = 0,
    OCCL_STATE_MONITORING,
    OCCL_STATE_ALARM
} occl_state_t;

void occl_init(void);
pump_status_t occl_set_threshold(uint16_t mmhg);
uint16_t occl_get_threshold(void);
void occl_reset_baseline(void);
occl_state_t occl_evaluate(void);
uint32_t occl_low_rate_window_ms(uint16_t rate_ml_h);
occl_state_t occl_get_state(void);
void occl_on_door_open(void);

#endif /* OCCLUSION_H */
