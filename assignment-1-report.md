Odometry assignment, report version 2

# Odometry Assignment: OpenVINS and VINS-Fusion

**Student:** [enter name]  
**Student ID:** [enter ID]  
**Combination:** 20 — papers 8 and 9  
**Date:** 26 December 2026  
**Status:** Research-backed draft. Do not submit until the bracketed identity, hardware, code-version, run, metric, and recording fields have been replaced with your own measured evidence.

## Abstract

This report compares OpenVINS and VINS-Fusion, two visual-inertial odometry systems, and prepares a reproducible ROS 2 evaluation on the EuRoC MAV Vicon Room 1 01 Easy sequence. OpenVINS uses a modular MSCKF-based extended Kalman filter, while VINS-Fusion formulates camera and IMU measurements as factors in a sliding-window nonlinear optimization. Both papers evaluate EuRoC data and discuss the benefit of combining vision with high-rate inertial measurements. Their published results are competitive but not identical: on the same stereo VIO sequence, one has lower orientation error and the other lower position error. The local Docker startup log confirms that a ROS 2 Humble desktop container started, but no dataset run or trajectory metrics were captured in this workspace. Those results and the screen recording must be added after executing the documented experiment.

## 1. Introduction

Odometry estimates a robot's motion from successive sensor observations. Small errors in each estimate accumulate, so a locally plausible path can drift substantially from the true path. Camera-based odometry supplies rich appearance information but depends on usable visual features. An IMU measures angular rate and acceleration at high frequency, helping bridge image intervals and making metric visual-inertial motion estimation possible. This report studies two camera-and-IMU approaches: OpenVINS [2] and VINS-Fusion [3]. It summarizes their processing pipelines, compares paper results, and specifies a repeatable ROS 2 experiment on EuRoC. Combination 20 is the pair listed in the assignment brief [1].

## 2. Background: how odometry works

### 2.1 Visual odometry

For feature-based visual odometry, the camera supplies timestamped images. The front end detects repeatable points (often corners), tracks or matches them between frames, rejects inconsistent matches, and uses camera calibration to turn pixel observations into geometric constraints. With stereo, the baseline gives depth; with a monocular camera, depth and metric scale are ambiguous unless an additional source such as an IMU provides scale information. The back end estimates the relative camera poses and, where needed, landmark depths by minimizing reprojection or image-alignment residuals. The latest pose is composed with earlier poses to form a trajectory. A visual-inertial system also propagates motion using high-rate gyroscope and accelerometer measurements, estimates IMU biases, and updates that prediction when image tracks arrive. The IMU reduces short-term latency and bridges blur or temporarily weak visual tracking, but its biases and noise cause unbounded inertial drift without visual corrections.

Visual drift arises from pixel noise, imperfect camera calibration, weak parallax, wrong feature associations, rolling-shutter or timing effects, moving objects, and repeated integration of small pose errors. In a glass-walled corridor, transparent panes may provide few stable features while reflections create features that appear to move independently of the robot. Repeated corridor structure can also produce ambiguous matches. The estimator may lose tracks or accept geometrically inconsistent matches, causing a jump or growing drift. An IMU can bridge a short visual outage, but cannot indefinitely correct the camera's ambiguous observations.

### 2.2 Lidar odometry

Lidar odometry receives timestamped point clouds. A typical pipeline filters invalid or near points, compensates for within-scan motion (often using IMU data), and extracts geometric structure or directly aligns a current scan with the prior scan or a local map. The algorithm associates points or surfaces, then estimates a six-degree-of-freedom transform by minimizing point-to-point, point-to-plane, or feature residuals. It applies that transform to the running pose and updates the local map. An IMU supplies high-rate angular velocity and acceleration for deskewing and an initial motion prediction; gravity constrains roll and pitch. IMU bias and integration error still grow over time, so lidar geometry must correct the estimate.

