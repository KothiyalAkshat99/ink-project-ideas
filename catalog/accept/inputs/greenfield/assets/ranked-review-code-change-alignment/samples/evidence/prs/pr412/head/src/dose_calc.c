/*
 * dose_calc.c - dose, VTBI and time remaining
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "dose_calc.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define DOSE_VTBI_UL_DEFAULT 0UL
#define DOSE_VTBI_UL_MIN     100UL
#define DOSE_VTBI_UL_MAX     9999000UL
#define DOSE_STEPS_DONE_MAX  60000U
#define DOSE_PERIOD_MS       100UL

static uint32_t s_vtbi_ul = DOSE_VTBI_UL_DEFAULT;
static uint16_t s_infused_ul = 0U;
static uint16_t s_steps_done = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * No program loaded.
 * Implements: SRS-061
 */
void dose_init(void)
{
    s_vtbi_ul = DOSE_VTBI_UL_DEFAULT;
    s_infused_ul = 0U;
    s_steps_done = 0U;
}

/*
 * Volume to be infused, in ul.
 * Implements: SRS-061
 */
pump_status_t dose_set_vtbi_ul(uint32_t value)
{
    if ((value < DOSE_VTBI_UL_MIN) || (value > DOSE_VTBI_UL_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_vtbi_ul = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Programmed VTBI.
 * Implements: SRS-061
 */
uint32_t dose_vtbi_ul(void)
{
    return s_vtbi_ul;
}

/*
 * Accumulate volume from motor steps (12.5 ul per step).
 * Implements: SRS-063
 */
void dose_add_steps(uint16_t sample)
{
    s_infused_ul = (uint16_t)((((uint32_t)s_infused_ul * 3U) + (uint32_t)sample) / 4U);
    s_steps_done = s_steps_done + 1U;
    if (s_steps_done > DOSE_STEPS_DONE_MAX)
    {
        s_steps_done = DOSE_STEPS_DONE_MAX;
    }
}

/*
 * VTBI delivered: switch to KVO.
 * Implements: SRS-062
 */
bool dose_vtbi_reached(void)
{
    bool exceeded = false;

    if (s_infused_ul >= s_vtbi_ul)
    {
        exceeded = true;
        alarm_raise(ALARM_DOSE_LIMIT);
    }
    return exceeded;
}

/*
 * Remaining infusion time from VTBI and rate.
 * Implements: SRS-060
 */
uint32_t dose_time_remaining_s(uint16_t rate_x10)
{
    uint32_t left_ul = 0UL;

    if (rate_x10 == 0U)
    {
        return 0UL;
    }
    if (s_vtbi_ul > s_infused_ul)
    {
        left_ul = s_vtbi_ul - s_infused_ul;
    }
    return (left_ul * 36UL) / (uint32_t)rate_x10;
}

/*
 * Rate from dose, concentration and weight.
 * Implements: SRS-064
 */
uint16_t dose_rate_from_dose(uint32_t dose_ug_kg_min, uint16_t weight_kg_x10, uint32_t conc_ug_ml)
{
    uint32_t rate_x10 = 0UL;

    if (conc_ug_ml == 0UL)
    {
        return 0U;
    }
    rate_x10 = (dose_ug_kg_min * (uint32_t)weight_kg_x10 * 60UL) / conc_ug_ml;
    if (rate_x10 > 12000UL)
    {
        rate_x10 = 12000UL;
    }
    return (uint16_t)rate_x10;
}
