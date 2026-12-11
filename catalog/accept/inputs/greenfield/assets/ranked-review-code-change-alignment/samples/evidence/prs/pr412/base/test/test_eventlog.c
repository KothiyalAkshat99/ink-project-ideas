/*
 * test_eventlog.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "eventlog.h"
#include "fake_rtc.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    eventlog_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-100 */
void test_eventlog_set_capacity_rejects_above_max(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, eventlog_set_capacity(EVENTLOG_CAPACITY_MAX + 1U));
}

/* Verifies: SRS-101, SRS-025 */
void test_record_wraps_at_capacity(void)
{
    uint32_t i = 0UL;

    for (i = 0UL; i < 5000UL; i++)
    {
        eventlog_record(EVT_PARAM_CHANGED, i);
    }
    TEST_ASSERT_TRUE(eventlog_full());
}

/* Verifies: SRS-100 */
void test_eventlog_full_false_after_init(void)
{
    TEST_ASSERT_FALSE(eventlog_full());
}
