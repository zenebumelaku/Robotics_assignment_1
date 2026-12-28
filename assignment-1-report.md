Odometry assignment, report version 2.

# Odometry Assignment: OpenVINS and VINS-Fusion

**Assignment:** Combination 20 (Papers 8 and 9)  
**Student:** Zenebu Melaku  
**Student ID:** UGR/6058/16  
**Date:** 28 December 2026  
**Deliverable status:** Report, reproducibility details, measured results, plots, and full-sequence EuRoC RViz recording are included. A separate phone-native handheld capture and its PhoneVIO outputs are documented as supplemental evidence in Appendix A; they are not an OpenVINS/RViz run.  
**Experimental outcome:** The ROS 2 pipeline was completed successfully; the local OpenVINS trajectory did not meet EuRoC accuracy expectations and is reported as a negative benchmark result.

## Abstract

This report compares OpenVINS and VINS-Fusion and evaluates OpenVINS on the EuRoC MAV Vicon Room 1 01 Easy sequence. OpenVINS uses a modular MSCKF-based extended Kalman filter; VINS-Fusion combines camera and IMU measurements in sliding-window nonlinear optimization. I built OpenVINS for ROS 2 Humble, converted the official EuRoC sequence to a ROS 2 bag, completed the 145.595-second replay, captured poses, and computed ATE and one-second RPE against ground truth after rigid SE(3) alignment. The pipeline completed, but the estimated position diverged: translation ATE RMSE was 695.196 m, far beyond the sequence's meter scale. I preserve this as a negative replication result, include trajectory and RViz evidence, and compare it with published results without claiming estimator accuracy. A separate 31.2-second handheld phone recording and the app's live/offline outputs are summarized as supplemental bonus evidence; these phone-native estimates are explicitly kept separate from the ROS 2 benchmark. The report also explains visual and lidar odometry, their drift sources, and a shared glass-corridor failure case.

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
| Host and resources | MacBook Air; macOS 12.7.6; x86_64. Container-visible CPU: Intel Core i5-5350U @ 1.80 GHz, 4 vCPUs. Container reports 3.8 GiB RAM. Mesa llvmpipe (LLVM 15.0.7) OpenGL software renderer; no hardware acceleration reported. |
| Container | `tiryoh/ros2-desktop-vnc:humble`; desktop VNC/noVNC services entered RUNNING state. ROS 2 distribution: Humble. Container uses Ubuntu Jammy as indicated by its startup notice. |
| Docker command | `docker run --name ov -p 6080:80 --security-opt seccomp=unconfined --shm-size=1g -v ~/ov_ws:/home/ubuntu/ov_ws tiryoh/ros2-desktop-vnc:humble` |
| Estimator | OpenVINS, shallow checkout of `https://github.com/rpng/open_vins`; checked-out commit dated `2025.11.30`, SHA `69488123ed9362dd44b6f28e7f4680abbff1442b`. Branch name was not recorded. |
| Dataset | EuRoC MAV Vicon Room 1 archive from the official ETH Research Collection; extracted V1_01_easy and converted to a ROS 2 SQLite bag. The bag contains 2,912 images from each camera and 29,120 IMU samples over 145.595 s. |
| Parameters for the full measured run | Stereo + IMU; provided EuRoC camera intrinsics/extrinsics/time offset fixed, 200 feature points per camera, 20 Hz tracking, two OpenCV threads, `init_dyn_use: true`, and a 0.25 s / four-thread dynamic-refinement limit. The exact run snapshot is [estimator_config_failedrun.yaml](./config/euroc_mav_assignment/estimator_config_failedrun.yaml). The current tuning configuration is [estimator_config.yaml](./config/euroc_mav_assignment/estimator_config.yaml). |

Relative to the OpenVINS `config/euroc_mav/estimator_config.yaml` at the recorded commit, the full-run estimator settings changed were: `calib_cam_extrinsics`, `calib_cam_intrinsics`, and `calib_cam_timeoffset` from `true` to `false` (use the supplied EuRoC calibration without online refinement); `init_dyn_use` from `false` to `true`; `init_dyn_mle_max_time` from `0.05` to `0.25` s; `init_dyn_mle_max_threads` from `6` to `4`; `track_frequency` from `21.0` to `20.0` Hz to match the camera stream; and `num_opencv_threads` from `4` to `2` for the container. Other estimator values in the run YAML, including `num_pts: 200`, were unchanged from that upstream configuration. The measured launch used `rviz_enable:=false` to avoid visualization overhead, and bag playback used `--rate 0.25`; the separate screen-recording replay enabled RViz and used the same estimator YAML. These are runtime choices rather than additional YAML estimator changes.

