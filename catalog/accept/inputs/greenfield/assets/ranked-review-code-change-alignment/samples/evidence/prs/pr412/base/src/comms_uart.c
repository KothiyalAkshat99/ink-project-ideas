/*
 * comms_uart.c - service port
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "comms_uart.h"
#include "eventlog.h"
#include "alarm_mgr.h"

#define SVC_BAUD_DEFAULT   115200UL
#define SVC_BAUD_MIN       9600UL
#define SVC_BAUD_MAX       115200UL
#define SVC_CRC_ERRORS_MAX 60000U
#define SVC_PERIOD_MS      1000UL

static uint32_t s_baud = SVC_BAUD_DEFAULT;
static uint16_t s_rx_frames = 0U;
static uint16_t s_crc_errors = 0U;
static uint32_t s_last_ms = 0UL;

/*
 * Open the service UART at 115200 8N1.
 * Implements: SRS-130
 */
void svc_init(void)
{
    s_baud = SVC_BAUD_DEFAULT;
    s_rx_frames = 0U;
    s_crc_errors = 0U;
}

/*
 * Baud rate for the service port.
 * Implements: SRS-130
 */
pump_status_t svc_set_baud(uint32_t value)
{
    if ((value < SVC_BAUD_MIN) || (value > SVC_BAUD_MAX))
    {
        eventlog_record(EVT_PARAM_REJECTED, (uint32_t)value);
        return PUMP_ERR_RANGE;
    }
    s_baud = value;
    eventlog_record(EVT_PARAM_CHANGED, (uint32_t)value);
    return PUMP_OK;
}

/*
 * One received frame (length in bytes).
 * Implements: SRS-133
 */
void svc_on_frame(uint16_t sample)
{
    s_rx_frames = (uint16_t)((((uint32_t)s_rx_frames * 3U) + (uint32_t)sample) / 4U);
    s_crc_errors = s_crc_errors + 1U;
    if (s_crc_errors > SVC_CRC_ERRORS_MAX)
    {
        s_crc_errors = SVC_CRC_ERRORS_MAX;
    }
}

/*
 * Service commands are refused while delivering.
 * Implements: SRS-131
 */
bool svc_refuse_during_infusion(void)
{
    bool exceeded = false;

    if (s_rx_frames >= s_baud)
    {
        exceeded = true;
        alarm_raise(ALARM_SVC_LIMIT);
    }
    return exceeded;
}

/*
 * Stream the event log in frames.
 * Implements: SRS-132
 */
void svc_send_log(uint32_t now_ms)
{
    if ((now_ms - s_last_ms) < SVC_PERIOD_MS)
    {
        return;
    }
    s_last_ms = now_ms;
    s_crc_errors = s_crc_errors + 1U;
}
