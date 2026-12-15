/*
 * bolus.c - bolus delivery
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "bolus.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define BOLUS_LIMIT_UL_DEFAULT 50000UL
#define BOLUS_LIMIT_UL_MIN     100UL
#define BOLUS_LIMIT_UL_MAX     50000UL
#define BOLUS_REQUESTS_MAX     60000U
#define BOLUS_PERIOD_MS        5UL

static uint32_t s_limit_ul = BOLUS_LIMIT_UL_DEFAULT;
static uint16_t s_given_ul = 0U;
static uint16_t s_requests = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * No bolus in progress.
 * Implements: SRS-066
 */
void bolus_init(void)
{
    s_limit_ul = BOLUS_LIMIT_UL_DEFAULT;
    s_given_ul = 0U;
    s_requests = 0U;
}

/*
 * Bolus limit from the drug library entry.
 * Implements: SRS-065, SRS-066
 */
pump_status_t bolus_set_limit_ul(uint32_t value)
{
    if ((value < BOLUS_LIMIT_UL_MIN) || (value > BOLUS_LIMIT_UL_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_limit_ul = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Operator bolus request in ul.
 * Implements: SRS-065
 */
void bolus_request(uint16_t sample)
{
    s_given_ul = (uint16_t)((((uint32_t)s_given_ul * 3U) + (uint32_t)sample) / 4U);
    s_requests = s_requests + 1U;
    if (s_requests > BOLUS_REQUESTS_MAX)
    {
        s_requests = BOLUS_REQUESTS_MAX;
    }
}

/*
 * Bolus volume at the limit.
 * Implements: SRS-065, SRS-066
 */
bool bolus_limit_reached(void)
{
    bool exceeded = false;

    if (s_given_ul >= s_limit_ul)
    {
        exceeded = true;
        alarm_raise(ALARM_BOLUS_LIMIT);
    }
    return exceeded;
}

/*
 * Cancel the running bolus.
 * Implements: SRS-066
 */
void bolus_cancel(void)
{
    s_given_ul = 0U;
    s_requests = 0U;
    eventlog_record(EVT_BOLUS_RESET, 0UL);
}
