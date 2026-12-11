/*
 * motor.h - stepper motor drive
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef MOTOR_H
#define MOTOR_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void motor_init(void);
pump_status_t motor_set_step_interval_us(uint32_t value);
uint32_t motor_step_interval_us(void);
void motor_on_step(uint16_t sample);
bool motor_stalled(void);
void motor_deenergise(void);
void motor_current_limit_tick(uint32_t now_ms);

#endif /* MOTOR_H */
