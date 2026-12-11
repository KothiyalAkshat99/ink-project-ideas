// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/TemperatureReading.yaml
#ifndef FERNMOOR_MSGS_TEMPERATUREREADING_HPP
#define FERNMOOR_MSGS_TEMPERATUREREADING_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct TemperatureReading {
        int64_t stamp;
        uint16_t sensor_id;
        float celsius;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_TEMPERATUREREADING_HPP
