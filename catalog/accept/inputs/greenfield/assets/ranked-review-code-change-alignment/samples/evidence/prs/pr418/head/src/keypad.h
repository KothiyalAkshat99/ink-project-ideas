/*
 * keypad.h - keypad scanning
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef KEYPAD_H
#define KEYPAD_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void keypad_init(void);
pump_status_t keypad_set_debounce_ms(uint16_t value);
void keypad_scan(uint16_t sample);
bool keypad_repeat_due(void);
void keypad_tick(uint32_t now_ms);

#endif /* KEYPAD_H */
