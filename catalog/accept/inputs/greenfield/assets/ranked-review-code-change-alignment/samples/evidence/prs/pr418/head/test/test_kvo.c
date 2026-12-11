/*
 * test_kvo.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "kvo.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    kvo_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-067 */
void test_init_defaults(void)
{
    kvo_init();
    TEST_ASSERT_EQUAL(KVO_RATE_X10_DEFAULT, kvo_rate_x10());
}

/* Verifies: SRS-062 */
void test_kvo_tick_waits_for_period(void)
{
    kvo_tick(0UL);
    kvo_tick(KVO_PERIOD_MS - 1UL);
    TEST_PASS();
}
