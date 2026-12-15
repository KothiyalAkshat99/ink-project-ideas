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
#define OCCL_LOW_RATE_LIMIT_ML_H      5U
#define OCCL_LOW_RATE_CONFIRM_SAMPLES 2U
#define OCCL_LOW_RATE_VOLUME_UL      250UL
#define OCCL_LOW_RATE_MAX_WINDOW_MS   900000UL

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
    eventlog_record(EVT_OCCL_THRESHOLD_SET, (uint32_t)mmhg);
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
    s_baseline_mmhg = pressure_filtered_mmhg();
    s_baseline_valid = true;
    s_over_count = 0U;
    s_state = OCCL_STATE_MONITORING;
}

/*
 * Called every 20 ms from the delivery loop.
 * Confirms an occlusion after OCCL_CONFIRM_SAMPLES samples over the threshold,
 * or OCCL_LOW_RATE_CONFIRM_SAMPLES below 5 ml/h (CR-2291).
 * Implements: SRS-040, SRS-041, SRS-045
 */
occl_state_t occl_evaluate(void)
{
    uint16_t now_mmhg = pressure_filtered_mmhg();
    uint16_t delta = 0U;
    uint8_t confirm = OCCL_CONFIRM_SAMPLES;

    if (!s_baseline_valid)
    {
        occl_reset_baseline();
        return s_state;
    }
    if (now_mmhg > s_baseline_mmhg)
    {
        delta = (uint16_t)(now_mmhg - s_baseline_mmhg);
    }
    if (flow_ctrl_rate_ml_h() < OCCL_LOW_RATE_LIMIT_ML_H)
    {
        confirm = OCCL_LOW_RATE_CONFIRM_SAMPLES;
    }
    if (delta >= s_threshold_mmhg)
    {
        s_over_count++;
    }
    else
    {
        s_over_count = 0U;
    }
    if (delta > (uint16_t)(3U * s_threshold_mmhg))
    {
        s_over_count = confirm;
    }
    if (s_over_count >= confirm)
    {
        s_state = OCCL_STATE_ALARM;
        flow_ctrl_stop(FLOW_STOP_OCCLUSION);
        alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    }
    return s_state;
}

/*
 * Clamp a rate to the range the low-rate window is defined for.
 */
static uint16_t occl_clamp_rate(uint16_t rate_ml_h)
{
    if (rate_ml_h > OCCL_LOW_RATE_LIMIT_ML_H)
    {
        return OCCL_LOW_RATE_LIMIT_ML_H;
    }
    return rate_ml_h;
}

/*
 * Longest time to wait for the line pressure to build at a low rate (CR-2291).
 * Implements: SRS-046, SRS-146
 */
uint32_t occl_low_rate_window_ms(uint16_t rate_ml_h)
{
    uint32_t window_ms = OCCL_LOW_RATE_MAX_WINDOW_MS;

    if (rate_ml_h == 0U)
    {
        return window_ms;
    }
    window_ms = (OCCL_LOW_RATE_VOLUME_UL * 3600UL) / (uint32_t)occl_clamp_rate(rate_ml_h);
    if (window_ms > OCCL_LOW_RATE_MAX_WINDOW_MS)
    {
        window_ms = OCCL_LOW_RATE_MAX_WINDOW_MS;
    }
    return window_ms;
}

/*
 * Current monitor state.
 * Implements: SRS-040, SRS-041
 */
occl_state_t occl_get_state(void)
{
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
