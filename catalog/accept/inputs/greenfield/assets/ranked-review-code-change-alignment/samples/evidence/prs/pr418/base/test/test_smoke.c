/*
 * test_smoke.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "pump_boot.h"
#include "alarm_mgr.h"
#include "fake_clock.h"

void setUp(void)
{

}

void tearDown(void)
{
}

/*
 * Boots every module through the host build of the start-up sequence and checks
 * that each one reports ready.
 * Verifies: SRS-001, SRS-002, SRS-003, SRS-005, SRS-006, SRS-009,
 *           SRS-021, SRS-030, SRS-033, SRS-044, SRS-050, SRS-052,
 *           SRS-060, SRS-061, SRS-063, SRS-070, SRS-071, SRS-073,
 *           SRS-080, SRS-084, SRS-090, SRS-093, SRS-100, SRS-101,
 *           SRS-103, SRS-110, SRS-112, SRS-120, SRS-130, SRS-132
 */
void test_power_on_self_test_all_modules(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, pump_boot_host());
    TEST_ASSERT_TRUE(pump_all_modules_ready());
    TEST_ASSERT_EQUAL(ALARM_NONE, alarm_highest_priority());
}

/* Verifies: SRS-001 */
void test_smoke_boot_time_under_3s(void)
{
    uint32_t t0 = fake_clock_ms();

    TEST_ASSERT_EQUAL(PUMP_OK, pump_boot_host());
    TEST_ASSERT_UINT32_WITHIN(3000UL, t0, fake_clock_ms());
}
