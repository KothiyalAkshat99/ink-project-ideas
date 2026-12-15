// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/BatteryState.yaml
#ifndef FERNMOOR_MSGS_BATTERYSTATE_HPP
#define FERNMOOR_MSGS_BATTERYSTATE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    enum class PowerSupplyStatus : uint8_t {
        CHARGING = 0,
        DISCHARGING = 1,
        FULL = 2,
        NOT_CHARGING = 3,
        UNKNOWN = 4,
    };

    struct BatteryState {
        int64_t stamp;
        float voltage;
        float current;
        float charge_pct;
        float cell_temp_max_c;
        PowerSupplyStatus status;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_BATTERYSTATE_HPP
