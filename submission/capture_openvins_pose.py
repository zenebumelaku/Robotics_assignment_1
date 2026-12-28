#!/usr/bin/env python3
"""Save OpenVINS PoseWithCovarianceStamped messages in TUM trajectory format."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped
from rclpy.node import Node


class PoseRecorder(Node):
    def __init__(self, topic: str, output: Path) -> None:
        super().__init__("openvins_pose_recorder")
        output.parent.mkdir(parents=True, exist_ok=True)
        self.stream = output.open("w", newline="")
        self.writer = csv.writer(self.stream, delimiter=" ", lineterminator="\n")
        self.count = 0
        self.subscription = self.create_subscription(
            PoseWithCovarianceStamped, topic, self.on_pose, 20
        )

    def on_pose(self, message: PoseWithCovarianceStamped) -> None:
        pose = message.pose.pose
        stamp = message.header.stamp.sec + message.header.stamp.nanosec * 1e-9
        self.writer.writerow(
            (
                f"{stamp:.9f}",
                f"{pose.position.x:.9f}",
                f"{pose.position.y:.9f}",
                f"{pose.position.z:.9f}",
                f"{pose.orientation.x:.9f}",
                f"{pose.orientation.y:.9f}",
                f"{pose.orientation.z:.9f}",
                f"{pose.orientation.w:.9f}",
            )
        )
        self.stream.flush()
        self.count += 1

    def close(self) -> None:
        self.stream.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--topic", default="/ov_msckf/poseimu")
    args = parser.parse_args()

    rclpy.init()
    recorder = PoseRecorder(args.topic, args.output)
    try:
        rclpy.spin(recorder)
    except KeyboardInterrupt:
        pass
    finally:
        recorder.close()
        recorder.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
        print(f"Saved {recorder.count} poses to {args.output}")


if __name__ == "__main__":
    main()
