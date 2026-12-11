// paramgen 1.6.2 output -- robot parameters
#include "params/robot_params.hpp"

namespace fernmoor::params {
const char* const kRobotModel = "r4-arm-m2";
const double kWheelRadiusM = 0.0765;
const char* const kJointNames[] = {"shoulder_pan", "shoulder_lift", "elbow", "wrist_1", "wrist_2", "wrist_3"};
const int kJointNameCount = 6;
}  // namespace fernmoor::params
