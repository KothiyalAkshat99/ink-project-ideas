/*
 * eventlog.h - event log
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef EVENTLOG_H
#define EVENTLOG_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void eventlog_init(void);
pump_status_t eventlog_set_capacity(uint16_t value);
uint16_t eventlog_count(void);
void eventlog_record(uint16_t event_id, uint32_t value);
bool eventlog_full(void);
void eventlog_flush(uint32_t now_ms);

#endif /* EVENTLOG_H */
