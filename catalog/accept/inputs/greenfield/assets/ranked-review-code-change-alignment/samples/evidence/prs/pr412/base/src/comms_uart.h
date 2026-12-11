/*
 * comms_uart.h - service port
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef COMMS_UART_H
#define COMMS_UART_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void svc_init(void);
pump_status_t svc_set_baud(uint32_t value);
void svc_on_frame(uint16_t sample);
bool svc_refuse_during_infusion(void);
void svc_send_log(uint32_t now_ms);

#endif /* COMMS_UART_H */
