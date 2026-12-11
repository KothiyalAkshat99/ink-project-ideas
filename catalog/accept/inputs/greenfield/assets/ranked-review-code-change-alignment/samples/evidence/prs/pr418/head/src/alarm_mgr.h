/*
 * alarm_mgr.h - alarm prioritisation and annunciation
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef ALARM_MGR_H
#define ALARM_MGR_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void alarm_init(void);
alarm_id_t alarm_highest_priority(void);
void alarm_raise(alarm_id_t id);
void alarm_clear(alarm_id_t id);
bool alarm_is_active(alarm_id_t id);
bool alarm_occl_legacy_debounce(uint8_t consecutive);
void alarm_silence(uint32_t now_ms);

#endif /* ALARM_MGR_H */
