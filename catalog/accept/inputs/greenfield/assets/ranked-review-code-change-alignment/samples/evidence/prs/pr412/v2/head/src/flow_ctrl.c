/*
 * flow_ctrl.c - delivery rate control
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "flow_ctrl.h"
#include "motor.h"
#include "door_sensor.h"
#include "occlusion.h"
#include "eventlog.h"

#define FLOW_MIN_RATE_X10      1U
#define FLOW_MAX_RATE_X10      12000U
#define FLOW_LOW_RATE_ON_X10   50U
#define FLOW_LOW_RATE_PULSE_US 1000000UL
#define FLOW_UL_PER_STEP_X1000 12500UL
#define FLOW_LOW_RATE_OFF_X10   60U

static uint16_t s_rate_x10 = 0U;
static bool s_low_rate = false;
static bool s_running = false;

/*
 * Power-up state: stopped, no rate.
 * Implements: SRS-030
 */
void flow_ctrl_init(void)
{
    s_rate_x10 = 0U;
    s_low_rate = false;
    s_running = false;
}

/*
 * Set the delivery rate in 0.1 ml/h units.
 * Implements: SRS-030, SRS-032, SRS-036
 */
pump_status_t flow_ctrl_set_rate(uint16_t rate_x10)
{
    if ((rate_x10 < FLOW_MIN_RATE_X10) || (rate_x10 > FLOW_MAX_RATE_X10))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)rate_x10);
        return PUMP_ERR_RANGE;
    }
    s_rate_x10 = rate_x10;
    (void)flow_ctrl_low_rate_mode();
    motor_set_step_interval_us(flow_ctrl_step_interval_us(rate_x10));
    return PUMP_OK;
}

/*
 * Programmed rate, whole ml/h, rounded down.
 * Implements: SRS-033
 */
uint16_t flow_ctrl_rate_ml_h(void)
{
    return (uint16_t)(s_rate_x10 / 10U);
}

/*
 * Select low-rate stepping (1 s pulses) for slow rates, with hysteresis between 5 and 6 ml/h.
 * Implements: SRS-031 SRS-034
 */
bool flow_ctrl_low_rate_mode(void)
{
    if (s_rate_x10 < FLOW_LOW_RATE_ON_X10)
    {
        s_low_rate = true;
    }
    else if (s_rate_x10 > FLOW_LOW_RATE_OFF_X10)
    {
        s_low_rate = false;
    }
    else
    {
        /* between 5 and 6 ml/h: keep the current mode */
    }
    return s_low_rate;
}

/*
 * Motor step interval for a rate; fixed pulse in low-rate mode.
 * Implements: SRS-031, SRS-035
 */
uint32_t flow_ctrl_step_interval_us(uint16_t rate_x10)
{
    uint32_t interval_us = FLOW_LOW_RATE_PULSE_US;

    if (rate_x10 >= FLOW_LOW_RATE_ON_X10)
    {
        interval_us = (FLOW_UL_PER_STEP_X1000 * 36000UL) / (uint32_t)rate_x10;
    }
    return interval_us;
}

/*
 * Start delivery at the programmed rate.
 * Implements: SRS-036, SRS-122
 */
pump_status_t flow_ctrl_start(void)
{
    if (door_is_open())
    {
        return PUMP_ERR_DOOR_OPEN;
    }
    s_running = true;
    occl_reset_baseline();
    return PUMP_OK;
}

/*
 * Stop delivery and de-energise the motor.
 * Implements: SRS-040, SRS-112
 */
void flow_ctrl_stop(flow_stop_reason_t reason)
{
    s_running = false;
    motor_deenergise();
    eventlog_record(EVT_DELIVERY_STOPPED, (uint32_t)reason);
}
