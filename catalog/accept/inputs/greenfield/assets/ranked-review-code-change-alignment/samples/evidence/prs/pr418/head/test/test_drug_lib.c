/*
 * test_drug_lib.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "drug_lib.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    druglib_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-080 */
void test_init_defaults(void)
{
    druglib_init();
    TEST_ASSERT_EQUAL(DRUGLIB_ENTRIES_DEFAULT, druglib_entries());
}

/* Verifies: SRS-080 */
void test_druglib_set_entries_rejects_above_max(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, druglib_set_entries(DRUGLIB_ENTRIES_MAX + 1U));
}

/* Verifies: SRS-080 */
void test_druglib_set_entries_accepts_min(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, druglib_set_entries(DRUGLIB_ENTRIES_MIN));
    TEST_ASSERT_EQUAL(DRUGLIB_ENTRIES_MIN, druglib_entries());
}

/* Verifies: SRS-081 */
void test_druglib_over_hard_limit_false_after_init(void)
{
    TEST_ASSERT_FALSE(druglib_over_hard_limit());
}

/* Verifies: SRS-082 */
void test_druglib_over_soft_limit_false_after_init(void)
{
    TEST_ASSERT_FALSE(druglib_over_soft_limit());
}

/* Verifies: SRS-084, SRS-083 */
void test_druglib_load_rejects_bad_crc(void)
{
    const uint8_t image[4] = {0x01U, 0x02U, 0x00U, 0x00U};

    TEST_ASSERT_EQUAL(PUMP_ERR_CRC, druglib_load(image, 4UL));
}
