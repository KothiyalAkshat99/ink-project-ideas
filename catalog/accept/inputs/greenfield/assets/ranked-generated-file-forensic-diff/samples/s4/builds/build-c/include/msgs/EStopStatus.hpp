// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/EStopStatus.yaml
#ifndef FERNMOOR_MSGS_ESTOPSTATUS_HPP
#define FERNMOOR_MSGS_ESTOPSTATUS_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    enum class Source : uint8_t {
        BUMPER = 0,
        NONE = 1,
        PENDANT = 2,
        REMOTE = 3,
        SAFETY_PLC = 4,
    };

    struct EStopStatus {
        int64_t stamp;
        bool engaged;
        Source source;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_ESTOPSTATUS_HPP
