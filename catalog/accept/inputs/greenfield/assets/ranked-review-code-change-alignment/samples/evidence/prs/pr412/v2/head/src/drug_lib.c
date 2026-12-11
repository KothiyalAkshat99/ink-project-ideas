/*
 * drug_lib.c - drug library limits
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "drug_lib.h"
#include "eventlog.h"
#include "alarm_mgr.h"
#include "crc16.h"

#define DRUGLIB_ENTRIES_DEFAULT    0U
#define DRUGLIB_ENTRIES_MIN        1U
#define DRUGLIB_ENTRIES_MAX        500U
#define DRUGLIB_SOFT_LIMIT_X10_MAX 60000U
#define DRUGLIB_PERIOD_MS          1UL

static uint16_t s_entries = DRUGLIB_ENTRIES_DEFAULT;
static uint16_t s_hard_limit_x10 = 0U;
static uint16_t s_soft_limit_x10 = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Library not loaded.
 * Implements: SRS-080
 */
void druglib_init(void)
{
    s_entries = DRUGLIB_ENTRIES_DEFAULT;
    s_hard_limit_x10 = 0U;
    s_soft_limit_x10 = 0U;
}

/*
 * Number of entries after a load.
 * Implements: SRS-080
 */
pump_status_t druglib_set_entries(uint16_t value)
{
    if ((value < DRUGLIB_ENTRIES_MIN) || (value > DRUGLIB_ENTRIES_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_entries = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Loaded entry count.
 * Implements: SRS-080
 */
uint16_t druglib_entries(void)
{
    return s_entries;
}

/*
 * Rate over the hard limit of the selected drug.
 * Implements: SRS-081
 */
bool druglib_over_hard_limit(void)
{
    bool exceeded = false;

    if (s_hard_limit_x10 >= s_entries)
    {
        exceeded = true;
        alarm_raise(ALARM_DRUGLIB_LIMIT);
    }
    return exceeded;
}

/*
 * Rate over the soft limit of the selected drug.
 * Implements: SRS-082
 */
bool druglib_over_soft_limit(void)
{
    bool exceeded = false;

    if (s_soft_limit_x10 >= s_entries)
    {
        exceeded = true;
        alarm_raise(ALARM_DRUGLIB_LIMIT);
    }
    return exceeded;
}

/*
 * Load the library image after a CRC check.
 * Implements: SRS-084, SRS-083
 */
pump_status_t druglib_load(const uint8_t *image, uint32_t length)
{
    uint16_t crc = crc16_ccitt(image, length - 2UL);

    if (crc != (uint16_t)(((uint16_t)image[length - 2UL] << 8) | image[length - 1UL]))
    {
        s_soft_limit_x10 = s_soft_limit_x10 + 1U;
        return PUMP_ERR_CRC;
    }
    s_hard_limit_x10 = s_hard_limit_x10 + 1U;
    return PUMP_OK;
}
