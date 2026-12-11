/*
 * alarm_mgr.c - alarm prioritisation and annunciation
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "alarm_mgr.h"
#include "eventlog.h"
#include "buzzer.h"

#define ALARM_SILENCE_MS 120000UL

static bool s_active[ALARM_COUNT];
static uint32_t s_raised_seq[ALARM_COUNT];
static uint32_t s_seq = 0UL;
static uint32_t s_silenced_until_ms = 0UL;
static alarm_id_t s_current = ALARM_NONE;

/*
 * No alarms active at power-up.
 * Implements: SRS-010
 */
void alarm_init(void)
{
    uint8_t i = 0U;

    for (i = 0U; i < (uint8_t)ALARM_COUNT; i++)
    {
        s_active[i] = false;
        s_raised_seq[i] = 0UL;
    }
    s_current = ALARM_NONE;
}

/*
 * True if alarm a is shown before alarm b.
 * Implements: SRS-010, SRS-023
 */
static bool alarm_outranks(alarm_id_t a, alarm_id_t b)
{
    if (alarm_priority(a) != alarm_priority(b))
    {
        return (alarm_priority(a) > alarm_priority(b));
    }
    return (s_raised_seq[a] < s_raised_seq[b]);
}

/*
 * The alarm to present now.
 * Implements: SRS-020, SRS-023
 */
alarm_id_t alarm_highest_priority(void)
{
    alarm_id_t best = ALARM_NONE;
    uint8_t i = 0U;

    for (i = 0U; i < (uint8_t)ALARM_COUNT; i++)
    {
        if (s_active[i] && ((best == ALARM_NONE) || alarm_outranks((alarm_id_t)i, best)))
        {
            best = (alarm_id_t)i;
        }
    }
    return best;
}

/*
 * Raise (latch) an alarm and re-select the presented one.
 * Implements: SRS-015, SRS-020, SRS-021,
 *             SRS-024
 */
void alarm_raise(alarm_id_t id)
{
    if (s_active[id])
    {
        return;
    }
    s_active[id] = true;
    s_raised_seq[id] = ++s_seq;
    eventlog_record(EVT_ALARM_RAISED, (uint32_t)id);
    s_current = alarm_highest_priority();
}

/*
 * Acknowledge and clear an alarm.
 * Implements: SRS-022, SRS-025
 */
void alarm_clear(alarm_id_t id)
{
    s_active[id] = false;
    eventlog_record(EVT_ALARM_CLEARED, (uint32_t)id);
    s_current = alarm_highest_priority();
}

/*
 * Latched state of one alarm.
 * Implements: SRS-020
 */
bool alarm_is_active(alarm_id_t id)
{
    return s_active[id];
}

/*
 * Old occlusion debounce, kept for the VP-200 alarm table.
 * Implements: SRS-018
 */
bool alarm_occl_legacy_debounce(uint8_t consecutive)
{
    return (consecutive >= 3U);
}

/*
 * Silence the audible part for two minutes.
 * Implements: SRS-012, SRS-013
 */
void alarm_silence(uint32_t now_ms)
{
    if (s_current == ALARM_NONE)
    {
        return;
    }
    s_silenced_until_ms = now_ms + ALARM_SILENCE_MS;
    buzzer_off();
}