Lidar drift can result from scan distortion, poor timestamp or extrinsic calibration, incorrect data association, moving objects, sparse returns, and geometrically degenerate scenes. A long corridor with mostly parallel walls is weakly constrained along its length. Glass can transmit or specularly reflect the laser, producing missing, weak, or misleading returns rather than a stable wall surface. In the required glass-walled corridor case, the combination of unreliable glass returns and repetitive, nearly parallel geometry can leave scan matching underconstrained; the estimated translation can slide along the corridor or jump to a reflected surface. An IMU helps during the weak-geometry interval but does not create the missing geometric information.

## 3. The two papers

### 3.1 Paper 8 — OpenVINS

| Field | Answer |
|---|---|
| Problem addressed | Provide an extensible, documented visual-inertial estimation platform that researchers can use and adapt, including calibration, feature representations, simulation, and evaluation tools [2]. |
| Method | **S1.** Track sparse image features and maintain camera/IMU timestamps and calibration. **S2.** Propagate the inertial state and covariance from high-rate IMU measurements while estimating velocity and IMU biases. **S3.** Clone historical IMU poses in a bounded sliding window. **S4.** Triangulate tracked features and form MSCKF nullspace-projected updates; optionally retain selected SLAM landmarks and estimate calibration parameters. **S5.** Apply an on-manifold EKF update with First-Estimate Jacobians and publish the current pose/trajectory. |
| Sensors and datasets | Camera(s) and IMU; the paper evaluates synthetic visual-inertial simulations and the EuRoC MAV dataset. EuRoC provides 20 Hz monochrome stereo images, 200 Hz ADIS16448 IMU measurements, and ground truth from Vicon/Leica [2]. |
| Metric | Absolute Trajectory Error (ATE), Relative Pose Error (RPE), and consistency (NEES) are reported. The EuRoC comparison reports orientation/position ATE and RPE over distance segments [2, Tables II–III]. |
| Main result, table and page | In the authors' ten-run EuRoC comparison, **Table II, p. 4670 (paper p. 5)** reports stereo OpenVINS VIO on V1_01_easy at **0.905° / 0.061 m** (orientation / position ATE). The same table reports stereo VINS-Fusion VIO at **1.073° / 0.054 m**. Across the listed sequences, stereo OpenVINS VIO averages **1.454° / 0.055 m**. The authors conclude that OpenVINS is competitive; their RPE comparison is in Table III, p. 4670–4671 [2]. |
| One stated limitation | The authors say they did not rigorously evaluate per-frame timing and identify the OpenCV visual front end and SLAM-feature update as limiting runtime [2, p. 4671]. |
| Read in full | yes |

### 3.2 Paper 9 — VINS-Fusion

| Field | Answer |
|---|---|
| Problem addressed | Support local odometry across different sensor sets by representing each sensor measurement as a factor and jointly optimizing the states those factors share [3]. |
| Method | **S1.** Detect and track image corners with KLT; in stereo mode, also match features between left and right images. **S2.** Form reprojection factors from feature observations and camera calibration. **S3.** Preintegrate high-rate IMU measurements between camera frames and form IMU factors, including velocity and bias states. **S4.** Minimize the combined visual/IMU residuals in a bounded sliding window using nonlinear least squares (Ceres). **S5.** Marginalize old states into a prior; optionally use the VINS-Fusion pose-graph/loop-closure or additional sensor pathways. |
| Sensors and datasets | Stereo camera, monocular camera + IMU, or stereo camera + IMU. The paper evaluates all EuRoC MAV sequences and also reports three hand-carried outdoor tests using stereo cameras, an IMU, and GPS [3]. |
| Metric | ATE RMSE after Horn alignment and distance-based RPE; outdoor RMSE is compared with GPS [3]. |
| Main result, table and page | **Table I, p. 5** reports EuRoC V1_01 ATE RMSE: **0.06 m** for monocular + IMU, **0.10 m** for stereo + IMU, and **0.09 m** for OKVIS stereo + IMU. Across the EuRoC table, the IMU-assisted configurations complete sequences where stereo-only tracking fails [3]. |
| One stated limitation | The authors state that camera intrinsics and camera-to-body extrinsics are assumed to be known from offline calibration [3, p. 3]. They also note that inaccurate intrinsic/extrinsic calibration adds noise, and stereo + IMU does not always outperform mono + IMU [3, p. 5]. |
| Read in full | yes |

