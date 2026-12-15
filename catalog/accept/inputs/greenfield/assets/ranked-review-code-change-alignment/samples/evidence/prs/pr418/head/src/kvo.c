/*
 * kvo.c - keep-vein-open
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "kvo.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define KVO_RATE_X10_DEFAULT 10U
#define KVO_RATE_X10_MIN     1U
#define KVO_RATE_X10_MAX     10U
#define KVO_TICKS_MAX        60000U
#define KVO_PERIOD_MS        5UL

static uint16_t s_rate_x10 = KVO_RATE_X10_DEFAULT;
static uint16_t s_entered = 0U;
static uint16_t s_ticks = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * KVO off.
 * Implements: SRS-067
 */
void kvo_init(void)
{
    s_rate_x10 = KVO_RATE_X10_DEFAULT;
    s_entered = 0U;
    s_ticks = 0U;
}

/*
 * KVO rate, at most 1 ml/h.
 * Implements: SRS-067
 */
pump_status_t kvo_set_rate_x10(uint16_t value)
{
    if ((value < KVO_RATE_X10_MIN) || (value > KVO_RATE_X10_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_rate_x10 = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * KVO rate in use.
 * Implements: SRS-067
 */
uint16_t kvo_rate_x10(void)
{
    return s_rate_x10;
}

/*
 * Enter KVO at the end of the VTBI.
 * Implements: SRS-062, SRS-067
 */
void kvo_enter(uint16_t sample)
{
    s_entered = (uint16_t)((((uint32_t)s_entered * 3U) + (uint32_t)sample) / 4U);
    s_ticks = s_ticks + 1U;
    if (s_ticks > KVO_TICKS_MAX)
    {
        s_ticks = KVO_TICKS_MAX;
    }
}

/*
 * KVO delivery tick.
 * Implements: SRS-062
 */
void kvo_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < KVO_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_ticks = s_ticks + 1U;
}
