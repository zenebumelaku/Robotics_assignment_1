# Assignment 1 — Combination 20

**Student:** Zenebu Melaku  
**Student ID:** UGR/6058/16

## Included

- `assignment-1-report.pdf` — final report with reproducibility details, measured ATE/RPE, paper comparisons, and embedded trajectory plot.
- `assignment-1-report.md` — report source.
- `assignment-1-findings.pptx` and `assignment-1-findings.pdf` — seven-slide findings presentation.
- `assignment-1-presentation-script.md` — timed five-minute talk track aligned to the seven slides.
- `results/rviz_trajectory.mp4` — complete 145.595-second EuRoC bag replay shown in RViz; playback was at 0.25× and the file includes the terminal and desktop view.
- `results/trajectory_overlay.png` — estimated trajectory against ground truth.
- `results/openvins_estimate_v1_01_easy_fixed_calibration.tum`, `results/groundtruth_v1_01_easy_final.tum`, and `results/openvins_evaluation.txt` — measured estimate, ground truth, and metrics.
- `1126770507/` — supplemental phone-native handheld capture, camera/IMU logs, and PhoneVIO live/offline map and trajectory exports. The report labels these as supplementary evidence, not as a ROS/OpenVINS run or ground-truth benchmark.
- `results/phone_vio_live_vs_offline.svg` — XY views of the two exported phone trajectories in their separate local frames.
- `results/phone_vio_live_vs_offline.png` — raster version of the supplemental comparison figure embedded in the report.
- `plot_phone_vio_comparison.py` — regenerates the supplementary PNG plot from the PhoneVIO trajectory exports.
- `plot_phone_vio_comparison-docs.pdf` and `plot_phone_vio_comparison-docs.md` — usage documentation for the plotting script.
- `config/` and the included Python utilities — configuration, dataset conversion, pose capture, and evaluation tools.

The full replay completed, but the local estimated position diverged substantially. The report identifies this as a negative result and does not claim estimator accuracy. The ATE/RPE values are from the completed headless replay; the screen recording is a separate replay using the same full-run YAML. The phone capture's offline estimate has a reported 0.227 m start-to-end separation after loop closure; its live estimate has 1.144 m. These are estimator self-consistency values, not ground-truth endpoint errors, and no handheld RViz capture is included.