## 4. Experimental setup and replication — OpenVINS on EuRoC V1_01_easy

OpenVINS is selected for the replication because the upstream project documents ROS 2 support and provides a ROS 2 EuRoC tutorial and bag-data path [4], [5]. The selected sequence is EuRoC V1_01_easy, in stereo + IMU mode, so the experiment has a direct published comparison with VINS-Fusion. The sequence is also common to the two papers.

### 4.1 Environment and exact code version

| Item | Recorded value |
|---|---|
| Host | MacBook Air; macOS 12.7.6; host reports `x86_64`. Exact CPU model, GPU model, and memory: **[capture from System Information before finalizing]**. |
| Container | `tiryoh/ros2-desktop-vnc:humble`; user log shows the desktop VNC/noVNC services entered RUNNING state. ROS 2 distribution: Humble. Container uses Ubuntu Jammy as indicated by its startup notice. |
| Docker command | `docker run --name ov -p 6080:80 --security-opt seccomp=unconfined --shm-size=1g -v ~/ov_ws:/home/ubuntu/ov_ws tiryoh/ros2-desktop-vnc:humble` |
| Estimator | OpenVINS, repository `https://github.com/rpng/open_vins`; branch **[record]**; latest commit date in required form **[YYYY.MM.DD]**; commit SHA **[record]**. |
| Dataset | EuRoC MAV, V1_01_easy ROS 2 bag, stereo images and IMU. Dataset source/checkout and checksum: **[record]**. |
| Parameters | Start from `config/euroc_mav` and the OpenVINS ROS 2 tutorial. Parameters changed from the checked-out defaults: **[write `none` if none; otherwise list exact key, default, and changed value]**. |

The user's log documents two initial setup problems: (1) the first Docker invocation could not connect to the daemon; the later successful invocation shows that Docker became available and the container started, consistent with starting/connecting to Docker Desktop before retrying; (2) a shell prompt was pasted into the command, so zsh treated `zeni@Zenis-MacBook-Air` as a command; removing the prompt allowed the command to proceed. The final invocation included the image's required `--security-opt seccomp=unconfined` setting.

An OpenVINS build was attempted in the container. A full-history Git clone ended with a TLS `early EOF`; a shallow clone completed. The first `rosdep install` could not locate `libceres-dev` because the package index had not yet been refreshed; `apt-get update` followed by `rosdep install` resolved that dependency. With four workers, `ov_data` and `ov_core` built (the latter emitted Eigen `-Wmaybe-uninitialized` warnings), but `ov_init`/`ov_eval` compilation entered sustained I/O wait. That build was interrupted and resumed with one worker. The resumed build and a separate Docker status query have not returned, so there is no verified full-build result yet. No estimator run or trajectory measurement has been completed.

### 4.2 Reproduction procedure

The official OpenVINS ROS 2 tutorial uses the `euroc_mav` configuration, an MSCKF subscription node, a ROS 2 EuRoC bag, and RViz [4]. Run the following in the existing `ov` container after entering it with `docker exec -it ov bash`:

```bash
source /opt/ros/humble/setup.bash
mkdir -p /home/ubuntu/ov_ws/src
cd /home/ubuntu/ov_ws/src
git clone https://github.com/rpng/open_vins.git
cd /home/ubuntu/ov_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
git -C src/open_vins log -1 --date=format:%Y.%m.%d --format='%cd %H'
```

Use the OpenVINS tutorial's ROS 2 V1_01_easy bag download and place/extract it under the workspace's dataset directory. In terminal 1, start the estimator; in terminal 2, open the RViz display configuration; in terminal 3, play the bag:

```bash
source /opt/ros/humble/setup.bash
source /home/ubuntu/ov_ws/install/setup.bash
ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav
```

```bash
source /opt/ros/humble/setup.bash
source /home/ubuntu/ov_ws/install/setup.bash
rviz2 -d /home/ubuntu/ov_ws/src/open_vins/ov_msckf/launch/display_ros2.rviz
```

```bash
source /opt/ros/humble/setup.bash
ros2 bag play /home/ubuntu/ov_ws/datasets/V1_01_easy
```

