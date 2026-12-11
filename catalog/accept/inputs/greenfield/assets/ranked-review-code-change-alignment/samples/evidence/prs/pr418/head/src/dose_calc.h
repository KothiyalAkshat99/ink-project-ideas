/*
 * dose_calc.h - dose, VTBI and time remaining
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef DOSE_CALC_H
#define DOSE_CALC_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

void dose_init(void);
pump_status_t dose_set_vtbi_ul(uint32_t value);
uint32_t dose_vtbi_ul(void);
void dose_add_steps(uint16_t sample);
bool dose_vtbi_reached(void);
uint32_t dose_time_remaining_s(uint16_t rate_x10);
uint16_t dose_rate_from_dose(uint32_t dose_ug_kg_min, uint16_t weight_kg_x10, uint32_t conc_ug_ml);

#endif /* DOSE_CALC_H */