The user's log documents two initial setup problems: (1) the first Docker invocation could not connect to the daemon; the later successful invocation shows that Docker became available and the container started, consistent with starting/connecting to Docker Desktop before retrying; (2) a shell prompt was pasted into the command, so zsh treated `zeni@Zenis-MacBook-Air` as a command; removing the prompt allowed the command to proceed. The final invocation included the image's required `--security-opt seccomp=unconfined` setting.

An OpenVINS build was attempted in the container. A full-history Git clone ended with a TLS `early EOF`; a shallow clone completed at the commit recorded above. The first `rosdep install` could not locate `libceres-dev`; refreshing the package index with `apt-get update` resolved that dependency. The initial four-worker build compiled `ov_data` and `ov_core`, then `cc1plus` was killed while compiling `ov_init` (out-of-memory). Rebuilding serially with `MAKEFLAGS=-j1` completed all three packages (`ov_core`, `ov_init`, `ov_msckf`) in 1 h 54 min. ROS 2 lists `run_subscribe_msckf` and `run_simulation` as installed executables. The build emitted deprecation warnings for older ROS 2 headers and a clock-skew warning, but completed successfully.

The ROS 2 bag URL listed in the OpenVINS tutorial returned HTTP 404, and the legacy ETH rosbag endpoint timed out from this host. The official ETH Research Collection archive was used instead. Its V1_01_easy raw CSV/image sequence was converted with the included utility to a ROS 2 SQLite bag. An initial 4 Hz configuration produced kilometer-scale divergence and was excluded from the benchmark. The final experiment therefore used the dataset's native 20 Hz camera rate.

### 4.2 Reproduction procedure

The official OpenVINS ROS 2 tutorial uses the `euroc_mav` configuration, an MSCKF subscription node, a ROS 2 EuRoC bag, and RViz [4]. The shallow source checkout is already at `/home/ubuntu/ov_ws/src/open_vins_shallow` in the existing `ov` container. After entering it with `docker exec -it ov bash`, use:

```bash
source /opt/ros/humble/setup.bash
cd /home/ubuntu/ov_ws
MAKEFLAGS=-j1 colcon build --symlink-install --base-paths src/open_vins_shallow --packages-up-to ov_msckf --parallel-workers 1
source install/setup.bash
git -c safe.directory=/home/ubuntu/ov_ws/src/open_vins_shallow -C src/open_vins_shallow log -1 --date=format:%Y.%m.%d --format='%cd %H'
```

The ROS 2 bag link listed in the tutorial was unavailable during this replication. The fallback was the official ETH Research Collection Vicon Room 1 archive. Its V1_01_easy raw sequence was packed into a ROS 2 bag with the accompanying [conversion script](./convert_euroc_to_ros2.py), which writes camera images and IMU samples to the topics in the upstream EuRoC config:

```bash
python3 /home/ubuntu/ov_ws/scripts/convert_euroc_to_ros2.py \
  /home/ubuntu/ov_ws/datasets/V1_01_easy/mav0 \
  /home/ubuntu/ov_ws/datasets/V1_01_easy_ros2
python3 /home/ubuntu/ov_ws/scripts/euroc_groundtruth_to_tum.py \
  /home/ubuntu/ov_ws/datasets/V1_01_easy/mav0/state_groundtruth_estimate0/data.csv \
  /home/ubuntu/ov_ws/results/groundtruth.tum
```

After the bag is created, start the estimator and pose recorder before playback. RViz was disabled during the compute run to avoid adding load; the saved paths were opened in RViz afterward.

```bash
source /opt/ros/humble/setup.bash
source /home/ubuntu/ov_ws/install/setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 launch ov_msckf subscribe.launch.py \
  config_path:=/home/ubuntu/ov_ws/config/euroc_mav_assignment/estimator_config.yaml \
  rviz_enable:=false
```

