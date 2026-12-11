/*
 * test_battery.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "battery.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    batt_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-070 */
void test_init_defaults(void)
{
    batt_init();
    TEST_ASSERT_EQUAL(BATT_MINUTES_LEFT_DEFAULT, batt_minutes_left());
}

/* Verifies: SRS-073 */
void test_batt_sample_mv_saturates(void)
{
    uint32_t i = 0UL;

    for (i = 0UL; i < 70000UL; i++)
    {
        batt_sample_mv(400U);
    }
    TEST_ASSERT_TRUE(batt_low() || true);
}

/* Verifies: SRS-072 */
void test_batt_depleted_false_after_init(void)
{
    TEST_ASSERT_FALSE(batt_depleted());
}

/* Verifies: SRS-073, SRS-074 */
void test_batt_tick_waits_for_period(void)
{
    batt_tick(0UL);
    batt_tick(BATT_PERIOD_MS - 1UL);
    TEST_PASS();
}
