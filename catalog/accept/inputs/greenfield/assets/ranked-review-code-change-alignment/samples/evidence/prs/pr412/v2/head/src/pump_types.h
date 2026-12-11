/*
 * pump_types.h - shared types, status codes, alarm and event ids
 *
 * VP-300 pump firmware. Internal, controlled document: see the SDP for change control.
 */
#ifndef PUMP_TYPES_H
#define PUMP_TYPES_H

#include <stdint.h>

typedef enum
{
    PUMP_OK = 0,
    PUMP_ERR_RANGE,
    PUMP_ERR_STATE,
    PUMP_ERR_DOOR_OPEN,
    PUMP_ERR_SENSOR,
    PUMP_ERR_CRC
} pump_status_t;

typedef enum
{
    ALARM_OCCLUSION_DOWNSTREAM = 0,
    ALARM_AIR_IN_LINE,
    ALARM_DOOR_OPEN,
    ALARM_BATTERY_LOW,
    ALARM_BATTERY_DEPLETED,
    ALARM_AIL_LIMIT,
    ALARM_MOTOR_LIMIT,
    ALARM_DOSE_LIMIT,
    ALARM_BOLUS_LIMIT,
    ALARM_KVO_LIMIT,
    ALARM_DRUGLIB_LIMIT,
    ALARM_BATT_LIMIT,
    ALARM_KEYPAD_LIMIT,
    ALARM_DISP_LIMIT,
    ALARM_EVENTLOG_LIMIT,
    ALARM_NV_LIMIT,
    ALARM_WDG_LIMIT,
    ALARM_DOOR_LIMIT,
    ALARM_SVC_LIMIT,
    ALARM_COUNT,
    ALARM_NONE = 0xFF
} alarm_id_t;

typedef enum
{
    ALARM_PRIO_LOW = 1,
    ALARM_PRIO_MEDIUM,
    ALARM_PRIO_HIGH
} alarm_prio_t;

#define EVT_PARAM_CHANGED            0x0101U
#define EVT_PARAM_REJECTED           0x0102U
#define EVT_DELIVERY_STOPPED         0x0201U
#define EVT_ALARM_RAISED             0x0301U
#define EVT_ALARM_CLEARED            0x0302U
#define EVT_OCCL_BASELINE_DISCARDED  0x0401U
#define EVT_OCCL_THRESHOLD_SET       0x0402U
#define EVT_SELFTEST_DONE            0x0501U
#define EVT_SELFTEST_FAULT           0x0502U

#endif /* PUMP_TYPES_H */
