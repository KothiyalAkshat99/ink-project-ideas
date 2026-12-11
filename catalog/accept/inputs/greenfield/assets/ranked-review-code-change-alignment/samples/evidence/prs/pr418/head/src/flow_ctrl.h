/*
 * flow_ctrl.h - delivery rate control
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef FLOW_CTRL_H
#define FLOW_CTRL_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

typedef enum
{
    FLOW_STOP_USER = 0,
    FLOW_STOP_OCCLUSION,
    FLOW_STOP_AIR,
    FLOW_STOP_DOOR,
    FLOW_STOP_BATTERY,
    FLOW_STOP_VTBI_DONE
} flow_stop_reason_t;

void flow_ctrl_init(void);
pump_status_t flow_ctrl_set_rate(uint16_t rate_x10);
uint16_t flow_ctrl_rate_ml_h(void);
bool flow_ctrl_low_rate_mode(void);
uint32_t flow_ctrl_step_interval_us(uint16_t rate_x10);
pump_status_t flow_ctrl_start(void);
void flow_ctrl_stop(flow_stop_reason_t reason);

#endif /* FLOW_CTRL_H */