Before the run, inspect the bag metadata and the estimator's actual topic names. Record the `ros2 launch` output and use screen recording to show the estimator start, bag playback, and RViz trajectory. Save the estimate and ground-truth trajectory in the same timestamped format. Align the trajectories with rigid SE(3) alignment (do not scale-correct a metric VIO estimate unless the chosen evaluation protocol explicitly requires it). Record the exact evo version and commands used. Example command form, to be adjusted to the saved trajectory format:

```bash
evo_ape tum groundtruth.tum estimate.tum --align --plot --save_results results/ate.zip
evo_rpe tum groundtruth.tum estimate.tum --align --delta 1 --delta_unit s --plot --save_results results/rpe.zip
```

**Measured run status:** Not yet captured. ATE RMSE: **[m]**. RPE translation RMSE and rotation RMSE: **[m, deg]**. Runtime: **[s or real-time factor, measured and defined]**. RViz screenshot: **[path]**. Screen recording: **[path]**. Do not substitute paper values for these fields.

### 4.3 Problems, diagnoses, and fixes

| Symptom | Diagnosis | Fix/workaround and evidence |
|---|---|---|
| `Cannot connect to the Docker daemon at unix:///Users/zeni/.docker/run/docker.sock` on the first attempt. | Docker CLI could not reach the local daemon. | Docker later pulled the image and started container `ov`; record how Docker Desktop/daemon was made available if this was the actual action. |
| `zsh: command not found: zeni@Zenis-MacBook-Air` | The shell prompt was included when copying the command. | Run only the command text after `%`; the subsequent log shows the image was pulled and container processes became RUNNING. |
| OpenVINS build/run issues | **[fill only if observed: exact symptom, diagnostic evidence, and fix]** | **[fill]** |
| Unsolved issue | **[fill only if any; list attempts]** | **[fill]** |

## 5. Results

### 5.1 RViz visualization

**[Insert a genuine RViz screenshot showing the estimate on V1_01_easy. State the fixed frame, displayed trajectory topic, and whether the run completed.]** The screen recording must show this visualization while the bag is played.

### 5.2 ATE, RPE, and trajectory plot

**[Insert the measured ground-truth/estimate overlay and the evo ATE/RPE outputs. Include the exact trajectory export topics/files, alignment mode, RPE delta/time or distance, units, and evo version.]**

| Run | ATE translation RMSE (m) | ATE rotation RMSE (deg) | RPE translation RMSE (m) | RPE rotation RMSE (deg) |
|---|---:|---:|---:|---:|
| OpenVINS, V1_01_easy, stereo + IMU | **[measured]** | **[measured]** | **[measured]** | **[measured]** |

### 5.3 Comparison with the paper

The paper's ten-run mean stereo OpenVINS VIO result on V1_01_easy is 0.905° orientation ATE and 0.061 m position ATE [2, Table II]. My measured run is **[insert result]**. The difference is **[calculate and discuss]**. Plausible causes to test against evidence include commit/configuration differences, image/IMU timestamp handling, feature-tracking randomness, CPU/emulation speed, trajectory export and alignment choices, and the paper's use of ten runs rather than a single run. Only causes supported by the captured logs and configs should be claimed.

## 6. Comparison of the two methods

| Property | OpenVINS | VINS-Fusion |
|---|---|---|
| Sensors | Camera + IMU; mono/stereo options | Camera(s), optional IMU; mono/stereo, with additional sensor factors supported |
| Dataset used here / common benchmark | EuRoC V1_01_easy | EuRoC V1_01 (same sequence; paper labels do not append `_easy`) |
| Published same-sequence stereo VIO ATE | 0.905° / 0.061 m (orientation / position), OpenVINS paper Table II | 1.073° / 0.054 m, OpenVINS paper's VINS-Fusion row in Table II |
| Published average over common EuRoC set, stereo VIO | 1.454° / 0.055 m | 2.383° / 0.084 m |
| Runtime | Paper reports 1.9× real time for stereo VIO on Intel Xeon E3-1505M v6 @ 3.00 GHz, single-threaded; timing was not rigorously evaluated | No directly comparable EuRoC runtime/hardware figure reported in the cited paper |
| Failure case / limitation | Runtime limited by OpenCV visual front end and SLAM-feature update; some algorithms could not run V2_03, which was excluded from the cross-method table | Stereo-only fails on aggressive V1_03 and V2_03 motion; authors attribute robustness gains to IMU-assisted tracking. Camera calibration is assumed known |
| Parameters a user must tune | **72 top-level entries** in the upstream `config/euroc_mav/estimator_config.yaml` at review time, including operational and optional entries; not all need retuning | **32 top-level entries** in the upstream EuRoC mono-IMU YAML at review time, including topics, paths, calibration, and optional flags; not all need retuning |
| My measured run | **[insert if performed]** | Not run unless you complete Part 6 as bonus work |

