# Assignment 1 — Combination 20

**Student:** Zenebu Melaku  
**Student ID:** UGR/6058/16

## Included

- `assignment-1-report.pdf` — final report with reproducibility details, measured ATE/RPE, paper comparisons, and embedded trajectory plot.
- `assignment-1-report.md` — report source.
- `results/rviz_trajectory.mp4` — complete 145.595-second EuRoC bag replay shown in RViz; playback was at 0.25× and the file includes the terminal and desktop view.
- `results/trajectory_overlay.png` — estimated trajectory against ground truth.
- `results/openvins_estimate_v1_01_easy_fixed_calibration.tum`, `results/groundtruth_v1_01_easy_final.tum`, and `results/openvins_evaluation.txt` — measured estimate, ground truth, and metrics.
- `config/` and the included Python utilities — configuration, dataset conversion, pose capture, and evaluation tools.

The full replay completed, but the local estimated position diverged substantially. The report identifies this as a negative result and does not claim estimator accuracy. The ATE/RPE values are from the completed headless replay; the screen recording is a separate replay using the same full-run YAML.
