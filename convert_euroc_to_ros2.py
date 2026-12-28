#!/usr/bin/env python3
"""Create an OpenVINS-compatible ROS 2 bag from one raw EuRoC sequence."""

from __future__ import annotations

import argparse
import csv
import heapq
from pathlib import Path
from typing import Iterator

import rosbag2_py
from PIL import Image as PILImage
from rclpy.serialization import serialize_message
from sensor_msgs.msg import Image, Imu


def rows(path: Path) -> Iterator[list[str]]:
    with path.open(newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        yield from (row for row in reader if row)


def camera_records(topic: str, camera_dir: Path):
    for row in rows(camera_dir / "data.csv"):
        yield int(row[0]), topic, "image", camera_dir / "data" / row[1]


def imu_records(imu_dir: Path):
    for row in rows(imu_dir / "data.csv"):
        values = tuple(float(value) for value in row[1:7])
        yield int(row[0]), "/imu0", "imu", values


def stamp(message, timestamp_ns: int) -> None:
    message.header.stamp.sec, message.header.stamp.nanosec = divmod(
        timestamp_ns, 1_000_000_000
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("sequence", type=Path, help="V1_01_easy/mav0 directory")
    parser.add_argument("output", type=Path, help="new ROS 2 bag directory")
    args = parser.parse_args()

    sequence = args.sequence
    if not all((sequence / sensor).is_dir() for sensor in ("cam0", "cam1", "imu0")):
        raise SystemExit(f"Expected cam0, cam1, and imu0 under {sequence}")
    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite existing output: {args.output}")

    writer = rosbag2_py.SequentialWriter()
    writer.open(
        rosbag2_py.StorageOptions(uri=str(args.output), storage_id="sqlite3"),
        rosbag2_py.ConverterOptions("", ""),
    )
    writer.create_topic(
        rosbag2_py.TopicMetadata(
            name="/cam0/image_raw", type="sensor_msgs/msg/Image", serialization_format="cdr"
        )
    )
    writer.create_topic(
        rosbag2_py.TopicMetadata(
            name="/cam1/image_raw", type="sensor_msgs/msg/Image", serialization_format="cdr"
        )
    )
    writer.create_topic(
        rosbag2_py.TopicMetadata(
            name="/imu0", type="sensor_msgs/msg/Imu", serialization_format="cdr"
        )
    )

    merged = heapq.merge(
        camera_records("/cam0/image_raw", sequence / "cam0"),
        camera_records("/cam1/image_raw", sequence / "cam1"),
        imu_records(sequence / "imu0"),
        key=lambda record: record[0],
    )
    counts = {"image": 0, "imu": 0}
    for timestamp_ns, topic, kind, data in merged:
        if kind == "image":
            with PILImage.open(data) as source:
                image = source.convert("L")
                width, height = image.size
                message = Image()
                stamp(message, timestamp_ns)
                message.header.frame_id = topic.split("/")[1]
                message.height = height
                message.width = width
                message.encoding = "mono8"
                message.is_bigendian = 0
                message.step = width
                message.data = image.tobytes()
        else:
            wx, wy, wz, ax, ay, az = data
            message = Imu()
            stamp(message, timestamp_ns)
            message.header.frame_id = "imu0"
            message.orientation_covariance[0] = -1.0
            message.angular_velocity.x = wx
            message.angular_velocity.y = wy
            message.angular_velocity.z = wz
            message.linear_acceleration.x = ax
            message.linear_acceleration.y = ay
            message.linear_acceleration.z = az
        writer.write(topic, serialize_message(message), timestamp_ns)
        counts[kind] += 1

    print(f"Wrote {args.output}: {counts['image']} images, {counts['imu']} IMU samples")


if __name__ == "__main__":
    main()