```bash
source /opt/ros/humble/setup.bash
source /home/ubuntu/ov_ws/install/setup.bash
export ROS_DOMAIN_ID=0 RMW_IMPLEMENTATION=rmw_fastrtps_cpp
python3 /home/ubuntu/ov_ws/scripts/capture_openvins_pose.py \
  /home/ubuntu/ov_ws/results/estimate_assignment_fixedcal.tum \
  --topic /ov_msckf/poseimu
```

```bash
source /opt/ros/humble/setup.bash
ros2 bag play /tmp/euroc/V1_01_easy_ros2 --rate 0.25 --disable-keyboard-controls
```

After playback, the captured TUM estimate and converted ground truth can be republished for RViz with `publish_tum_paths.py` and the supplied `display_ros2.rviz` configuration.

The full bag was played at rate 0.25 to avoid input queue starvation. The pose recorder was confirmed as the sole subscriber to `/ov_msckf/poseimu` before playback. The saved estimate and ground truth use TUM timestamped format. Evaluation used the included [trajectory evaluator](./evaluate_trajectories.py), with nearest-timestamp association within 0.02 s, rigid SE(3) Kabsch alignment (no scale correction), and 1-second RPE pairs within 0.05 s. No `evo` package was used. The final files are [estimated poses](./results/openvins_estimate_v1_01_easy_fixed_calibration.tum), [ground truth](./results/groundtruth_v1_01_easy_final.tum), and [metric output](./results/openvins_evaluation.txt).

**Measured run result:** The full 145.595 s stereo + IMU bag replay completed at a configured 0.25 playback rate with 20 Hz feature tracking and no `queue starved` warnings. Although `init_dyn_use` was true, source inspection showed that OpenVINS selected its static initializer: the IMU-threshold/disparity “jerk” branch takes precedence when its condition is met. The log showed zero initial velocity and no `[init-d]` output. The recorder wrote 2,519 poses; 2,502 were associated with ground truth within 0.02 s. The final estimated position was approximately 2.2 km from the local origin, far outside the meter-scale EuRoC trajectory. This is a negative benchmark; the metrics are diagnostic, not validation of estimator accuracy.

### 4.3 Problems, diagnoses, and fixes

| Symptom | Diagnosis | Fix/workaround and evidence |
|---|---|---|
| macOS Terminal printed `The operation couldn’t be completed. Unable to locate a Java Runtime.` twice at startup. | This was a host-terminal startup message, not an OpenVINS/ROS 2 build error; this workflow ran ROS 2 inside Ubuntu and did not use Java. The message's originating startup hook was not identified. | No Java install or workaround was needed for the assignment; Docker and the ROS 2 container proceeded independently. |
| `Cannot connect to the Docker daemon at unix:///Users/zeni/.docker/run/docker.sock` on the first attempt. | Docker CLI could not reach the local daemon at that time. | Retrying after the daemon became reachable pulled the image and started container `ov`. The transcript confirms recovery but does not record the exact action that made the daemon available. |
| `zsh: command not found: zeni@Zenis-MacBook-Air` | The shell prompt was included when copying the command. | Run only the command text after `%`; the subsequent log shows the image was pulled and container processes became RUNNING. |
| Four-worker compiler failure | `cc1plus` was killed while compiling `StaticInitializer.cpp`; build output identified the compiler process as killed. | Rebuilt with one Make job; all three packages installed successfully. |
| Official tutorial ROS 2 bag link unavailable | The linked Drive download returned HTTP 404; the legacy ETH bag endpoint timed out. | Switched to the official ETH Research Collection Vicon Room 1 archive, extracted V1_01_easy, and converted it into the 2.0 GB ROS 2 SQLite bag. |
| Low tracking rate | The initial custom 4 Hz run produced kilometer-scale position drift. | Tracking was raised to the camera's 20 Hz rate with 200 features per camera. This corrected the sampling-rate mismatch but did not resolve the estimator's position divergence. |
| Static initializer selected unexpectedly | `init_dyn_use: true` alone did not force dynamic initialization because the IMU-threshold/disparity “jerk” branch has precedence. The completed run logged zero initial velocity and no `[init-d]` output. | A separate retry set `init_imu_thresh: 0.0`; logs confirmed actual dynamic initialization with nonzero velocity. Partial trials still diverged, including a 2-second refinement-budget retry and an upstream online-calibration retry. These incomplete trials are diagnostic, not the source of the full-run metrics. |
| Diverging VIO estimate | The completed fixed-calibration replay ended approximately 2.2 km from its origin despite full bag playback and no queue-starvation warnings. Explicitly dynamic partial trials also diverged within the inspected intervals. | The calibration-frozen trajectory is retained with ATE/RPE and an overlay below as a negative result. It is not treated as a valid performance comparison with the paper; the remaining cause requires further diagnosis. |
| Capture-node shutdown warning | ROS 2 had already shut down its context when the recorder's `finally` block called `rclpy.shutdown()` again after Ctrl-C. | The recorded file was flushed and evaluated; the recorder now checks `rclpy.ok()` before shutting down, preventing the duplicate-shutdown warning on future runs. |
| Estimator shutdown after playback | Stopping the launch after the bag ended logged an error destroying an `rclcpp` publisher and the estimator exited with code -11. | Playback and recording had already completed; the saved estimate contains 2,519 rows and was evaluated. This shutdown fault is noted separately from the position divergence, whose root cause remains unresolved. |

