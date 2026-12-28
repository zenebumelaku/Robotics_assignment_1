# Robotics Assignment 1 — Visual-Inertial Odometry

**Combination:** 20 (OpenVINS and VINS-Fusion)  
**Student:** Zenebu Melaku  
**Student ID:** UGR/6058/16

## Overview

This project documents an OpenVINS evaluation on the EuRoC MAV V1_01_easy sequence and compares its approach with VINS-Fusion. The ROS 2 Humble pipeline completed a full replay, but the estimated position diverged substantially. The measured result is presented as a negative accuracy outcome, not as a successful reproduction of the paper's benchmark.

The project also contains a separate phone-native PhoneVIO recording and its live and offline outputs. These are supplemental results from a different estimator and are not ground-truth measurements for the OpenVINS experiment.

## Main deliverables

| Artifact | Description |
|---|---|
| [`report.pdf`](./report.pdf) | Assignment report covering the methods, setup, measured results, trajectory comparison, RViz evidence, paper comparison, and limitations. |
| [`results/rviz_trajectory.mp4`](./results/rviz_trajectory.mp4) | Full desktop recording of a 145.595-second EuRoC replay at 0.25× with RViz and the bag-play terminal visible. This is separate from the headless run used to compute ATE and RPE. |
| [`results/rviz_trajectory.png`](./results/rviz_trajectory.png) | RViz still image from the EuRoC run. |
| [`results/trajectory_overlay.png`](./results/trajectory_overlay.png) | XY plot of the estimated trajectory and EuRoC ground truth after alignment. |
| [`results/openvins_evaluation.txt`](./results/openvins_evaluation.txt) | Evaluator output for the completed OpenVINS run. |
| [`results/bonus-part-screen-record.mp4`](./results/bonus-part-screen-record.mp4) | Supplemental recording associated with the bonus work. |

The estimate and ground-truth trajectories are in [`results/`](./results/). Details about the run, evaluation procedure, and interpretation are in [`results/README.md`](./results/README.md).

## Supplemental phone capture

The [`1126770507/`](./1126770507/) folder contains the RGB recording, camera and IMU logs, camera intrinsics, and PhoneVIO live/offline outputs. A side-by-side visualization is available as [`results/phone_vio_live_vs_offline.png`](./results/phone_vio_live_vs_offline.png) and [`results/phone_vio_live_vs_offline.svg`](./results/phone_vio_live_vs_offline.svg); [`plot_phone_vio_comparison.py`](./plot_phone_vio_comparison.py) is the plotting utility.

For this recording, the app's offline estimate reports a 0.227 m start-to-end separation; the live estimate reports 1.144 m. These are estimator self-consistency values, not ground-truth endpoint errors. The phone capture is not an OpenVINS/ROS run, and its exports do not independently verify the physical A4 loop or provide a handheld RViz recording.

## OpenVINS result at a glance

- **Dataset:** EuRoC MAV V1_01_easy, stereo camera and IMU, 145.595 seconds.
- **Runtime:** Docker with Ubuntu 22.04 and ROS 2 Humble; playback at 0.25×.
- **Translation ATE RMSE:** 695.196 m after rigid SE(3) alignment.
- **One-second translation RPE RMSE:** 18.990 m.
- **One-second rotation RPE RMSE:** 0.540°.
- **Outcome:** the estimated position diverged and is not an accurate reproduction of the published result.

The exact completed-run configuration is [`config/euroc_mav_assignment/estimator_config_failedrun.yaml`](./config/euroc_mav_assignment/estimator_config_failedrun.yaml). The current tuning configuration is [`config/euroc_mav_assignment/estimator_config.yaml`](./config/euroc_mav_assignment/estimator_config.yaml).

## Utilities

- [`convert_euroc_to_ros2.py`](./convert_euroc_to_ros2.py) — converts the EuRoC image and sensor data to a ROS 2 bag.
- [`euroc_groundtruth_to_tum.py`](./euroc_groundtruth_to_tum.py) — converts EuRoC ground truth to TUM trajectory format.
- [`capture_openvins_pose.py`](./capture_openvins_pose.py) — records the OpenVINS pose topic.
- [`evaluate_trajectories.py`](./evaluate_trajectories.py) — associates trajectories and computes ATE/RPE metrics.
- [`publish_tum_paths.py`](./publish_tum_paths.py) — publishes TUM trajectories as ROS 2 paths for visualization.
- [`plot_trajectories_svg.py`](./plot_trajectories_svg.py) — generates the EuRoC trajectory overlay.

The EuRoC dataset and generated ROS 2 bag are not stored in this project folder. Consult the report and [`results/README.md`](./results/README.md) for the recorded environment, commands, and evaluation details.
