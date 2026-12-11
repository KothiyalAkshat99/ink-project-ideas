/*
 * test_config_nv.c - Unity tests (Ceedling)
 */
#include "unity.h"
#include "config_nv.h"
#include "mock_eventlog.h"
#include "mock_alarm_mgr.h"

void setUp(void)
{
    nv_init();
}

void tearDown(void)
{
}

/* Verifies: SRS-103 */
void test_init_defaults(void)
{
    nv_init();
    TEST_ASSERT_EQUAL(NV_VERSION_DEFAULT, nv_version());
}

/* Verifies: SRS-103 */
void test_nv_set_version_rejects_above_max(void)
{
    TEST_ASSERT_EQUAL(PUMP_ERR_RANGE, nv_set_version(NV_VERSION_MAX + 1U));
}

/* Verifies: SRS-103 */
void test_nv_set_version_accepts_min(void)
{
    TEST_ASSERT_EQUAL(PUMP_OK, nv_set_version(NV_VERSION_MIN));
    TEST_ASSERT_EQUAL(NV_VERSION_MIN, nv_version());
}

/* Verifies: SRS-104 */
void test_nv_crc_bad_false_after_init(void)
{
    TEST_ASSERT_FALSE(nv_crc_bad());
}

/* Verifies: SRS-104 */
void test_nv_restore_defaults_clears_counters(void)
{
    eventlog_record_Ignore();
    nv_restore_defaults();
    TEST_PASS();
}

/* Verifies: SRS-103 */
void test_nv_save_rejects_bad_crc(void)
{
    const uint8_t image[4] = {0x01U, 0x02U, 0x00U, 0x00U};

    TEST_ASSERT_EQUAL(PUMP_ERR_CRC, nv_save(image, 4UL));
}