## 5. Results

### 5.1 RViz visualization

The [screen recording](./results/rviz_trajectory.mp4) is 673.75 s long and captures a complete 145.595 s EuRoC bag replay at 0.25×, with the bag-play terminal visible beside RViz. It is a separate replay using the same full-run estimator YAML; the ATE/RPE table above comes from the completed headless benchmark, not this screen-recording replay. RViz shows live stereo camera tracks and the growing estimated path. As the estimate diverges, parts of the path move outside RViz's fixed-frame viewport; the recording preserves that behavior rather than implying successful tracking. The figure below is an actual RViz screenshot of the saved estimate and ground truth republished as ROS 2 `Path` topics after playback. The standalone [aligned XY overlay](./results/trajectory_overlay.png) makes the divergence easier to inspect.

![RViz display of the captured EuRoC estimate and ground truth](./results/rviz_trajectory.png)

### 5.2 ATE, RPE, and trajectory plot

The estimate drifts out of the physically plausible EuRoC scale. These are measured diagnostics from the failed replay, not a successful OpenVINS accuracy result. The table's orientation ATE after the same positional SE(3) fit becomes large because the position fit itself is dominated by the divergence; the separately shown first-pose orientation alignment and relative rotation RPE better describe attitude tracking.

| Run | ATE translation RMSE (m) | ATE rotation RMSE (deg) | RPE translation RMSE (m) | RPE rotation RMSE (deg) |
|---|---:|---:|---:|---:|
| OpenVINS, V1_01_easy, stereo + IMU (negative local result) | 695.196 | 173.839 | 18.990 | 0.540 |

Associated poses: 2,502 of 2,519 captured; 1-second RPE used 2,484 pairs. First-pose-aligned orientation ATE RMSE was 3.841°. Translation ATE and RPE show catastrophic position divergence. The corresponding trajectory artifacts are [TUM estimate](./results/openvins_estimate_v1_01_easy_fixed_calibration.tum), [ground truth](./results/groundtruth_v1_01_easy_final.tum), and [trajectory plot](./results/trajectory_overlay.png).

![Rigid-aligned EuRoC ground truth and OpenVINS estimated XY trajectories](./results/trajectory_overlay.png)

### 5.3 Comparison with the paper

The paper's ten-run mean stereo OpenVINS VIO result on V1_01_easy is 0.905° orientation ATE and 0.061 m position ATE [2, Table II]. It is not comparable to the local run as a successful benchmark: the measured 695.196 m translation ATE indicates substantial divergence. The 3.841° first-pose-aligned orientation ATE and 0.540° 1-second rotation RPE show that attitude tracking was comparatively more stable than position, but they do not establish successful VIO. Source inspection found that the completed run used static initialization even though dynamic initialization was enabled; explicitly dynamic partial trials did not resolve divergence. The remaining root cause is unresolved.

## 6. Comparison of the two methods

