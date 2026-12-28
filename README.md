# Robotics Assignment 1

## Assignment 1 — Combination 20

The completed report is [assignment-1-report.md](./assignment-1-report.md), with its printable version in [assignment-1-report.pdf](./assignment-1-report.pdf). It covers the two papers assigned to combination 20 (OpenVINS and VINS-Fusion), the required glass-corridor failure discussion, the local experiment, and sourced paper comparisons.

The earlier draft PDF is retained as [assignment-1-report-draft.pdf](./assignment-1-report-draft.pdf). Regenerate the final PDF after editing the Markdown with `ruby --disable=gems render_report.rb assignment-1-report.md assignment-1-report.pdf`.

The report is transparent about the experiment: the source is pinned to a recorded commit, all three OpenVINS packages built successfully with one Make job, and the official ETH Research Collection Vicon Room 1 archive was converted into a ROS 2 bag. The completed 20 Hz stereo + IMU replay diverged to approximately 2.2 km and is explicitly reported as a failed run, not a successful benchmark. Measured metrics, trajectory files, an actual RViz screenshot, and a post-run RViz screen recording are in [results/](./results/). No concealed or invisible text is present.

### Container noted in the supplied terminal log

```bash
docker run --name ov -p 6080:80 --security-opt seccomp=unconfined --shm-size=1g -v ~/ov_ws:/home/ubuntu/ov_ws tiryoh/ros2-desktop-vnc:humble
```

The report's documented replication uses the OpenVINS ROS 2 EuRoC V1_01_easy sequence in stereo+IMU mode, with a pinned configuration in [config/euroc_mav_assignment/](./config/euroc_mav_assignment/). The report distinguishes measured local output from published paper values and records the divergence rather than treating it as a successful estimate.

The raw-sequence to ROS 2 bag conversion utility is [convert_euroc_to_ros2.py](./convert_euroc_to_ros2.py); it writes the two mono image topics and `/imu0` from the EuRoC CSV/image files using their original timestamps. [capture_openvins_pose.py](./capture_openvins_pose.py) records estimated poses as TUM rows, [euroc_groundtruth_to_tum.py](./euroc_groundtruth_to_tum.py) converts the EuRoC ground truth to the same format, [evaluate_trajectories.py](./evaluate_trajectories.py) calculates rigid-aligned ATE and 1-second RPE, and [plot_trajectories_svg.py](./plot_trajectories_svg.py) creates an aligned top-down SVG overlay.
