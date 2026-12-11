// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/JointState.yaml
#ifndef FERNMOOR_MSGS_JOINTSTATE_HPP
#define FERNMOOR_MSGS_JOINTSTATE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct JointState {
        int64_t stamp;
        double position_rad;
        double velocity_rps;
        double effort_nm;
        uint8_t joint_id;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_JOINTSTATE_HPP
