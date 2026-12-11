/*
 * fake_pressure.h - host fake for the pressure sensor (unit tests only)
 */
#ifndef FAKE_PRESSURE_H
#define FAKE_PRESSURE_H

#include <stdint.h>

void fake_pressure_reset(void);
void fake_pressure_set_mmhg(uint16_t mmhg);

#endif /* FAKE_PRESSURE_H */
