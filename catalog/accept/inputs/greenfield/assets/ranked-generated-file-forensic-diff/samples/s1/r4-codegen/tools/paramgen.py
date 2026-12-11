#!/usr/bin/env python3
"""paramgen 1.6.2: robot.yaml + limits.yaml -> params/{joint_limits.hpp, robot_params.cpp, params_table.csv}.
Usage: paramgen.py --robot config/robot.yaml --limits config/limits.yaml --out <build>/params [--only NAME]"""
import argparse, os

VERSION = "1.6.2"


def parse_robot(text):
    d = {"joints": []}
    sect = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):
            k, _, v = line.partition(":")
            sect = k.strip()
            if v.strip():
                d[sect] = v.strip()
        elif sect == "joints" and line.strip().startswith("- "):
            d["joints"].append(line.strip()[2:].strip())
    return d


def parse_limits(text):
    out = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if line.startswith("  ") and ":" in line:
            j, _, rest = line.strip().partition(":")
            kv = dict(x.strip().split(":") for x in rest.strip().strip("{}").split(","))
            out[j.strip()] = {k.strip(): float(v) for k, v in kv.items()}
    return out


def fmt(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def render(robot_text, limits_text):
    r, lim = parse_robot(robot_text), parse_limits(limits_text)
    both = [j for j in r["joints"] if j in lim]
    jl = ["// paramgen 1.6.2 output -- joint limits for robot " + r["robot"], "#pragma once", "#include <array>", "",
          "namespace fernmoor::params {", f"constexpr int kJointCount = {len(both)};",
          "struct JointLimit { const char* name; double min_deg; double max_deg; double max_vel_dps; };",
          f"constexpr std::array<JointLimit, {len(both)}> kJointLimits{{{{"]
    for j in both:
        L = lim[j]
        jl.append(f'    {{"{j}", {fmt(L["min_deg"])}, {fmt(L["max_deg"])}, {fmt(L["max_vel_dps"])}}},')
    jl += ["}};", "}  // namespace fernmoor::params", ""]
    rp = ["// paramgen 1.6.2 output -- robot parameters", '#include "params/robot_params.hpp"', "",
          "namespace fernmoor::params {", f'const char* const kRobotModel = "{r["robot"]}";',
          f"const double kWheelRadiusM = {r['wheel_radius_m']};",
          "const char* const kJointNames[] = {" + ", ".join(f'"{j}"' for j in r["joints"]) + "};",
          f"const int kJointNameCount = {len(r['joints'])};", "}  // namespace fernmoor::params", ""]
    tb = ["name,min_deg,max_deg,max_vel_dps"]
    for j in both:
        L = lim[j]
        tb.append(f"{j},{fmt(L['min_deg'])},{fmt(L['max_deg'])},{fmt(L['max_vel_dps'])}")
    tb.append(f"wheel_radius_m,{r['wheel_radius_m']},,")
    return {"joint_limits.hpp": "\n".join(jl), "robot_params.cpp": "\n".join(rp), "params_table.csv": "\n".join(tb) + "\n"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--robot", required=True)
    ap.add_argument("--limits", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    with open(a.robot, encoding="utf-8") as f:
        rt = f.read()
    with open(a.limits, encoding="utf-8") as f:
        lt = f.read()
    os.makedirs(a.out, exist_ok=True)
    for name, text in render(rt, lt).items():
        if a.only and name != a.only:
            continue
        with open(os.path.join(a.out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


if __name__ == "__main__":
    main()
