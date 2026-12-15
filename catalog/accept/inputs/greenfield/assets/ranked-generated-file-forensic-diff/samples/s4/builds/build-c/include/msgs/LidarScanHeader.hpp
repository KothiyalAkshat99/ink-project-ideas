// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/LidarScanHeader.yaml
#ifndef FERNMOOR_MSGS_LIDARSCANHEADER_HPP
#define FERNMOOR_MSGS_LIDARSCANHEADER_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct LidarScanHeader {
        int64_t stamp;
        float angle_min_rad;
        float angle_max_rad;
        uint32_t range_count;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_LIDARSCANHEADER_HPP
