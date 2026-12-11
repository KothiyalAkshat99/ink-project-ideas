/*
 * test_pressure.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "pressure.h"
#include "fake_adc.h"

void setUp(void)
{
    pressure_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-049 */
void test_init_defaults(void)
{
    pressure_filter_sample(0U);
    TEST_ASSERT_EQUAL_UINT16(0U, pressure_filtered_mmhg());
}

/* Verifies: SRS-049 */
void test_counts_to_mmhg_clamps_negative(void)
{
    TEST_ASSERT_EQUAL_UINT16(0U, pressure_counts_to_mmhg(0U));
}

/* Verifies: SRS-049 */
void test_filter_settles_within_2s(void)
{
    uint8_t i = 0U;

    for (i = 0U; i < 100U; i++)
    {
        pressure_filter_sample(1000U);
    }
    TEST_ASSERT_UINT16_WITHIN(5U, pressure_counts_to_mmhg(1000U), pressure_filtered_mmhg());
}

/* Verifies: SRS-004 */
void test_calibrate_zero_rejects_high_reading(void)
{
    fake_adc_set(ADC_CH_PRESSURE, 900U);
    TEST_ASSERT_EQUAL(PUMP_ERR_SENSOR, pressure_calibrate_zero());
}
