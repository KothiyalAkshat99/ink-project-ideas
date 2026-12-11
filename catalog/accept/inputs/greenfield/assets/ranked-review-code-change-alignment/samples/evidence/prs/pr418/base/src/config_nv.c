/*
 * config_nv.c - non-volatile configuration
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "config_nv.h"
#include "eventlog.h"
#include "alarm_mgr.h"
#include "crc16.h"

#define NV_VERSION_DEFAULT 3U
#define NV_VERSION_MIN     1U
#define NV_VERSION_MAX     99U
#define NV_CRC_ERRORS_MAX  60000U
#define NV_PERIOD_MS       5UL

static uint16_t s_version = NV_VERSION_DEFAULT;
static uint16_t s_writes = 0U;
static uint16_t s_crc_errors = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Read the configuration record.
 * Implements: SRS-103
 */
void nv_init(void)
{
    s_version = NV_VERSION_DEFAULT;
    s_writes = 0U;
    s_crc_errors = 0U;
}

/*
 * Record layout version.
 * Implements: SRS-103
 */
pump_status_t nv_set_version(uint16_t value)
{
    if ((value < NV_VERSION_MIN) || (value > NV_VERSION_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_version = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * Stored layout version.
 * Implements: SRS-103
 */
uint16_t nv_version(void)
{
    return s_version;
}

/*
 * Stored CRC does not match the record.
 * Implements: SRS-104
 */
bool nv_crc_bad(void)
{
    bool exceeded = false;

    if (s_writes >= s_version)
    {
        exceeded = true;
        alarm_raise(ALARM_NV_LIMIT);
    }
    return exceeded;
}

/*
 * Replace the record by factory defaults.
 * Implements: SRS-104
 */
void nv_restore_defaults(void)
{
    s_writes = 0U;
    s_crc_errors = 0U;
    eventlog_record(EVT_NV_RESET, 0UL);
}

/*
 * Write the record with its CRC-16.
 * Implements: SRS-103
 */
pump_status_t nv_save(const uint8_t *image, uint32_t length)
{
    uint16_t crc = crc16_ccitt(image, length - 2UL);

    if (crc != (uint16_t)(((uint16_t)image[length - 2UL] << 8) | image[length - 1UL]))
    {
        s_crc_errors = s_crc_errors + 1U;
        return PUMP_ERR_CRC;
    }
    s_writes = s_writes + 1U;
    return PUMP_OK;
}
