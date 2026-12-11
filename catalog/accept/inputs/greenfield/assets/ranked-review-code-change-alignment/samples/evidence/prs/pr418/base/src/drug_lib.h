/*
 * drug_lib.h - drug library limits
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef DRUG_LIB_H
#define DRUG_LIB_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void druglib_init(void);
pump_status_t druglib_set_entries(uint16_t value);
uint16_t druglib_entries(void);
bool druglib_over_hard_limit(void);
bool druglib_over_soft_limit(void);
pump_status_t druglib_load(const uint8_t *image, uint32_t length);

#endif /* DRUG_LIB_H */
