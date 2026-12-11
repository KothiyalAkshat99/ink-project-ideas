/*
 * selftest.c - power-on self-check (target only, not in the host test build)
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "selftest.h"
#include "crc16.h"
#include "pressure.h"
#include "buzzer.h"
#include "watchdog.h"
#include "eventlog.h"

#define SELFTEST_OCCL_REST_MAX_MMHG 50U

extern const uint16_t g_image_crc;

/*
 * CRC-16 over the application image.
 * Implements: SRS-002
 */
selftest_result_t selftest_program_crc(void)
{
    if (crc16_ccitt(APP_IMAGE_START, APP_IMAGE_LENGTH) != g_image_crc)
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;
}

/*
 * Pulse the transducer and read back its current.
 * Implements: SRS-003
 */
selftest_result_t selftest_audible(void)
{
    buzzer_pulse(50U);
    if (buzzer_feedback_ma() < BUZZER_MIN_FEEDBACK_MA)
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;
}

/*
 * The downstream sensor must read near zero with no line pressure.
 * Implements: SRS-044
 */
selftest_result_t selftest_occlusion_sensor(void)
{
    uint16_t rest_mmhg = pressure_read_mmhg();

    if (rest_mmhg > SELFTEST_OCCL_REST_MAX_MMHG)
    {
        eventlog_record(EVT_SELFTEST_FAULT, (uint32_t)rest_mmhg);
        return SELFTEST_FAIL;
    }
    (void)pressure_calibrate_zero();
    return SELFTEST_PASS;
}

/*
 * Window watchdog reacts to a late service.
 * Implements: SRS-006, SRS-007
 */
selftest_result_t selftest_watchdog(void)
{
    if (!wdg_window_ok())
    {
        return SELFTEST_FAIL;
    }
    return SELFTEST_PASS;
}

/*
 * Run every stage; any failure leaves the pump in the safe state.
 * Implements: SRS-001, SRS-005, SRS-009
 */
selftest_result_t selftest_run_all(void)
{
    selftest_result_t result = SELFTEST_PASS;

    if ((selftest_program_crc() != SELFTEST_PASS) || (selftest_audible() != SELFTEST_PASS) ||
        (selftest_occlusion_sensor() != SELFTEST_PASS) || (selftest_watchdog() != SELFTEST_PASS))
    {
        result = SELFTEST_FAIL;
        pump_enter_safe_state();
    }
    eventlog_record(EVT_SELFTEST_DONE, (uint32_t)result);
    return result;
}
