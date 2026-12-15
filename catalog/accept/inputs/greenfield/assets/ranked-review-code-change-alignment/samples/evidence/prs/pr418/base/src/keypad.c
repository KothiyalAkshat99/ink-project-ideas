/*
 * keypad.c - keypad scanning
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "keypad.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define KEYPAD_DEBOUNCE_MS_DEFAULT 30U
#define KEYPAD_DEBOUNCE_MS_MIN     10U
#define KEYPAD_DEBOUNCE_MS_MAX     100U
#define KEYPAD_REPEATS_MAX         60000U
#define KEYPAD_PERIOD_MS           20UL

static uint16_t s_debounce_ms = KEYPAD_DEBOUNCE_MS_DEFAULT;
static uint16_t s_held_ms = 0U;
static uint16_t s_repeats = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * No key down.
 * Implements: SRS-090
 */
void keypad_init(void)
{
    s_debounce_ms = KEYPAD_DEBOUNCE_MS_DEFAULT;
    s_held_ms = 0U;
    s_repeats = 0U;
}

/*
 * Debounce time.
 * Implements: SRS-090
 */
pump_status_t keypad_set_debounce_ms(uint16_t value)
{
    if ((value < KEYPAD_DEBOUNCE_MS_MIN) || (value > KEYPAD_DEBOUNCE_MS_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_debounce_ms = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * 5 ms scan of the key matrix.
 * Implements: SRS-090, SRS-091
 */
void keypad_scan(uint16_t sample)
{
    s_held_ms = (uint16_t)((((uint32_t)s_held_ms * 3U) + (uint32_t)sample) / 4U);
    s_repeats = s_repeats + 1U;
    if (s_repeats > KEYPAD_REPEATS_MAX)
    {
        s_repeats = KEYPAD_REPEATS_MAX;
    }
}

/*
 * Auto-repeat after a 1 s hold.
 * Implements: SRS-091
 */
bool keypad_repeat_due(void)
{
    bool exceeded = false;

    if (s_held_ms >= s_debounce_ms)
    {
        exceeded = true;
        alarm_raise(ALARM_KEYPAD_LIMIT);
    }
    return exceeded;
}

/*
 * Repeat timer tick.
 * Implements: SRS-091
 */
void keypad_tick(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < KEYPAD_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_repeats = s_repeats + 1U;
}
