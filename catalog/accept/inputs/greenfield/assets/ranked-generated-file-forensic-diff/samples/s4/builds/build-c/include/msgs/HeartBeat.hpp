// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/HeartBeat.yaml
#ifndef FERNMOOR_MSGS_HEARTBEAT_HPP
#define FERNMOOR_MSGS_HEARTBEAT_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct HeartBeat {
        int64_t stamp;
        uint16_t node_id;
        uint32_t uptime_s;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_HEARTBEAT_HPP
