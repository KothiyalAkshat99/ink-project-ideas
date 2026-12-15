// planner team's smoke example: must build against gripbench::core unchanged
#include <gripbench/scene.hpp>
#include <gripbench/simulate.hpp>
#include <cstdio>

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: planner_example SCENE\n"); return 2; }
    gripbench::Scene s = gripbench::load_scene(argv[1]);
    gripbench::Result r = gripbench::simulate(s);
    std::printf("first_contact_s=%.4f push_mm=%.3f slips=%d\n", r.first_contact_time(), r.push_mm(), r.slips() ? 1 : 0);
    return 0;
}
