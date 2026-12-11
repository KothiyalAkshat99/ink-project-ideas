// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/JointCommand.yaml
#ifndef FERNMOOR_MSGS_JOINTCOMMAND_HPP
#define FERNMOOR_MSGS_JOINTCOMMAND_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct JointCommand {
        int64_t stamp;
        uint8_t joint_id;
        double target_rad;
        double max_velocity_rps;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_JOINTCOMMAND_HPP
