#!/usr/bin/env python3
"""Republish captured TUM trajectories as ROS 2 Path messages for RViz."""

from __future__ import annotations

import argparse
from pathlib import Path

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Path as PathMessage
from rclpy.node import Node


def read_path(path: Path, stride: int = 1) -> PathMessage:
    result = PathMessage()
    result.header.frame_id = "global"
    with path.open() as stream:
        for index, line in enumerate(stream):
            if index % stride:
                continue
            values = line.split()
            if len(values) != 8:
                continue
            timestamp = float(values[0])
            seconds = int(timestamp)
            pose = PoseStamped()
            pose.header.frame_id = "global"
            pose.header.stamp.sec = seconds
            pose.header.stamp.nanosec = int(round((timestamp - seconds) * 1e9))
            pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = map(
                float, values[1:4]
            )
            pose.pose.orientation.x, pose.pose.orientation.y, pose.pose.orientation.z, pose.pose.orientation.w = map(
                float, values[4:8]
            )
            result.poses.append(pose)
            result.header.stamp = pose.header.stamp
    return result


class PathPublisher(Node):
    def __init__(self, estimate: PathMessage, groundtruth: PathMessage) -> None:
        super().__init__("trajectory_path_republisher")
        self.estimate_pub = self.create_publisher(PathMessage, "/ov_msckf/pathimu", 1)
        self.groundtruth_pub = self.create_publisher(PathMessage, "/ov_msckf/pathgt", 1)
        self.estimate = estimate
        self.groundtruth = groundtruth
        self.timer = self.create_timer(1.0, self.publish_paths)
        self.publish_paths()

    def publish_paths(self) -> None:
        self.estimate_pub.publish(self.estimate)
        self.groundtruth_pub.publish(self.groundtruth)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("estimate", type=Path)
    parser.add_argument("groundtruth", type=Path)
    parser.add_argument("--groundtruth-stride", type=int, default=10)
    args = parser.parse_args()

    rclpy.init()
    node = PathPublisher(
        read_path(args.estimate), read_path(args.groundtruth, args.groundtruth_stride)
    )
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
