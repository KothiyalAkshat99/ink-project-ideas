// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/ObstacleTrack.yaml
#ifndef FERNMOOR_MSGS_OBSTACLETRACK_HPP
#define FERNMOOR_MSGS_OBSTACLETRACK_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct ObstacleTrack {
        uint32_t track_id;
        float x_m;
        float y_m;
        float radius_m;
        float confidence;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_OBSTACLETRACK_HPP
