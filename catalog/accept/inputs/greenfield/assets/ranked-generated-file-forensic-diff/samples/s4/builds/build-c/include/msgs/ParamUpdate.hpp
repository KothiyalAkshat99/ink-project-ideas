// msggen 2.4.0 -- generated file, do not edit by hand
// Generated on 2026-03-09T02:10:31Z
// source: /var/ci/ws-7902/src/msgs/ParamUpdate.yaml
#ifndef FERNMOOR_MSGS_PARAMUPDATE_HPP
#define FERNMOOR_MSGS_PARAMUPDATE_HPP
#include <cstdint>
#include <string>

namespace fernmoor::msgs {

    struct ParamUpdate {
        std::string name;
        double value;
        bool persist;
    };

}  // namespace fernmoor::msgs
#endif  // FERNMOOR_MSGS_PARAMUPDATE_HPP