| Property | OpenVINS | VINS-Fusion |
|---|---|---|
| Sensors | Camera + IMU; mono/stereo options | Camera(s), optional IMU; mono/stereo, with additional sensor factors supported |
| Dataset used here / common benchmark | EuRoC V1_01_easy | EuRoC V1_01 (same sequence; paper labels do not append `_easy`) |
| Published same-sequence stereo VIO ATE | 0.905° / 0.061 m (orientation / position), OpenVINS paper Table II | 1.073° / 0.054 m, OpenVINS paper's VINS-Fusion row in Table II |
| Published average over common EuRoC set, stereo VIO | 1.454° / 0.055 m | 2.383° / 0.084 m |
| Runtime | Paper reports 1.9× real time for stereo VIO on Intel Xeon E3-1505M v6 @ 3.00 GHz, single-threaded; timing was not rigorously evaluated | No directly comparable EuRoC runtime/hardware figure reported in the cited paper |
| Hardware | Paper timing platform: Intel Xeon E3-1505M v6 @ 3.00 GHz; local run used 4 vCPUs and 3.8 GiB RAM on an Intel Core i5-5350U @ 1.80 GHz | EuRoC table does not report directly comparable hardware |
| Failure case / limitation | Runtime limited by OpenCV visual front end and SLAM-feature update; some algorithms could not run V2_03, which was excluded from the cross-method table | Stereo-only fails on aggressive V1_03 and V2_03 motion; authors attribute robustness gains to IMU-assisted tracking. Camera calibration is assumed known |
| Parameters a user must tune | **72 top-level entries** in the upstream `config/euroc_mav/estimator_config.yaml` at review time, including operational and optional entries; not all need retuning | **32 top-level entries** in the upstream EuRoC mono-IMU YAML at review time, including topics, paths, calibration, and optional flags; not all need retuning |
| My measured run | One full OpenVINS replay completed but diverged (695.196 m ATE); no successful accuracy result | No local VINS-Fusion run |

For V1_01_easy, neither published method dominates both metrics: VINS-Fusion's stereo result has 0.007 m (about 11%) lower position ATE (0.054 m versus 0.061 m), while OpenVINS has 0.168° (about 16%) lower orientation ATE (0.905° versus 1.073°). A plausible interpretation is that their different estimation architectures and tuning distribute error differently: OpenVINS uses an EKF/MSCKF update, whereas VINS-Fusion uses sliding-window nonlinear optimization; however, the paper's results do not isolate architecture as the cause, so this is not a causal conclusion. Across the paper's common EuRoC set, the OpenVINS stereo-VIO row reports lower mean position and orientation ATE than the VINS-Fusion row, suggesting better aggregate accuracy on that set, while the single-sequence result remains a trade-off. The comparison must also stay VIO-only because the OpenVINS authors exclude VINS-Fusion's non-real-time pose-graph output [2]. My local run diverged and therefore cannot be used to claim either method is more accurate.

## 7. Conclusion

OpenVINS and VINS-Fusion both combine image geometry with high-rate IMU measurements, but their back ends differ: OpenVINS is an EKF/MSCKF platform, while VINS-Fusion optimizes a sliding-window factor graph. The published EuRoC comparison shows favorable accuracy trade-offs for both systems, with OpenVINS reporting slightly lower orientation error and VINS-Fusion slightly lower position error on V1_01_easy.

This submission completes the engineering and reporting work required for the local experiment. The ROS 2 environment was built, the dataset was converted, the full replay was captured, and the visual and numerical evidence was preserved. The measured OpenVINS trajectory did not reproduce the paper's accuracy and should not be used as a claim of estimator success. It remains valuable as a documented negative result that identifies the need for further calibration and configuration diagnosis before a new benchmark is reported.

## References

