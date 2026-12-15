/*
 * config_nv.h - non-volatile configuration
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef CONFIG_NV_H
#define CONFIG_NV_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void nv_init(void);
pump_status_t nv_set_version(uint16_t value);
uint16_t nv_version(void);
bool nv_crc_bad(void);
void nv_restore_defaults(void);
pump_status_t nv_save(const uint8_t *image, uint32_t length);

#endif /* CONFIG_NV_H */
