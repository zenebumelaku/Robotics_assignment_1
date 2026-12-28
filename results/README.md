# EuRoC V1_01_easy run artifacts

The estimate below is a complete replay with a negative accuracy result. It is retained so the divergence and reported metrics can be independently inspected; it is not presented as a valid benchmark result.

## Run configuration

- Dataset: EuRoC MAV Vicon Room 1, V1_01_easy, 145.595 s.
- Bag: ROS 2 SQLite, 29,120 IMU messages, 2,912 images per camera (34,944 messages total).
- Estimator: OpenVINS commit `69488123ed9362dd44b6f28e7f4680abbff1442b`, ROS 2 Humble, stereo + IMU.
- Dynamic initialization enabled; official EuRoC camera calibration fixed; 200 feature points per camera; 20 Hz feature tracking; two OpenCV threads.
- Playback: `ros2 bag play /tmp/euroc/V1_01_easy_ros2 --rate 0.25 --disable-keyboard-controls`.
- The pose recorder was verified as the sole `/ov_msckf/poseimu` subscriber before playback. No queue-starvation warnings were logged.

## Result

The recorder saved 2,519 poses; 2,502 associated with ground truth within 0.02 s. The final position estimate was approximately 2.2 km from its local origin, so the run is a failure.

Rigid SE(3)-aligned translation ATE RMSE: 695.195987 m.  
Rigid SE(3)-aligned orientation ATE RMSE: 173.839256 deg.  
First-pose-aligned orientation ATE RMSE: 3.840751 deg.  
1-second translation RPE RMSE: 18.989858 m.  
1-second rotation RPE RMSE: 0.539881 deg.

The position-based global rotation is misleading for attitude when the position track has diverged; the separate first-pose-aligned attitude metric is included for context. The root cause remains unresolved.

## Files

- `openvins_estimate_v1_01_easy_fixed_calibration.tum` — captured estimate.
- `groundtruth_v1_01_easy_final.tum` — EuRoC ground truth converted to TUM.
- `openvins_evaluation.txt` — evaluator output.
- `trajectory_overlay.svg` and `.png` — aligned XY estimate/ground-truth overlay.
- `rviz_trajectory.png` — actual post-run RViz screenshot.
- `rviz_trajectory.mp4` — 12-second post-run RViz screen recording; it does not depict live bag playback.
