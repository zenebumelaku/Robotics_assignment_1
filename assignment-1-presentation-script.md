# Five-minute presentation script

**Presenter:** Zenebu Melaku · **ID:** UGR/6058/16  
**Timing:** seven slides, approximately 5 minutes

### Slide 1 — Visual–inertial odometry (0:00–0:35)

Hello, I’m Zenebu Melaku. This presentation summarizes my OpenVINS replication on the EuRoC V1_01_easy sequence and compares the method with VINS-Fusion. The main outcome is mixed: the ROS 2 pipeline completed a full replay, but the estimated position was not accurate. The translation ATE RMSE was 695.196 meters, so I report this as a negative accuracy result rather than presenting the run as a successful benchmark. The distinction between completing a pipeline and validating its estimate is central to this work.

### Slide 2 — Key concepts (0:35–1:20)

Visual odometry tracks image features across frames and uses camera geometry to estimate how the camera moved. Lidar odometry instead aligns point clouds or geometric structures and accumulates the resulting poses. A camera and an IMU complement each other: the IMU supplies high-rate motion prediction between images, while visual measurements can correct inertial drift. But an IMU is not an absolute position sensor, so bias and integration errors still accumulate. Both methods depend on calibration, timestamps, and informative observations. A glass corridor illustrates the challenge: reflections may look like moving visual features, while glass and parallel walls can produce unreliable or weak lidar constraints.

### Slide 3 — Methods and published findings (1:20–2:00)

OpenVINS uses an extended Kalman filter with MSCKF feature constraints. It propagates the inertial state, keeps a bounded set of recent poses, and uses tracked features to update that state. VINS-Fusion instead optimizes a sliding window of visual and preintegrated IMU factors, with an optional pose graph. In the published stereo VIO results on V1_01_easy, OpenVINS reports 0.905 degrees orientation ATE and 0.061 meters position ATE; VINS-Fusion reports 1.073 degrees and 0.054 meters. So VINS-Fusion is a little better in position there, while OpenVINS is better in orientation. Across the paper’s common EuRoC set, the reported average favors OpenVINS on both metrics. These are paper results, not my local measurements.

### Slide 4 — Setup (2:00–2:40)

I ran OpenVINS in Ubuntu 22.04 with ROS 2 Humble inside Docker on a MacBook Air host, using the official EuRoC V1_01_easy stereo and IMU data. The run used the OpenVINS repository at commit 6948812, dated 2025.11.30, and replayed the 145.595-second sequence at one-quarter speed. The report records the CPU, memory, operating system, package versions, repository revision, and changed YAML settings. Changes included disabling calibration refinement, enabling the dynamic-initialization option, adjusting MLE refinement and thread counts, and matching camera tracking to 20 hertz. Importantly, the full-run log still selected static initialization, so the flag alone did not guarantee the intended branch.

### Slide 5 — Challenges and fixes (2:40–3:25)

The setup had several practical obstacles. Docker was initially unavailable, and pasted terminal prompt text was mistakenly treated as a command. A full Git clone ended with a TLS early-EOF, so I used a shallow clone pinned to the required revision. Missing Ceres dependencies were addressed by refreshing package metadata and installing the required system packages; a parallel build was reduced to one job after the higher-worker build was killed. A dataset URL returned 404, so I used the official ETH archive and converted the image and sensor CSV data into a ROS 2 bag. The major unresolved issue is estimator divergence. Diagnostic trials confirmed dynamic initialization after changing its IMU threshold, but did not produce a successful full-sequence estimate. I therefore do not claim a root cause that the evidence cannot support.

### Slide 6 — Measured result (3:25–4:15)

The complete replay produced 2,519 captured poses, with 2,502 associated to ground truth. Translation ATE RMSE was 695.196 meters. At a one-second interval, translation RPE RMSE was 18.990 meters, while rotation RPE RMSE was 0.540 degrees. The estimate’s final position was roughly 2.2 kilometers from the origin. The plot and RViz recording preserve this behavior. ATE measures globally aligned position disagreement; RPE measures error accumulated over a fixed time interval. The relatively stable short-interval rotation result does not rescue the position estimate. This is why a visually plausible segment or a running node cannot substitute for numerical evaluation against ground truth.

### Slide 7 — Takeaways and supplemental phone capture (4:15–5:00)

My main takeaway is to preserve reproducibility, compare both ATE and RPE, and separate execution success from estimation accuracy. A next diagnostic run should log the selected initializer and initial velocity, then change one calibration or timing parameter at a time and repeat the full sequence. I also added a separate phone-native capture: its PhoneVIO offline output reports 0.227 meters start-to-end separation, versus 1.144 meters for its live output. That is a same-recording self-consistency comparison, not ground-truth error; it is not an OpenVINS run and has no handheld RViz recording. The report labels those limits explicitly. Thank you.
