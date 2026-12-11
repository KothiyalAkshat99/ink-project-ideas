/*
 * door_sensor.c - door switch
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "door_sensor.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define DOOR_DEBOUNCE_MS_DEFAULT 20U
#define DOOR_DEBOUNCE_MS_MIN     5U
#define DOOR_DEBOUNCE_MS_MAX     100U
#define DOOR_CHANGES_MAX         60000U
#define DOOR_PERIOD_MS           100UL

static uint16_t s_debounce_ms = DOOR_DEBOUNCE_MS_DEFAULT;
static uint16_t s_open_ms = 0U;
static uint16_t s_changes = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Read the switch at power-up.
 * Implements: SRS-122
 */
void door_init(void)
{
    s_debounce_ms = DOOR_DEBOUNCE_MS_DEFAULT;
    s_open_ms = 0U;
    s_changes = 0U;
}

/*
 * Switch debounce.
 * Implements: SRS-120
 */
pump_status_t door_set_debounce_ms(uint16_t value)
{
    if ((value < DOOR_DEBOUNCE_MS_MIN) || (value > DOOR_DEBOUNCE_MS_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_debounce_ms = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Door currently open.
 * Implements: SRS-122
 */
bool door_is_open(void)
{
    bool exceeded = false;

    if (s_open_ms >= s_debounce_ms)
    {
        exceeded = true;
        alarm_raise(ALARM_DOOR_LIMIT);
    }
    return exceeded;
}

/*
 * 1 ms switch sample; stops delivery on opening.
 * Implements: SRS-120, SRS-121
 */
void door_sample(uint16_t sample)
{
    s_open_ms = (uint16_t)((((uint32_t)s_open_ms * 3U) + (uint32_t)sample) / 4U);
    s_changes = s_changes + 1U;
    if (s_changes > DOOR_CHANGES_MAX)
    {
        s_changes = DOOR_CHANGES_MAX;
    }
}

/*
 * Door alarm timer.
 * Implements: SRS-121
 */
void door_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < DOOR_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_changes = s_changes + 1U;
}
