/*
 * test_occlusion.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "occlusion.h"
#include "alarm_mgr.h"
#include "flow_ctrl.h"
#include "fake_pressure.h"
#include "fake_flow.h"
#include "mock_eventlog.h"

void setUp(void)
{
    fake_pressure_reset();
    occl_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-042, SRS-043 */
void test_init_defaults(void)
{
    TEST_ASSERT_EQUAL_UINT16(300U, occl_get_threshold());
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());
}

/* Verifies: SRS-041 */
void test_occl_set_threshold_rejects_below_min(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, occl_set_threshold(99U));
    TEST_ASSERT_EQUAL_UINT16(300U, occl_get_threshold());
}

/* Verifies: SRS-041 */
void test_occl_set_threshold_accepts_range(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, occl_set_threshold(100U));
    TEST_ASSERT_EQUAL(PUMP_OK, occl_set_threshold(900U));
    TEST_ASSERT_EQUAL_UINT16(900U, occl_get_threshold());
}

/* Verifies: SRS-040, SRS-041 */
void test_occl_alarm_after_confirm_samples(void)
{
    fake_flow_set_rate_ml_h(25U);
    occl_set_threshold(300U);
    fake_pressure_set_mmhg(50U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(400U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_ALARM, occl_evaluate());
}

/* Verifies: SRS-040 */
void test_occl_no_alarm_below_threshold(void)
{
    fake_pressure_set_mmhg(50U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(300U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_evaluate());
}

/* Verifies: SRS-043 */
void test_occl_baseline_from_first_sample(void)
{
    fake_pressure_set_mmhg(120U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(400U);
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());
}

/* Verifies: SRS-047 */
void test_occl_baseline_after_door_open(void)
{
    fake_pressure_set_mmhg(80U);
    occl_reset_baseline();
    occl_on_door_open();
    fake_pressure_set_mmhg(500U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_IDLE, occl_get_state());
}

/* Verifies: SRS-040, SRS-022 */
void test_occl_state_after_alarm_clear(void)
{
    fake_pressure_set_mmhg(0U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(700U);
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    occl_evaluate();
    alarm_clear(ALARM_OCCLUSION_DOWNSTREAM);
    TEST_ASSERT_FALSE(alarm_is_active(ALARM_OCCLUSION_DOWNSTREAM));
}

/* Verifies: SRS-046 */
void test_occl_low_rate_window_at_1ml_h(void)
{
    TEST_ASSERT_EQUAL_UINT32(900000UL, occl_low_rate_window_ms(1U));
}

/* Verifies: SRS-041 */
void test_occl_spike_confirms_immediately(void)
{
    fake_pressure_set_mmhg(0U);
    occl_reset_baseline();
    fake_pressure_set_mmhg(1000U);
    occl_evaluate();
    TEST_ASSERT_EQUAL(OCCL_STATE_ALARM, occl_evaluate());
}
