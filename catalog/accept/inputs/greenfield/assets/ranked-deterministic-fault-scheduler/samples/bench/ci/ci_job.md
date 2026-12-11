# CI job for powercut (team runner)

- GitLab CI, Docker executor, debian:12 image with gcc 12, cmake 3.25, python3; no network in the job.
- Job `powercut-regression`: configure + build with CMake, run ctest, then replay every case in `regression/`
  against the current store. Fails the pipeline if any case's recovered records differ from the expected ones.
- Each case: the schedule, the store it originally failed on, the expected recovered records (sequence numbers and
  payload CRCs), and a digest of the replay trace. The job replays each case 20 times and fails if a digest differs.
- Output is read by people: one line per case, then a summary line.
