/*
 * air_in_line.c - air-in-line detection
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "air_in_line.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define AIL_LIMIT_UL_DEFAULT  50U
#define AIL_LIMIT_UL_MIN      50U
#define AIL_LIMIT_UL_MAX      500U
#define AIL_CUMULATIVE_UL_MAX 60000U
#define AIL_PERIOD_MS         50UL

static uint16_t s_limit_ul = AIL_LIMIT_UL_DEFAULT;
static uint16_t s_bubble_ul = 0U;
static uint16_t s_cumulative_ul = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Clear the air counters.
 * Implements: SRS-052
 */
void ail_init(void)
{
    s_limit_ul = AIL_LIMIT_UL_DEFAULT;
    s_bubble_ul = 0U;
    s_cumulative_ul = 0U;
}

/*
 * Single-bubble alarm limit in ul.
 * Implements: SRS-054
 */
pump_status_t ail_set_limit_ul(uint16_t value)
{
    if ((value < AIL_LIMIT_UL_MIN) || (value > AIL_LIMIT_UL_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_limit_ul = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Configured single-bubble limit.
 * Implements: SRS-054
 */
uint16_t ail_get_limit_ul(void)
{
    return s_limit_ul;
}

/*
 * One 50 ms sensor sample (bubble size estimate in ul).
 * Implements: SRS-050, SRS-052
 */
void ail_sample(uint16_t sample)
{
    s_bubble_ul = (uint16_t)((((uint32_t)s_bubble_ul * 3U) + (uint32_t)sample) / 4U);
    s_cumulative_ul = s_cumulative_ul + 1U;
    if (s_cumulative_ul > AIL_CUMULATIVE_UL_MAX)
    {
        s_cumulative_ul = AIL_CUMULATIVE_UL_MAX;
    }
}

/*
 * Single bubble at or over the limit.
 * Implements: SRS-050, SRS-053
 */
bool ail_limit_exceeded(void)
{
    bool exceeded = false;

    if (s_bubble_ul >= s_limit_ul)
    {
        exceeded = true;
        alarm_raise(ALARM_AIL_LIMIT);
    }
    return exceeded;
}

/*
 * Cumulative air in the 15 min window over 1 ml.
 * Implements: SRS-051, SRS-053
 */
bool ail_cumulative_exceeded(void)
{
    bool exceeded = false;

    if (s_cumulative_ul >= s_limit_ul)
    {
        exceeded = true;
        alarm_raise(ALARM_AIL_LIMIT);
    }
    return exceeded;
}

/*
 * Slide the 15 min cumulative window.
 * Implements: SRS-051
 */
void ail_window_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < AIL_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_cumulative_ul = s_cumulative_ul + 1U;
}
