c# Robotics_assignment_1

## Assignment 1 — Combination 20

The working report draft is [assignment-1-report.md](./assignment-1-report.md). It covers the two papers assigned to combination 20 (OpenVINS and VINS-Fusion), the required glass-corridor failure discussion, and sourced paper comparisons.

The empirical section is deliberately marked incomplete: the Docker startup log supplied in the task confirms only that the ROS 2 Humble desktop container started. It does not prove that either estimator ran or provide ATE/RPE output. Before creating the submission PDF, replace all bracketed fields with your own identity, host hardware details, pinned code version, logs, measured trajectories/metrics, RViz screenshot, and screen recording. The report contains no hidden or invisible text.

### Container noted in the supplied terminal log

```bash
docker run --name ov -p 6080:80 --security-opt seccomp=unconfined --shm-size=1g -v ~/ov_ws:/home/ubuntu/ov_ws tiryoh/ros2-desktop-vnc:humble
```

The report's documented replication uses the OpenVINS ROS 2 EuRoC V1_01_easy tutorial, with the `euroc_mav` preset and stereo+IMU configuration. Run commands and evaluation fields are in the report's Section 4. Do not report an ATE, RPE, runtime, or code commit until it has been captured from the actual run.
