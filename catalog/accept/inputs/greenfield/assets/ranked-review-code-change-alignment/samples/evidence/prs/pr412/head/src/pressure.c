/*
 * pressure.c - downstream pressure sensor
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#include <stdint.h>
#include <stdbool.h>
#include "pressure.h"
#include "adc.h"

#define PRESSURE_MMHG_PER_COUNT_X100 23
#define PRESSURE_ZERO_MAX_COUNTS     400U

static uint16_t s_zero_counts = 0U;
static uint16_t s_filtered_mmhg = 0U;

/*
 * Clear the filter state.
 * Implements: SRS-049
 */
void pressure_init(void)
{
    s_zero_counts = 0U;
    s_filtered_mmhg = 0U;
}

/*
 * ADC counts to mmHg above the zero point.
 * Implements: SRS-049
 */
uint16_t pressure_counts_to_mmhg(uint16_t raw_counts)
{
    int32_t mmhg = (((int32_t)raw_counts - (int32_t)s_zero_counts) * PRESSURE_MMHG_PER_COUNT_X100) / 100;

    if (mmhg < 0)
    {
        mmhg = 0;
    }
    return (uint16_t)mmhg;
}

/*
 * IIR low-pass on the raw ADC sample (tau about 0.3 s at 50 Hz, faster settling for CR-2291).
 */
void pressure_filter_sample(uint16_t raw_counts)
{
    uint16_t mmhg = pressure_counts_to_mmhg(raw_counts);

    s_filtered_mmhg = (uint16_t)((((uint32_t)s_filtered_mmhg * 3U) + (uint32_t)mmhg) / 4U);
}

/*
 * Filtered downstream pressure.
 * Implements: SRS-049
 */
uint16_t pressure_filtered_mmhg(void)
{
    return s_filtered_mmhg;
}

/*
 * One unfiltered reading, for baselines and the self-check.
 * Implements: SRS-040
 */
uint16_t pressure_read_mmhg(void)
{
    return pressure_counts_to_mmhg(adc_read(ADC_CH_PRESSURE));
}

/*
 * Store the at-rest reading as the zero point.
 * Implements: SRS-004
 */
pump_status_t pressure_calibrate_zero(void)
{
    uint16_t counts = adc_read(ADC_CH_PRESSURE);

    if (counts > PRESSURE_ZERO_MAX_COUNTS)
    {
        return PUMP_ERR_SENSOR;
    }
    s_zero_counts = counts;
    return PUMP_OK;
}
