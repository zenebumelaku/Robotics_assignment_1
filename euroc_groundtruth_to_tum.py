#!/usr/bin/env python3
"""Convert a EuRoC state_groundtruth_estimate0/data.csv to TUM format."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("tum_file", type=Path)
    args = parser.parse_args()

    args.tum_file.parent.mkdir(parents=True, exist_ok=True)
    with args.csv_file.open(newline="") as source, args.tum_file.open("w") as output:
        rows = csv.reader(source)
        next(rows)
        for row in rows:
            if not row:
                continue
            timestamp = int(row[0]) * 1e-9
            px, py, pz = (float(value) for value in row[1:4])
            qw, qx, qy, qz = (float(value) for value in row[4:8])
            output.write(
                f"{timestamp:.9f} {px:.9f} {py:.9f} {pz:.9f} "
                f"{qx:.9f} {qy:.9f} {qz:.9f} {qw:.9f}\n"
            )

    print(f"Wrote {args.tum_file}")


if __name__ == "__main__":
    main()
