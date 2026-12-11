"""ROS 2 node that sits between a velocity source and the robot and blocks unsafe commands."""

import math
from typing import Optional

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

from tb3_safety_filter.safety_logic import closest_front_distance, limit_linear_velocity


class SafetyFilter(Node):
    """Forward cmd_vel_raw to cmd_vel, but stop forward motion near obstacles."""

    def __init__(self) -> None:
        super().__init__('safety_filter')

        # Defaults here, real values come from config/safety_filter.yaml.
        self.declare_parameter('stop_distance', 0.4)     # m
        self.declare_parameter('front_angle_deg', 20.0)  # +- degrees around the front
        self.stop_distance = self.get_parameter('stop_distance').value
        self.front_angle = math.radians(self.get_parameter('front_angle_deg').value)

        # None until the first scan arrives. Without a scan we cannot judge
        # safety, so forward motion is blocked (fail-safe).
        self.closest: Optional[float] = None

        # Scan: sensor_data QoS (best effort, small queue). Only the latest
        # scan matters, a dropped one is acceptable.
        self.scan_sub = self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

        # Commands: default QoS (reliable, queue 10). Every command should
        # arrive, and teleop_keyboard publishes with the same settings.
        # TurtleBot3 on Jazzy uses TwistStamped (not Twist) on cmd_vel.
        self.cmd_sub = self.create_subscription(
            TwistStamped, 'cmd_vel_raw', self.on_cmd, 10)
        self.cmd_pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)

        self.get_logger().info(
            f'Safety filter ready: stop_distance={self.stop_distance:.2f} m, '
            f'front_angle=+-{math.degrees(self.front_angle):.0f} deg')

    def on_scan(self, scan: LaserScan) -> None:
        """Store the closest obstacle distance in front."""
        self.closest = closest_front_distance(
            scan.ranges, scan.angle_increment, self.front_angle)

    def on_cmd(self, cmd: TwistStamped) -> None:
        """Check an incoming command and publish the (possibly limited) result."""
        if self.closest is None:
            closest = 0.0  # no scan yet -> treat as blocked
            self.get_logger().warn(
                'No scan received yet, blocking forward motion',
                throttle_duration_sec=1.0)
        else:
            closest = self.closest

        requested = cmd.twist.linear.x
        cmd.twist.linear.x = limit_linear_velocity(requested, closest, self.stop_distance)
        if cmd.twist.linear.x != requested:
            self.get_logger().warn(
                f'BLOCKED forward {requested:.2f} m/s, obstacle at {closest:.2f} m',
                throttle_duration_sec=1.0)
        self.cmd_pub.publish(cmd)


def main() -> None:
    """Start the node and spin until Control + C."""
    rclpy.init()
    rclpy.spin(SafetyFilter())
    rclpy.shutdown()
