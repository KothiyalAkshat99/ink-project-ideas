// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/NavGoal.yaml
#ifndef FERNMOOR_MSGS_NAVGOAL_HPP
#define FERNMOOR_MSGS_NAVGOAL_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct NavGoal {
        std::string goal_id;
        double x_m;
        double y_m;
        double theta_rad;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_NAVGOAL_HPP
