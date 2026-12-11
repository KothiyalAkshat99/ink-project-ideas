/*
 * battery.c - battery monitoring
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "battery.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define BATT_MINUTES_LEFT_DEFAULT 0U
#define BATT_MINUTES_LEFT_MIN     0U
#define BATT_MINUTES_LEFT_MAX     900U
#define BATT_SAMPLES_MAX          60000U
#define BATT_PERIOD_MS            20UL

static uint16_t s_minutes_left = BATT_MINUTES_LEFT_DEFAULT;
static uint16_t s_mv = 0U;
static uint16_t s_samples = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Unknown charge until the first sample.
 * Implements: SRS-070
 */
void batt_init(void)
{
    s_minutes_left = BATT_MINUTES_LEFT_DEFAULT;
    s_mv = 0U;
    s_samples = 0U;
}

/*
 * Fuel-gauge estimate in minutes.
 * Implements: SRS-070
 */
pump_status_t batt_set_minutes_left(uint16_t value)
{
    if ((value < BATT_MINUTES_LEFT_MIN) || (value > BATT_MINUTES_LEFT_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_minutes_left = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Remaining battery time.
 * Implements: SRS-070
 */
uint16_t batt_minutes_left(void)
{
    return s_minutes_left;
}

/*
 * 1 s voltage sample.
 * Implements: SRS-073
 */
void batt_sample_mv(uint16_t sample)
{
    s_mv = (uint16_t)((((uint32_t)s_mv * 3U) + (uint32_t)sample) / 4U);
    s_samples = s_samples + 1U;
    if (s_samples > BATT_SAMPLES_MAX)
    {
        s_samples = BATT_SAMPLES_MAX;
    }
}

/*
 * 30 minutes or less remaining.
 * Implements: SRS-071
 */
bool batt_low(void)
{
    bool exceeded = false;

    if (s_mv >= s_minutes_left)
    {
        exceeded = true;
        alarm_raise(ALARM_BATT_LIMIT);
    }
    return exceeded;
}

/*
 * 5 minutes or less remaining.
 * Implements: SRS-072
 */
bool batt_depleted(void)
{
    bool exceeded = false;

    if (s_samples >= s_minutes_left)
    {
        exceeded = true;
        alarm_raise(ALARM_BATT_LIMIT);
    }
    return exceeded;
}

/*
 * 1 s battery task.
 * Implements: SRS-073, SRS-074
 */
void batt_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < BATT_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_samples = s_samples + 1U;
}
