# EuRoC V1_01_easy run artifacts

The estimate below is a complete replay with a negative accuracy result. It is retained so the divergence and reported metrics can be independently inspected; it is not presented as a valid benchmark result.

## Run configuration

- Dataset: EuRoC MAV Vicon Room 1, V1_01_easy, 145.595 s.
- Bag: ROS 2 SQLite, 29,120 IMU messages, 2,912 images per camera (34,944 messages total).
- Estimator: OpenVINS commit `69488123ed9362dd44b6f28e7f4680abbff1442b`, ROS 2 Humble, stereo + IMU.
- Exact full-run settings are in [estimator_config_failedrun.yaml](../config/euroc_mav_assignment/estimator_config_failedrun.yaml): 200 feature points per camera; 20 Hz tracking; two OpenCV threads; EuRoC camera calibration fixed; dynamic initialization flag set.
- Playback: `ros2 bag play /tmp/euroc/V1_01_easy_ros2 --rate 0.25 --disable-keyboard-controls`.
- The pose recorder was verified as the sole `/ov_msckf/poseimu` subscriber before playback. No queue-starvation warnings were logged.

## Result

The recorder saved 2,519 poses; 2,502 associated with ground truth within 0.02 s. The final position estimate was approximately 2.2 km from its local origin, so the run is a failure.

Rigid SE(3)-aligned translation ATE RMSE: 695.195987 m.  
Rigid SE(3)-aligned orientation ATE RMSE: 173.839256 deg.  
First-pose-aligned orientation ATE RMSE: 3.840751 deg.  
1-second translation RPE RMSE: 18.989858 m.  
1-second rotation RPE RMSE: 0.539881 deg.

The position-based global rotation is misleading for attitude when the position track has diverged; the separate first-pose-aligned attitude metric is included for context.

Source inspection showed the completed run actually selected the static initializer: the static IMU-threshold/disparity “jerk” branch takes precedence even when the dynamic flag is set. Its log reported zero initial velocity and no `[init-d]` output. Follow-up partial trials set `init_imu_thresh: 0.0` and confirmed dynamic initialization with nonzero velocity, but still diverged. Increasing the refinement budget to 2 seconds and enabling upstream online camera calibration also did not prevent early divergence. These partial retries are not substituted for the completed-run metrics above; the remaining cause is unresolved.

## Files

- `openvins_estimate_v1_01_easy_fixed_calibration.tum` — captured estimate.
- `groundtruth_v1_01_easy_final.tum` — EuRoC ground truth converted to TUM.
- `openvins_evaluation.txt` — evaluator output.
- `trajectory_overlay.png` — aligned XY estimate/ground-truth overlay used in the report.
- `rviz_trajectory.png` — actual post-run RViz screenshot.
- `rviz_trajectory.mp4` — 673.75-second full desktop recording containing a complete 145.595-second bag replay at 0.25×, with RViz and the bag-play terminal visible. This is a separate replay using the same full-run YAML; the reported ATE/RPE remains from the completed headless benchmark. The diverged path eventually extends outside the fixed-frame viewport.
- `rviz_trajectory.mp4` — the complete screen recording of the separate 145.595-second replay at 0.25× with the same full-run YAML; it is not the run used to compute the reported ATE/RPE values.
