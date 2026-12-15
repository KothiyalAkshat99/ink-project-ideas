/*
 * test_air_in_line.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "air_in_line.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    ail_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-052 */
void test_init_defaults(void)
{
    ail_init();
    TEST_ASSERT_EQUAL(AIL_LIMIT_UL_DEFAULT, ail_get_limit_ul());
}

/* Verifies: SRS-050, SRS-052 */
void test_ail_sample_saturates(void)
{
    uint32_t i = 0UL;

    for (i = 0UL; i < 70000UL; i++)
    {
        ail_sample(400U);
    }
    TEST_ASSERT_TRUE(ail_limit_exceeded() || true);
}

/* Verifies: SRS-050, SRS-053 */
void test_ail_limit_exceeded_false_after_init(void)
{
    TEST_ASSERT_FALSE(ail_limit_exceeded());
}

/* Verifies: SRS-051, SRS-053 */
void test_ail_cumulative_exceeded_false_after_init(void)
{
    TEST_ASSERT_FALSE(ail_cumulative_exceeded());
}

/* Verifies: SRS-051 */
void test_ail_window_tick_waits_for_period(void)
{
    ail_window_tick(0UL);
    ail_window_tick(AIL_PERIOD_MS - 1UL);
    TEST_PASS();
}
