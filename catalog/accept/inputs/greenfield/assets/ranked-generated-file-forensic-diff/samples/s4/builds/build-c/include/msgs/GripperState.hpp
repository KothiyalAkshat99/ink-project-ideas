// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/GripperState.yaml
#ifndef FERNMOOR_MSGS_GRIPPERSTATE_HPP
#define FERNMOOR_MSGS_GRIPPERSTATE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    enum class Mode : uint8_t {
        CLOSING = 0,
        FAULT = 1,
        HOLDING = 2,
        IDLE = 3,
        OPENING = 4,
    };

    struct GripperState {
        int64_t stamp;
        float width_mm;
        Mode mode;
        bool object_held;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_GRIPPERSTATE_HPP
