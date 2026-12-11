// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/MissionStatus.yaml
#ifndef FERNMOOR_MSGS_MISSIONSTATUS_HPP
#define FERNMOOR_MSGS_MISSIONSTATUS_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    enum class State : uint8_t {
        ABORTED = 0,
        FAILED = 1,
        PAUSED = 2,
        QUEUED = 3,
        RUNNING = 4,
        SUCCEEDED = 5,
    };

    struct MissionStatus {
        int64_t stamp;
        std::string mission_id;
        State state;
        float progress_pct;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_MISSIONSTATUS_HPP
