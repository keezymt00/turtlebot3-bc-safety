"""Drive the TurtleBot3 straight ahead and stop in front of obstacles."""

import math

import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class ObstacleStop(Node):
    """Read the laser scan, drive forward, stop if something is too close in front."""

    def __init__(self) -> None:
        super().__init__('obstacle_stop')

        # Parameters with defaults (no magic numbers in the code).
        # Override at startup, e.g.: --ros-args -p stop_distance:=0.6
        self.declare_parameter('forward_speed', 0.15)    # m/s
        self.declare_parameter('stop_distance', 0.4)     # m
        self.declare_parameter('front_angle_deg', 20.0)  # +- degrees around the front

        # Scan: sensor_data QoS (best effort, small queue). For sensor data only
        # the latest value matters, so a dropped message is acceptable.
        self.sub = self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

        # Velocity command: default QoS (reliable, queue 10), like teleop_keyboard.
        # TurtleBot3 on Jazzy expects TwistStamped (not Twist) on cmd_vel.
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)

    def on_scan(self, scan: LaserScan) -> None:
        """Compute the closest obstacle in front and publish a velocity command."""
        forward_speed = self.get_parameter('forward_speed').value
        stop_distance = self.get_parameter('stop_distance').value
        front_angle = math.radians(self.get_parameter('front_angle_deg').value)

        # Index 0 = front. How many beams cover +-front_angle?
        # (On the TurtleBot3, 1 beam = 1 degree, so n = 20.)
        n = int(front_angle / scan.angle_increment)
        front = scan.ranges[-n:] + scan.ranges[:n]

        # Drop invalid readings: 0 = no echo, inf = nothing in range.
        valid = [r for r in front if r > 0.0 and math.isfinite(r)]
        closest = min(valid) if valid else math.inf

        cmd = TwistStamped()
        cmd.header.stamp = self.get_clock().now().to_msg()
        if closest < stop_distance:
            cmd.twist.linear.x = 0.0
            self.get_logger().info(f'STOP  - obstacle at {closest:.2f} m')
        else:
            cmd.twist.linear.x = forward_speed
            self.get_logger().info(f'DRIVE - closest obstacle {closest:.2f} m')
        self.pub.publish(cmd)


def main() -> None:
    """Start the node and spin until Control + C."""
    rclpy.init()
    rclpy.spin(ObstacleStop())
    rclpy.shutdown()
