// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/ImuSample.yaml
#ifndef FERNMOOR_MSGS_IMUSAMPLE_HPP
#define FERNMOOR_MSGS_IMUSAMPLE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct ImuSample {
        int64_t stamp;
        float accel_x;
        float accel_y;
        float accel_z;
        float gyro_x;
        float gyro_y;
        float gyro_z;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_IMUSAMPLE_HPP
