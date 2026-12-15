/*
 * display.c - main display
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "display.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define DISP_DIM_AFTER_S_DEFAULT 60U
#define DISP_DIM_AFTER_S_MIN     10U
#define DISP_DIM_AFTER_S_MAX     600U
#define DISP_FRAMES_MAX          60000U
#define DISP_PERIOD_MS           20UL

static uint16_t s_dim_after_s = DISP_DIM_AFTER_S_DEFAULT;
static uint16_t s_idle_s = 0U;
static uint16_t s_frames = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Blank screen, full brightness.
 * Implements: SRS-093
 */
void disp_init(void)
{
    s_dim_after_s = DISP_DIM_AFTER_S_DEFAULT;
    s_idle_s = 0U;
    s_frames = 0U;
}

/*
 * Dim timeout.
 * Implements: SRS-094
 */
pump_status_t disp_set_dim_after_s(uint16_t value)
{
    if ((value < DISP_DIM_AFTER_S_MIN) || (value > DISP_DIM_AFTER_S_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_dim_after_s = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Key press: restore brightness.
 * Implements: SRS-094
 */
void disp_on_key(void)
{
    s_idle_s = 0U;
    s_frames = 0U;
    eventlog_record(EVT_DISP_RESET, 0UL);
}

/*
 * Idle long enough to dim.
 * Implements: SRS-094
 */
bool disp_should_dim(void)
{
    bool exceeded = false;

    if (s_idle_s >= s_dim_after_s)
    {
        exceeded = true;
        alarm_raise(ALARM_DISP_LIMIT);
    }
    return exceeded;
}

/*
 * Redraw rate, VTBI and volume infused.
 * Implements: SRS-092, SRS-093
 */
void disp_refresh(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < DISP_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_frames = s_frames + 1U;
}
