#!/usr/bin/env python3
"""Plot PhoneVIO live and offline exports in their separate XY coordinate frames."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def load_xy(path: Path) -> list[tuple[float, float]]:
    points = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = line.split()
        if len(row) >= 4:
            points.append((float(row[1]), float(row[2])))
    if not points:
        raise ValueError(f"no timestamp/x/y/z rows found in {path}")
    return points


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = Path("/usr/share/fonts/truetype/dejavu") / name
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", type=Path, default=Path("1126770507/phone_vio/live_trajectory.txt"))
    parser.add_argument("--offline", type=Path, default=Path("1126770507/phone_vio/trajectory.txt"))
    parser.add_argument("--output", type=Path, default=Path("results/phone_vio_live_vs_offline.png"))
    args = parser.parse_args()

    records = [
        ("Live estimate", load_xy(args.live), "9.505 m", "1.144 m", "#2478b8"),
        ("Offline estimate", load_xy(args.offline), "9.835 m", "0.227 m", "#d96547"),
    ]
    width, height = 1200, 700
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((55, 35), "PhoneVIO: live and offline handheld trajectories", fill="#202a38", font=font(27, True))
    draw.text((55, 78), "Same recording; each panel has its own XY frame and is not ground-truth aligned", fill="#586474", font=font(15))

    panels = [(45, 130, 535, 565), (620, 130, 1110, 565)]
    for (title, points, path_len, closure, color), (x0, y0, x1, y1) in zip(records, panels, strict=True):
        draw.text((x0 + 5, y0), title, fill="#202a38", font=font(20, True))
        draw.text((x0 + 5, y0 + 30), f"Path {path_len} · endpoint separation {closure}", fill="#586474", font=font(14))
        left, top, right, bottom = x0 + 10, y0 + 65, x1 - 10, y1 - 15
        draw.rounded_rectangle((left, top, right, bottom), radius=12, fill="#fbfcfe", outline="#d6dce5", width=2)
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
        span_x = max(xmax - xmin, 1e-9)
        span_y = max(ymax - ymin, 1e-9)
        pad = 35
        scale = min((right - left - 2 * pad) / span_x, (bottom - top - 2 * pad) / span_y)
        plot_w, plot_h = span_x * scale, span_y * scale
        plot_left = left + ((right - left) - plot_w) / 2
        plot_top = top + ((bottom - top) - plot_h) / 2

        def screen(point: tuple[float, float]) -> tuple[float, float]:
            return (plot_left + (point[0] - xmin) * scale, plot_top + plot_h - (point[1] - ymin) * scale)

        cx, cy = (left + right) / 2, (top + bottom) / 2
        draw.line((left + 18, cy, right - 18, cy), fill="#e5e9ef", width=1)
        draw.line((cx, top + 18, cx, bottom - 18), fill="#e5e9ef", width=1)
        draw.line([screen(point) for point in points], fill=color, width=3, joint="curve")
        for point, fill in ((points[0], "#16845b"), (points[-1], "#b34a38")):
            px, py = screen(point)
            draw.ellipse((px - 6, py - 6, px + 6, py + 6), fill=fill, outline="white", width=2)
        draw.text((left + 8, bottom - 24), f"X {xmin:.2f} to {xmax:.2f} m", fill="#687587", font=font(11))
        draw.text((right - 8, bottom + 7), f"Y {ymin:.2f} to {ymax:.2f} m", fill="#687587", font=font(11), anchor="ra")

    draw.ellipse((65, 625, 77, 637), fill="#16845b")
    draw.text((85, 622), "start", fill="#586474", font=font(14))
    draw.ellipse((155, 625, 167, 637), fill="#b34a38")
    draw.text((175, 622), "end", fill="#586474", font=font(14))
    draw.text((1145, 622), "Source: 1126770507/phone_vio/*trajectory.txt", fill="#586474", font=font(13), anchor="ra")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output)


if __name__ == "__main__":
    main()
