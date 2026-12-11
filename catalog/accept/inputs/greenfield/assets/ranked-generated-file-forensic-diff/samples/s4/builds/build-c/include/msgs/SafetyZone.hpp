// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/SafetyZone.yaml
#ifndef FERNMOOR_MSGS_SAFETYZONE_HPP
#define FERNMOOR_MSGS_SAFETYZONE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct SafetyZone {
        uint16_t zone_id;
        float radius_m;
        float speed_limit_mps;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_SAFETYZONE_HPP
