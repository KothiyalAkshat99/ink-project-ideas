/*
 * selftest.h - power-on self-check
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef SELFTEST_H
#define SELFTEST_H

#include <stdint.h>
#include <stdbool.h>
#include "pump_types.h"

typedef enum
{
    SELFTEST_PASS = 0,
    SELFTEST_FAIL
} selftest_result_t;

selftest_result_t selftest_program_crc(void);
selftest_result_t selftest_audible(void);
selftest_result_t selftest_occlusion_sensor(void);
selftest_result_t selftest_watchdog(void);
selftest_result_t selftest_run_all(void);

#endif /* SELFTEST_H */
