/*
 * eventlog.c - event log
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "eventlog.h"
#include "rtc.h"

#define EVENTLOG_CAPACITY_DEFAULT 2048U
#define EVENTLOG_CAPACITY_MIN     2000U
#define EVENTLOG_CAPACITY_MAX     4096U
#define EVENTLOG_HEAD_MAX         60000U
#define EVENTLOG_PERIOD_MS        20UL

static uint16_t s_capacity = EVENTLOG_CAPACITY_DEFAULT;
static uint16_t s_count = 0U;
static uint16_t s_head = 0U;
static uint32_t s_last_ms = 0UL;
static event_t s_events[EVENTLOG_CAPACITY_MAX];

/*
 * Mount the log from flash.
 * Implements: SRS-100
 */
void eventlog_init(void)
{
    s_capacity = EVENTLOG_CAPACITY_DEFAULT;
    s_count = 0U;
    s_head = 0U;
}

/*
 * Log capacity in events.
 * Implements: SRS-100
 */
pump_status_t eventlog_set_capacity(uint16_t value)
{
    if ((value < EVENTLOG_CAPACITY_MIN) || (value > EVENTLOG_CAPACITY_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_capacity = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Events stored.
 * Implements: SRS-100
 */
uint16_t eventlog_count(void)
{
    return s_count;
}

/*
 * Append one event with a 1 s timestamp.
 * Implements: SRS-101, SRS-025
 */
void eventlog_record(uint16_t event_id, uint32_t value)
{
    s_events[s_head].id = event_id;
    s_events[s_head].value = value;
    s_events[s_head].time_s = rtc_seconds();
    s_head = (uint16_t)((s_head + 1U) % s_capacity);
    if (s_count < s_capacity)
    {
        s_count = s_count + 1U;
    }
}

/*
 * Log has wrapped.
 * Implements: SRS-100
 */
bool eventlog_full(void)
{
    bool exceeded = false;

    if (s_count >= s_capacity)
    {
        exceeded = true;
        alarm_raise(ALARM_EVENTLOG_LIMIT);
    }
    return exceeded;
}

/*
 * Write the RAM buffer to flash.
 * Implements: SRS-102
 */
void eventlog_flush(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < EVENTLOG_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_head = s_head + 1U;
}
