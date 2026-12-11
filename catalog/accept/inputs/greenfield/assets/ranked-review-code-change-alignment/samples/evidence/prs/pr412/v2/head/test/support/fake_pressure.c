/*
 * fake_pressure.c - host fake for the pressure sensor (unit tests only)
 */
#include "fake_pressure.h"

static uint16_t s_fake_mmhg = 0U;

void fake_pressure_reset(void)
{
    s_fake_mmhg = 0U;
}

void fake_pressure_set_mmhg(uint16_t mmhg)
{
    s_fake_mmhg = mmhg;
}

uint16_t pressure_read_mmhg(void)
{
    return s_fake_mmhg;
}

uint16_t pressure_filtered_mmhg(void)
{
    return s_fake_mmhg;
}
