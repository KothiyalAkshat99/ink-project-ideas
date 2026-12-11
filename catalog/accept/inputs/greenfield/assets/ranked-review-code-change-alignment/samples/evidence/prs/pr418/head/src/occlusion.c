/*
 * occlusion.c - downstream occlusion detection
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "occlusion.h"
#include "pressure.h"
#include "alarm_mgr.h"
#include "eventlog.h"
#include "flow_ctrl.h"

#define OCCL_DEFAULT_THRESHOLD_MMHG 300U
#define OCCL_MIN_THRESHOLD_MMHG     100U
#define OCCL_MAX_THRESHOLD_MMHG     900U
#define OCCL_CONFIRM_SAMPLES        4U

static uint16_t s_threshold_mmhg = OCCL_DEFAULT_THRESHOLD_MMHG;
static uint16_t s_baseline_mmhg = 0U;
static bool s_baseline_valid = false;
static uint8_t s_over_count = 0U;
static occl_state_t s_state = OCCL_STATE_IDLE;

/*
 * Reset the occlusion monitor to its power-up state.
 * Implements: SRS-042, SRS-043
 */
void occl_init(void)
{
    s_threshold_mmhg = OCCL_DEFAULT_THRESHOLD_MMHG;
    s_baseline_mmhg = 0U;
    s_baseline_valid = false;
    s_over_count = 0U;
    s_state = OCCL_STATE_IDLE;
}

/*
 * Set the downstream occlusion alarm threshold in mmHg.
 * Implements: SRS-041, SRS-042
 */
pump_status_t occl_set_threshold(uint16_t mmhg)
{
    if ((mmhg < OCCL_MIN_THRESHOLD_MMHG) || (mmhg > OCCL_MAX_THRESHOLD_MMHG))
    {
        return PUMP_ERR_RANGE;
    }
    s_threshold_mmhg = mmhg;
    return PUMP_OK;
}

/*
 * Threshold in use, for the pressure screen.
 * Implements: SRS-048
 */
uint16_t occl_get_threshold(void)
{
    return s_threshold_mmhg;
}

/*
 * Take a new pressure baseline (start of delivery, after a door close).
 * Implements: SRS-043, SRS-045
 */
void occl_reset_baseline(void)
{
    s_baseline_mmhg = pressure_read_mmhg();
    s_baseline_valid = true;
    s_over_count = 0U;
}

/*
 * Called every 20 ms from the delivery loop.
 * Confirms an occlusion after OCCL_CONFIRM_SAMPLES samples over the threshold.
 * Implements: SRS-040, SRS-041, SRS-045
 */
occl_state_t occl_evaluate(void)
{
    uint16_t now_mmhg = pressure_filtered_mmhg();
    uint16_t delta = 0U;

    if (!s_baseline_valid)
    {
        occl_reset_baseline();
        return s_state;
    }
    if (now_mmhg > s_baseline_mmhg)
    {
        delta = (uint16_t)(now_mmhg - s_baseline_mmhg);
    }
    if (delta >= s_threshold_mmhg)
    {
        s_over_count++;
    }
    else
    {
        s_over_count = 0U;
    }
    if (s_over_count >= OCCL_CONFIRM_SAMPLES)
    {
        s_state = OCCL_STATE_ALARM;
        flow_ctrl_stop(FLOW_STOP_OCCLUSION);
        alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    }
    return s_state;
}

/*
 * Current monitor state; an acknowledged alarm returns the monitor to idle (CR-2304).
 * Implements: SRS-040, SRS-041
 */
occl_state_t occl_get_state(void)
{
    if ((s_state == OCCL_STATE_ALARM) && !alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM))
    {
        s_state = OCCL_STATE_IDLE;
    }
    return s_state;
}

/*
 * Door opened: the line may have been re-seated, so the baseline is no longer valid.
 * Implements: SRS-047
 */
void occl_on_door_open(void)
{
    s_baseline_valid = false;
    s_over_count = 0U;
    eventlog_record(EVT_OCCL_BASELINE_DISCARDED, 0UL);
}
