// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/GripperCommand.yaml
#ifndef FERNMOOR_MSGS_GRIPPERCOMMAND_HPP
#define FERNMOOR_MSGS_GRIPPERCOMMAND_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct GripperCommand {
        int64_t stamp;
        float width_mm;
        float force_n;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_GRIPPERCOMMAND_HPP
