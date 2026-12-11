/*
 * crc16.h - CRC-16/CCITT
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef CRC16_H
#define CRC16_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

uint16_t crc16_ccitt(const uint8_t *data, uint32_t length);

#endif /* CRC16_H */
