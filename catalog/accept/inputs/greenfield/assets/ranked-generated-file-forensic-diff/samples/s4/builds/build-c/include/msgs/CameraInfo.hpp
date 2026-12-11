// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/CameraInfo.yaml
#ifndef FERNMOOR_MSGS_CAMERAINFO_HPP
#define FERNMOOR_MSGS_CAMERAINFO_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct CameraInfo {
        int64_t stamp;
        uint32_t width;
        uint32_t height;
        double fx;
        double fy;
        double cx;
        double cy;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_CAMERAINFO_HPP
