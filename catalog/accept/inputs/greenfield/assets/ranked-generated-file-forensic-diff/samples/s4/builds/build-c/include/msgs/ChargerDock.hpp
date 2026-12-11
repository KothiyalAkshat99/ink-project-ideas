// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/ChargerDock.yaml
#ifndef FERNMOOR_MSGS_CHARGERDOCK_HPP
#define FERNMOOR_MSGS_CHARGERDOCK_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct ChargerDock {
        uint16_t dock_id;
        double x_m;
        double y_m;
        bool occupied;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_CHARGERDOCK_HPP
