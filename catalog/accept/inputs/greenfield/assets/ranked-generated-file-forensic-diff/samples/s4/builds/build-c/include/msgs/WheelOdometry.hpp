// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/WheelOdometry.yaml
#ifndef FERNMOOR_MSGS_WHEELODOMETRY_HPP
#define FERNMOOR_MSGS_WHEELODOMETRY_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct WheelOdometry {
        int64_t stamp;
        int64_t left_ticks;
        int64_t right_ticks;
        float dt_s;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_WHEELODOMETRY_HPP
