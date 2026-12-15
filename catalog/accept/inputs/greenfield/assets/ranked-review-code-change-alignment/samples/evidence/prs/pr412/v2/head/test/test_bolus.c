/*
 * test_bolus.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "bolus.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    bolus_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-065, SRS-066 */
void test_bolus_limit_reached_false_after_init(void)
{
    TEST_ASSERT_FALSE(bolus_limit_reached());
}
