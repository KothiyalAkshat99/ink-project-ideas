// paramgen 1.6.2 output -- joint limits for robot r4-arm-m2
#pragma once
#include <array>

namespace fernmoor::params {
constexpr int kJointCount = 6;
struct JointLimit { const char* name; double min_deg; double max_deg; double max_vel_dps; };
constexpr std::array<JointLimit, 6> kJointLimits{{
    {"shoulder_pan", -170, 170, 120},
    {"shoulder_lift", -120, 120, 100},
    {"elbow", -150, 150, 140},
    {"wrist_1", -180, 180, 180},
    {"wrist_2", -180, 180, 180},
    {"wrist_3", -360, 360, 200},
}};
}  // namespace fernmoor::params