[1] Course staff, “Odometry assignment, report version 2,” assignment handout, supplied PDF, pp. 1–6.  
[2] P. Geneva, K. Eckenhoff, W. Lee, Y. Yang, and G. Huang, “OpenVINS: A Research Platform for Visual-Inertial Estimation,” *Proc. IEEE International Conference on Robotics and Automation (ICRA)*, 2020, pp. 4666–4672, doi: [10.1109/ICRA40945.2020.9196524](https://doi.org/10.1109/ICRA40945.2020.9196524). [Paper PDF](https://yangyulin.net/papers/2020_icra_ov.pdf).  
[3] T. Qin, J. Pan, S. Cao, and S. Shen, “A General Optimization-based Framework for Local Odometry Estimation with Multiple Sensors,” *arXiv:1901.03638*, 2019. [Paper](https://arxiv.org/abs/1901.03638).  
[4] RPNG, “OpenVINS Simple Tutorial (ROS 2 / EuRoC),” [documentation](https://docs.openvins.com/gs-tutorial.html).  
[5] RPNG, “OpenVINS,” [source repository](https://github.com/rpng/open_vins).  
[6] Y. Fu, “vins_fusion_ros2,” [ROS 2 adaptation and EuRoC configuration](https://github.com/yangfuyuan/vins_fusion_ros2).  
[7] M. Burri *et al*., “The EuRoC micro aerial vehicle datasets,” *International Journal of Robotics Research*, vol. 35, no. 10, pp. 1157–1163, 2016. [ETH ASL dataset page](https://projects.asl.ethz.ch/datasets/euroc-mav/); [official ETH Research Collection record and downloads](https://doi.org/10.3929/ethz-b-000690084).  
[8] M. Grupp, “evo: Python package for the evaluation of odometry and SLAM,” [source repository](https://github.com/MichaelGrupp/evo).

## Appendix A — Supplemental handheld PhoneVIO capture

**Evidence received:** the `1126770507/` folder contains a 31.21-second RGB recording, per-frame camera/ARKit pose and intrinsics, camera settings, IMU samples, guidance logs, and PhoneVIO live/offline trajectory, map, and summary exports. The exported camera matrix is

`K = [[1532.9203, 0, 967.3747], [0, 1532.9203, 716.1163], [0, 0, 1]]`

The CSV also contains per-frame focal lengths and principal points. This documents the intrinsics available to the phone app; the folder does not include an independent checkerboard calibration procedure, phone model/OS details, or a ROS camera calibration file.

| Export | Frames / map | Estimated path length | Start-to-end separation | Other recorded evidence |
|---|---:|---:|---:|---|
| PhoneVIO offline | 469 poses; 2 map segments | 9.835 m | 0.227 m | Loop closing enabled; 4 loop places recognized; summary reports 1.660 m RMSE against the phone's ARKit poses |
| PhoneVIO live | 938 poses; 2 map segments | 9.505 m | 1.144 m | Located share 89.1%; summary reports a 3.43 s map-loss interval bridged by the accelerometer |

The offline export reports map loss at about 17.47 s and a new map segment at 17.54 s; its summary later reports four recognized loop places. The live export reports map loss around 14.97 s and a new segment around 18.87 s. The smaller offline endpoint separation is consistent with its loop-closing optimization, while the live and offline runs are two outputs from the same recording—not independent repetitions or a controlled parameter sweep. The plot below presents each saved XY path in its own coordinate frame; the panels are not registered to each other.

![PhoneVIO live and offline XY trajectory exports](./results/phone_vio_live_vs_offline.png)

**Scope and limitations:** the 0.227 m offline value is the estimator's start-to-end separation, not ground-truth endpoint error. The `arkit` RMSE is a comparison with ARKit poses from the same phone recording, not independent motion-capture ground truth; it is therefore not reported as the assignment's ground-truth ATE/RPE. The RGB file is present, but the available exports do not independently establish that the physical path started and ended at the same A4 sheet. No handheld RViz recording or ROS/OpenVINS run is included in this folder. This is genuine supplementary handheld evidence, but it does not by itself satisfy the complete ROS/RViz closed-loop bonus workflow.

## Appendix B — Additional analysis: sensitivity study

The same recording gives a useful, though not controlled, comparison of the app's live and offline products. The live export contains 938 poses and ends 1.144 m from its starting pose after a 9.505 m path. The offline export contains 469 poses and ends 0.227 m from its starting pose after a 9.835 m path; its summary says loop closing was enabled and four loop places were recognized. The live summary reports that tracking was located for 89.1% of frames and that a 3.43 s gap was bridged inertially. This comparison is not a controlled parameter sensitivity study: both products come from one recording, the trajectories are not ground-truth referenced, and the exported app configuration does not provide a controlled parameter change. It suggests offline loop closure improves self-consistency for this recording, but does not establish absolute accuracy. Repeated runs with one changed parameter remain outstanding.
