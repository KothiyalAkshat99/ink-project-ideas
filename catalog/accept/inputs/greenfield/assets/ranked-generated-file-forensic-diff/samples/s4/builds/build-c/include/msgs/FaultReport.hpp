// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/FaultReport.yaml
#ifndef FERNMOOR_MSGS_FAULTREPORT_HPP
#define FERNMOOR_MSGS_FAULTREPORT_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    enum class Severity : uint8_t {
        DEBUG = 0,
        ERROR = 1,
        FATAL = 2,
        INFO = 3,
        WARNING = 4,
    };

    struct FaultReport {
        int64_t stamp;
        uint32_t code;
        Severity severity;
        std::string text;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_FAULTREPORT_HPP
