# Robotics Assignment 1

## Assignment 1 — Combination 20

The working report draft is [assignment-1-report.md](./assignment-1-report.md). It covers the two papers assigned to combination 20 (OpenVINS and VINS-Fusion), the required glass-corridor failure discussion, and sourced paper comparisons.

A printable draft is [assignment-1-report-draft.pdf](./assignment-1-report-draft.pdf). Regenerate it after editing the Markdown with `ruby --disable=gems render_report.rb`.

The report is transparent about the experiment's status: the source is pinned to a recorded commit, and all three OpenVINS packages built successfully with one Make job. The OpenVINS tutorial's ROS 2 bag link returned 404 and its legacy ETH bag link timed out, so the official 6.04 GB ETH Research Collection Vicon Room 1 archive is downloading as a fallback. Until V1_01_easy is converted into a playable ROS 2 bag and run, there are no local ATE/RPE results, RViz trajectory screenshot, or screen recording. The report includes no concealed or invisible text.

### Container noted in the supplied terminal log

```bash
docker run --name ov -p 6080:80 --security-opt seccomp=unconfined --shm-size=1g -v ~/ov_ws:/home/ubuntu/ov_ws tiryoh/ros2-desktop-vnc:humble
```

The report's documented replication uses the OpenVINS ROS 2 EuRoC V1_01_easy tutorial, with the `euroc_mav` preset and stereo+IMU configuration. Recovery commands and the outstanding evidence are documented in Section 4. No ATE, RPE, or runtime values are fabricated.

The raw-sequence to ROS 2 bag conversion utility is [convert_euroc_to_ros2.py](./convert_euroc_to_ros2.py); it writes the two mono image topics and `/imu0` from the EuRoC CSV/image files using their original timestamps. [capture_openvins_pose.py](./capture_openvins_pose.py) records estimated poses as TUM rows, [euroc_groundtruth_to_tum.py](./euroc_groundtruth_to_tum.py) converts the EuRoC ground truth to the same format, [evaluate_trajectories.py](./evaluate_trajectories.py) calculates rigid-aligned ATE and 1-second RPE, and [plot_trajectories_svg.py](./plot_trajectories_svg.py) creates an aligned top-down SVG overlay.
