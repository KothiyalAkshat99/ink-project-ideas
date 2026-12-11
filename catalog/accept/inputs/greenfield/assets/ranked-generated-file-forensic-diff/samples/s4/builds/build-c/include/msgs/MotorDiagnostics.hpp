// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/MotorDiagnostics.yaml
#ifndef FERNMOOR_MSGS_MOTORDIAGNOSTICS_HPP
#define FERNMOOR_MSGS_MOTORDIAGNOSTICS_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct MotorDiagnostics {
        int64_t stamp;
        uint8_t joint_id;
        float winding_temp_c;
        float bus_voltage;
        uint32_t error_code;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_MOTORDIAGNOSTICS_HPP
