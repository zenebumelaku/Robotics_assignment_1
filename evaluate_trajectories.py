#!/usr/bin/env python3
"""Compute rigid-aligned ATE and 1-second RPE from two TUM trajectories."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np


def load_tum(path: Path):
    data = np.loadtxt(path, comments="#", dtype=float)
    if data.ndim == 1:
        data = data[None, :]
    if data.shape[1] != 8:
        raise ValueError(f"{path} must have 8 TUM columns")
    order = np.argsort(data[:, 0])
    data = data[order]
    # TUM stores qx,qy,qz,qw; the internal helpers use qw,qx,qy,qz.
    data[:, 4:8] = data[:, [7, 4, 5, 6]]
    quats = data[:, 4:8]
    norms = np.linalg.norm(quats, axis=1)
    if np.any(norms == 0):
        raise ValueError(f"{path} contains a zero quaternion")
    data[:, 4:8] = quats / norms[:, None]
    return data


def associate(reference, estimate, tolerance: float):
    pairs = []
    j = 0
    for i, timestamp in enumerate(estimate[:, 0]):
        while j + 1 < len(reference) and abs(reference[j + 1, 0] - timestamp) <= abs(
            reference[j, 0] - timestamp
        ):
            j += 1
        if abs(reference[j, 0] - timestamp) <= tolerance:
            pairs.append((j, i))
    if len(pairs) < 3:
        raise ValueError(f"Only {len(pairs)} timestamp pairs within {tolerance}s")
    ref_ids, est_ids = np.asarray(pairs).T
    return reference[ref_ids], estimate[est_ids]


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return np.array(
        [
            aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
        ]
    )


def qinv(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def rotation_matrix(q):
    w, x, y, z = q
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def angle_between(a, b):
    dot = np.clip(abs(float(np.dot(a, b))), 0.0, 1.0)
    return 2.0 * math.acos(dot)


def align(reference, estimate):
    p_ref = reference[:, 1:4]
    p_est = estimate[:, 1:4]
    mean_ref = p_ref.mean(axis=0)
    mean_est = p_est.mean(axis=0)
    u, _, vt = np.linalg.svd((p_est - mean_est).T @ (p_ref - mean_ref))
    rotation = vt.T @ u.T
    if np.linalg.det(rotation) < 0:
        vt[-1, :] *= -1
        rotation = vt.T @ u.T
    translation = mean_ref - rotation @ mean_est
    aligned = estimate.copy()
    aligned[:, 1:4] = p_est @ rotation.T + translation
    q_align = matrix_to_quaternion(rotation)
    aligned[:, 4:8] = np.asarray([qmul(q_align, q) for q in estimate[:, 4:8]])
    return aligned


def matrix_to_quaternion(r):
    trace = float(np.trace(r))
    if trace > 0:
        s = math.sqrt(trace + 1.0) * 2
        q = np.array([0.25 * s, (r[2, 1] - r[1, 2]) / s,
                      (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s])
    else:
        index = int(np.argmax(np.diag(r)))
        if index == 0:
            s = math.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2]) * 2
            q = np.array([(r[2, 1] - r[1, 2]) / s, 0.25 * s,
                          (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s])
        elif index == 1:
            s = math.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2]) * 2
            q = np.array([(r[0, 2] - r[2, 0]) / s, (r[0, 1] + r[1, 0]) / s,
                          0.25 * s, (r[1, 2] + r[2, 1]) / s])
        else:
            s = math.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1]) * 2
            q = np.array([(r[1, 0] - r[0, 1]) / s, (r[0, 2] + r[2, 0]) / s,
                          (r[1, 2] + r[2, 1]) / s, 0.25 * s])
    return q / np.linalg.norm(q)


def one_second_pairs(timestamps, delta: float, tolerance: float):
    pairs = []
    j = 0
    for i, timestamp in enumerate(timestamps):
        target = timestamp + delta
        while j + 1 < len(timestamps) and abs(timestamps[j + 1] - target) <= abs(
            timestamps[j] - target
        ):
            j += 1
        if j > i and abs(timestamps[j] - target) <= tolerance:
            pairs.append((i, j))
    return pairs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("groundtruth", type=Path)
    parser.add_argument("estimate", type=Path)
    parser.add_argument("--associate-tolerance", type=float, default=0.02)
    parser.add_argument("--delta-seconds", type=float, default=1.0)
    parser.add_argument("--rpe-tolerance", type=float, default=0.05)
    args = parser.parse_args()

    reference, estimate = associate(
        load_tum(args.groundtruth), load_tum(args.estimate), args.associate_tolerance
    )
    aligned = align(reference, estimate)
    position_errors = np.linalg.norm(aligned[:, 1:4] - reference[:, 1:4], axis=1)
    orientation_errors = np.asarray(
        [angle_between(a[4:8], b[4:8]) for a, b in zip(reference, aligned)]
    )
    # Report a separate orientation-only gauge alignment as well. If a position
    # trajectory has diverged, the positional Horn rotation can be meaningless
    # for interpreting the independently observed attitude estimates.
    q_orientation_align = qmul(reference[0, 4:8], qinv(estimate[0, 4:8]))
    orientation_aligned = np.asarray(
        [qmul(q_orientation_align, q) for q in estimate[:, 4:8]]
    )
    orientation_only_errors = np.asarray(
        [angle_between(a[4:8], q) for a, q in zip(reference, orientation_aligned)]
    )
    pairs = one_second_pairs(reference[:, 0], args.delta_seconds, args.rpe_tolerance)
    translation_rpe = []
    rotation_rpe = []
    for first, second in pairs:
        ref_q0, ref_q1 = reference[first, 4:8], reference[second, 4:8]
        est_q0, est_q1 = aligned[first, 4:8], aligned[second, 4:8]
        ref_rel_q = qmul(qinv(ref_q0), ref_q1)
        est_rel_q = qmul(qinv(est_q0), est_q1)
        ref_rel_p = rotation_matrix(qinv(ref_q0)) @ (
            reference[second, 1:4] - reference[first, 1:4]
        )
        est_rel_p = rotation_matrix(qinv(est_q0)) @ (
            aligned[second, 1:4] - aligned[first, 1:4]
        )
        translation_rpe.append(np.linalg.norm(est_rel_p - ref_rel_p))
        rotation_rpe.append(angle_between(ref_rel_q, est_rel_q))

    if not pairs:
        raise ValueError("No timestamp pairs found for the requested RPE delta")
    print(f"Associated poses: {len(reference)}")
    print(f"Rigid SE(3) aligned translation ATE RMSE: {np.sqrt(np.mean(position_errors**2)):.6f} m")
    print(f"Rigid SE(3) aligned orientation ATE RMSE: {math.degrees(np.sqrt(np.mean(orientation_errors**2))):.6f} deg")
    print(f"First-pose-aligned orientation ATE RMSE: {math.degrees(np.sqrt(np.mean(orientation_only_errors**2))):.6f} deg")
    print(f"RPE delta: {args.delta_seconds:g} s; pairs: {len(pairs)}")
    print(f"Translation RPE RMSE: {np.sqrt(np.mean(np.square(translation_rpe))):.6f} m")
    print(f"Rotation RPE RMSE: {math.degrees(np.sqrt(np.mean(np.square(rotation_rpe)))):.6f} deg")


if __name__ == "__main__":
    main()
