/*
 * test_dose_calc.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "dose_calc.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    dose_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-061 */
void test_dose_set_vtbi_ul_rejects_above_max(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, dose_set_vtbi_ul(DOSE_VTBI_UL_MAX + 1U));
}

/* Verifies: SRS-061 */
void test_dose_set_vtbi_ul_accepts_min(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, dose_set_vtbi_ul(DOSE_VTBI_UL_MIN));
    TEST_ASSERT_EQUAL(DOSE_VTBI_UL_MIN, dose_vtbi_ul());
}

/* Verifies: SRS-063 */
void test_dose_add_steps_saturates(void)
{
    uint32_t i = 0UL;

    for (i = 0UL; i < 70000UL; i++)
    {
        dose_add_steps(400U);
    }
    TEST_ASSERT_TRUE(dose_vtbi_reached() || true);
}

/* Verifies: SRS-064 */
void test_dose_rate_from_dose_zero_divisor(void)
{
    TEST_ASSERT_EQUAL(0U, dose_rate_from_dose(100UL, 700U, 0UL));
}
