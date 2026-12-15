/*
 * test_flow_ctrl.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "flow_ctrl.h"
#include "mock_motor.h"
#include "mock_eventlog.h"
#include "fake_door.h"
#include "mock_occlusion.h"

void setUp(void)
{
    flow_ctrl_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-032 */
void test_set_rate_rejects_zero(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, flow_ctrl_set_rate(0U));
}

/* Verifies: SRS-032 */
void test_set_rate_rejects_above_1200(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, flow_ctrl_set_rate(12001U));
}

/* Verifies: SRS-031 */
void test_low_rate_mode_below_5ml_h(void)
{
    flow_ctrl_set_rate(49U);
    TEST_ASSERT_TRUE(flow_ctrl_low_rate_mode());
    TEST_ASSERT_EQUAL_UINT32(1000000UL, flow_ctrl_step_interval_us(49U));
}

/* Verifies: SRS-034 */
void test_low_rate_mode_hysteresis(void)
{
    TEST_IGNORE_MESSAGE("needs the rig timing model, see CR-2240");
    flow_ctrl_set_rate(49U);
    flow_ctrl_set_rate(55U);
    TEST_ASSERT_TRUE(flow_ctrl_low_rate_mode());
}

/* Verifies: SRS-033 */
void test_rate_ml_h_rounds_down(void)
{
    flow_ctrl_set_rate(259U);
    TEST_ASSERT_EQUAL_UINT16(25U, flow_ctrl_rate_ml_h());
}

/* Verifies: SRS-122 */
void test_start_refused_with_door_open(void)
{
    fake_door_set_open(true);
    TEST_ASSERT_EQUAL(PUMP_ERR_DOOR_OPEN, flow_ctrl_start());
}

/* Verifies: SRS-112 */
void test_stop_deenergises_motor(void)
{
    motor_deenergise_Expect();
    eventlog_record_Ignore();
    flow_ctrl_stop(FLOW_STOP_USER);
}
