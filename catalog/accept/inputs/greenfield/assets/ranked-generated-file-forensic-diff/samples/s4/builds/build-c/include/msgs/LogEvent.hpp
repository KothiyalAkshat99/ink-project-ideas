// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/LogEvent.yaml
#ifndef FERNMOOR_MSGS_LOGEVENT_HPP
#define FERNMOOR_MSGS_LOGEVENT_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct LogEvent {
        int64_t stamp;
        uint16_t node_id;
        std::string text;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_LOGEVENT_HPP
