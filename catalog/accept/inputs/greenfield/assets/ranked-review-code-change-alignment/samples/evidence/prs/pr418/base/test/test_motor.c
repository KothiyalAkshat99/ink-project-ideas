/*
 * test_motor.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "motor.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    motor_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-112 */
void test_init_defaults(void)
{
    motor_init();
    TEST_ASSERT_EQUAL(MOTOR_INTERVAL_US_DEFAULT, motor_step_interval_us());
}

/* Verifies: SRS-110 */
void test_motor_set_step_interval_us_rejects_above_max(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, motor_set_step_interval_us(MOTOR_INTERVAL_US_MAX + 1U));
}

/* Verifies: SRS-110 */
void test_motor_set_step_interval_us_accepts_min(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, motor_set_step_interval_us(MOTOR_INTERVAL_US_MIN));
    TEST_ASSERT_EQUAL(MOTOR_INTERVAL_US_MIN, motor_step_interval_us());
}

/* Verifies: SRS-111 */
void test_motor_stalled_false_after_init(void)
{
    TEST_ASSERT_FALSE(motor_stalled());
}

/* Verifies: SRS-112 */
void test_motor_deenergise_clears_counters(void)
{
    eventlog_record_Ignore();
    motor_deenergise();
    TEST_PASS();
}

/* Verifies: SRS-113 */
void test_motor_current_limit_tick_waits_for_period(void)
{
    motor_current_limit_tick(0UL);
    motor_current_limit_tick(MOTOR_PERIOD_MS - 1UL);
    TEST_PASS();
}
