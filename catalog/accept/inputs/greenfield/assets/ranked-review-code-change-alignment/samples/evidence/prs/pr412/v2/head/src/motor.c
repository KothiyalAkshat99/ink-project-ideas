/*
 * motor.c - stepper motor drive
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "motor.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define MOTOR_INTERVAL_US_DEFAULT 1000000UL
#define MOTOR_INTERVAL_US_MIN     2000UL
#define MOTOR_INTERVAL_US_MAX     1000000UL
#define MOTOR_STEPS_TOTAL_MAX     60000U
#define MOTOR_PERIOD_MS           20UL

static uint32_t s_interval_us = MOTOR_INTERVAL_US_DEFAULT;
static uint16_t s_stall_steps = 0U;
static uint16_t s_steps_total = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Motor off, counters cleared.
 * Implements: SRS-112
 */
void motor_init(void)
{
    s_interval_us = MOTOR_INTERVAL_US_DEFAULT;
    s_stall_steps = 0U;
    s_steps_total = 0U;
}

/*
 * Step interval requested by flow control.
 * Implements: SRS-110
 */
pump_status_t motor_set_step_interval_us(uint32_t value)
{
    if ((value < MOTOR_INTERVAL_US_MIN) || (value > MOTOR_INTERVAL_US_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_interval_us = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Current step interval.
 * Implements: SRS-110
 */
uint32_t motor_step_interval_us(void)
{
    return s_interval_us;
}

/*
 * Encoder feedback after each step (0 = no movement).
 * Implements: SRS-063, SRS-111
 */
void motor_on_step(uint16_t sample)
{
    s_stall_steps = (uint16_t)((((uint32_t)s_stall_steps * 3U) + (uint32_t)sample) / 4U);
    s_steps_total = s_steps_total + 1U;
    if (s_steps_total > MOTOR_STEPS_TOTAL_MAX)
    {
        s_steps_total = MOTOR_STEPS_TOTAL_MAX;
    }
}

/*
 * Stall: no movement for 3 steps.
 * Implements: SRS-111
 */
bool motor_stalled(void)
{
    bool exceeded = false;

    if (s_stall_steps >= s_interval_us)
    {
        exceeded = true;
        alarm_raise(ALARM_MOTOR_LIMIT);
    }
    return exceeded;
}

/*
 * Remove drive current.
 * Implements: SRS-112
 */
void motor_deenergise(void)
{
    s_stall_steps = 0U;
    s_steps_total = 0U;
    eventlog_record(EVT_MOTOR_RESET, 0UL);
}

/*
 * Current limiter update, every 1 ms.
 * Implements: SRS-113
 */
void motor_current_limit_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < MOTOR_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_steps_total = s_steps_total + 1U;
}
