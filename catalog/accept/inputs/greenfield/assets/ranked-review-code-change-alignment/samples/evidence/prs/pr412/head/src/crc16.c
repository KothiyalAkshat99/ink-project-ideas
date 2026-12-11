/*
 * crc16.c - CRC-16/CCITT
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "crc16.h"


/*
 * CRC-16, polynomial 0x1021, initial value 0xFFFF.
 * Implements: SRS-105, SRS-002
 */
uint16_t crc16_ccitt(const uint8_t *data, uint32_t length)
{
    uint16_t crc = 0xFFFFU;
    uint32_t i = 0UL;
    uint8_t bit = 0U;

    for (i = 0UL; i < length; i++)
    {
        crc ^= (uint16_t)((uint16_t)data[i] << 8);
        for (bit = 0U; bit < 8U; bit++)
        {
            crc = ((crc & 0x8000U) != 0U) ? (uint16_t)((crc << 1) ^ 0x1021U) : (uint16_t)(crc << 1);
        }
    }
    return crc;
}
