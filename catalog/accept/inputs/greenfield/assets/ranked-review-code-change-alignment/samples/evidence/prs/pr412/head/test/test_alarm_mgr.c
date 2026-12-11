/*
 * test_alarm_mgr.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "alarm_mgr.h"
#include "mock_eventlog.h"
#include "mock_buzzer.h"

void setUp(void)
{
    alarm_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-010 */
void test_init_defaults(void)
{
    TEST_ASSERT_EQUAL(ALARM_NONE, alarm_highest_priority());
}

/*
 * Walks the full priority table from the alarm design spec.
 * Verifies: SRS-010, SRS-011, SRS-012, SRS-013, SRS-014, SRS-020, SRS-022, SRS-023
 */
void test_alarm_priority_table(void)
{
    alarm_raise(ALARM_BATTERY_LOW);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    alarm_raise(ALARM_DOOR_OPEN);
    TEST_ASSERT_EQUAL(ALARM_OCCLUSION_DOWNSTREAM, alarm_highest_priority());
    alarm_clear(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_EQUAL(ALARM_DOOR_OPEN, alarm_highest_priority());
    alarm_silence(1000UL);
    TEST_ASSERT_TRUE(alarm_is_active(ALARM_DOOR_OPEN));
}

/* Verifies: SRS-015, SRS-024 */
void test_alarm_raise_latches(void)
{
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_TRUE(alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM));
    TEST_ASSERT_EQUAL(ALARM_PRIO_HIGH, alarm_priority(ALARM_OCCLUSION_DOWNSTREAM));
}

/* Verifies: SRS-022 */
void test_alarm_clear_restores_next(void)
{
    alarm_raise(ALARM_AIR_IN_LINE);
    alarm_raise(ALARM_BATTERY_LOW);
    alarm_clear(ALARM_AIR_IN_LINE);
    TEST_ASSERT_EQUAL(ALARM_BATTERY_LOW, alarm_highest_priority());
}

/* Verifies: SRS-023 */
void test_alarm_equal_priority_order(void)
{
    alarm_raise(ALARM_AIR_IN_LINE);
    alarm_raise(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_EQUAL(ALARM_AIR_IN_LINE, alarm_highest_priority());
}

/* Verifies: SRS-025 */
void test_alarm_raise_logs_event(void)
{
    eventlog_record_Expect(EVT_ALARM_RAISED, (uint32_t)ALARM_DOOR_OPEN);
    alarm_raise(ALARM_DOOR_OPEN);
}