For the shared V1_01_easy sequence, VINS-Fusion's published stereo result has slightly lower position ATE (0.054 m versus 0.061 m), while OpenVINS has lower orientation ATE (0.905° versus 1.073°). Over the common EuRoC set, the OpenVINS paper's stereo VIO row reports lower mean position and orientation ATE than its VINS-Fusion row. This does not establish a universal winner: the systems use different estimators and configurations, and results depend on sequence difficulty, calibration, and whether a pose-graph backend is included. The OpenVINS authors explicitly compare VIO-only output rather than VINS-Fusion's non-real-time pose-graph output, so that scope must be kept consistent [2].

## 7. Conclusion

OpenVINS and VINS-Fusion both combine image geometry with high-rate IMU measurements, but their back ends differ: OpenVINS is an EKF/MSCKF platform, while VINS-Fusion optimizes a sliding-window factor graph. The published EuRoC comparison shows trade-offs on a single sequence and lower average ATE for OpenVINS in the reported stereo VIO comparison. The local ROS 2 desktop container startup is documented, but the required local replication is not complete until the code version, measured ATE/RPE, RViz capture, trajectory plot, and screen recording are added.

## References

[1] Course staff, “Odometry assignment, report version 2,” assignment handout, supplied PDF, pp. 1–6.  
[2] P. Geneva, K. Eckenhoff, W. Lee, Y. Yang, and G. Huang, “OpenVINS: A Research Platform for Visual-Inertial Estimation,” *Proc. IEEE International Conference on Robotics and Automation (ICRA)*, 2020, pp. 4666–4672, doi: [10.1109/ICRA40945.2020.9196524](https://doi.org/10.1109/ICRA40945.2020.9196524). [Paper PDF](https://yangyulin.net/papers/2020_icra_ov.pdf).  
[3] T. Qin, J. Pan, S. Cao, and S. Shen, “A General Optimization-based Framework for Local Odometry Estimation with Multiple Sensors,” *arXiv:1901.03638*, 2019. [Paper](https://arxiv.org/abs/1901.03638).  
[4] RPNG, “OpenVINS Simple Tutorial (ROS 2 / EuRoC),” [documentation](https://docs.openvins.com/gs-tutorial.html).  
[5] RPNG, “OpenVINS,” [source repository](https://github.com/rpng/open_vins).  
[6] Y. Fu, “vins_fusion_ros2,” [ROS 2 adaptation and EuRoC configuration](https://github.com/yangfuyuan/vins_fusion_ros2).  
[7] M. Burri *et al*., “The EuRoC micro aerial vehicle datasets,” *International Journal of Robotics Research*, vol. 35, no. 10, pp. 1157–1163, 2016. [Dataset](https://projects.asl.ethz.ch/datasets/doku.php?id=kmavvisualinertialdatasets).  
[8] M. Grupp, “evo: Python package for the evaluation of odometry and SLAM,” [source repository](https://github.com/MichaelGrupp/evo).

## Appendix A — Handheld camera experiment

Not completed. The assignment bonus requires a real closed-loop recording that starts and ends at the A4 sheet, camera calibration, an RViz trajectory and measured endpoint drift. Do not claim these without collecting the data.

## Appendix B — Additional analysis: sensitivity study

Not completed. Add a measured additional run and interpretation here if claiming the bonus.
