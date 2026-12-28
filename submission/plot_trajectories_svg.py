#!/usr/bin/env python3
"""Plot aligned EuRoC ground truth and OpenVINS TUM trajectories as SVG."""

from __future__ import annotations

import argparse
from pathlib import Path

from evaluate_trajectories import align, associate, load_tum


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("groundtruth", type=Path)
    parser.add_argument("estimate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--tolerance", type=float, default=0.02)
    args = parser.parse_args()

    reference, estimate = associate(
        load_tum(args.groundtruth), load_tum(args.estimate), args.tolerance
    )
    estimate = align(reference, estimate)
    points = [*reference[:, 1:3], *estimate[:, 1:3]]
    xmin = min(float(point[0]) for point in points)
    xmax = max(float(point[0]) for point in points)
    ymin = min(float(point[1]) for point in points)
    ymax = max(float(point[1]) for point in points)
    span = max(xmax - xmin, ymax - ymin, 1e-6)
    pad_data = span * 0.08
    xmin, xmax = xmin - pad_data, xmax + pad_data
    ymin, ymax = ymin - pad_data, ymax + pad_data

    width, height = 1000, 760
    left, right, top, bottom = 90, 40, 75, 90
    plot_w, plot_h = width - left - right, height - top - bottom
    scale = min(plot_w / (xmax - xmin), plot_h / (ymax - ymin))
    used_w, used_h = scale * (xmax - xmin), scale * (ymax - ymin)
    offset_x = left + (plot_w - used_w) / 2
    offset_y = top + (plot_h - used_h) / 2

    def project(x, y):
        return offset_x + (x - xmin) * scale, offset_y + (ymax - y) * scale

    def polyline(data, color):
        coords = [project(float(row[1]), float(row[2])) for row in data]
        joined = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        return f'<polyline points="{joined}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="500" y="34" text-anchor="middle" font-family="sans-serif" font-size="23" font-weight="bold">EuRoC V1_01_easy — aligned XY trajectory</text>',
    ]
    x0, y0 = project(xmin, ymin)
    x1, y1 = project(xmax, ymax)
    parts.extend(
        [
            f'<rect x="{x0:.2f}" y="{y1:.2f}" width="{x1-x0:.2f}" height="{y0-y1:.2f}" fill="#fbfcfe" stroke="#555"/>',
            polyline(reference, "#1f77b4"),
            polyline(estimate, "#d62728"),
            f'<text x="{left + 8}" y="{height-26}" font-family="sans-serif" font-size="16">X (m)</text>',
            f'<text x="22" y="{height/2}" transform="rotate(-90 22 {height/2})" font-family="sans-serif" font-size="16">Y (m)</text>',
            f'<line x1="{width-290}" y1="55" x2="{width-255}" y2="55" stroke="#1f77b4" stroke-width="3"/>',
            f'<text x="{width-245}" y="61" font-family="sans-serif" font-size="15">Ground truth</text>',
            f'<line x1="{width-145}" y1="55" x2="{width-110}" y2="55" stroke="#d62728" stroke-width="3"/>',
            f'<text x="{width-100}" y="61" font-family="sans-serif" font-size="15">OpenVINS</text>',
            f'<text x="{width/2}" y="{height-25}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#555">Rigid SE(3) alignment; {len(reference)} timestamp-associated poses</text>',
            '</svg>',
        ]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(parts))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
