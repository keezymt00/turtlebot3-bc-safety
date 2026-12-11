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

        # Parameter mit Default-Werten (keine Magic Numbers im Code).
        # Aendern beim Start z. B. mit: --ros-args -p stop_distance:=0.6
        self.declare_parameter('forward_speed', 0.15)    # m/s
        self.declare_parameter('stop_distance', 0.4)     # m
        self.declare_parameter('front_angle_deg', 20.0)  # +- Grad um vorne

        # Scan: sensor_data-QoS (best effort, kleine Queue). Bei Sensordaten
        # zaehlt nur der neueste Wert, verlorene Nachrichten sind egal.
        self.sub = self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

        # Fahrbefehl: Standard-QoS (reliable, Queue 10), wie teleop_keyboard.
        # TurtleBot3 unter Jazzy erwartet TwistStamped (nicht Twist) auf cmd_vel.
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)

    def on_scan(self, scan: LaserScan) -> None:
        """Compute the closest obstacle in front and publish a velocity command."""
        forward_speed = self.get_parameter('forward_speed').value
        stop_distance = self.get_parameter('stop_distance').value
        front_angle = math.radians(self.get_parameter('front_angle_deg').value)

        # Index 0 = vorne. Wie viele Strahlen sind +-front_angle?
        # (Beim TurtleBot3 ist 1 Strahl = 1 Grad, also n = 20.)
        n = int(front_angle / scan.angle_increment)
        front = scan.ranges[-n:] + scan.ranges[:n]

        # Ungueltige Werte raus: 0 = kein Echo, inf = nichts in Reichweite.
        valid = [r for r in front if r > 0.0 and math.isfinite(r)]
        closest = min(valid) if valid else math.inf

        cmd = TwistStamped()
        cmd.header.stamp = self.get_clock().now().to_msg()
        if closest < stop_distance:
            cmd.twist.linear.x = 0.0
            self.get_logger().info(f'STOP  - Hindernis bei {closest:.2f} m')
        else:
            cmd.twist.linear.x = forward_speed
            self.get_logger().info(f'Fahre - naechstes Hindernis {closest:.2f} m')
        self.pub.publish(cmd)


def main() -> None:
    """Start the node and spin until Control + C."""
    rclpy.init()
    rclpy.spin(ObstacleStop())
    rclpy.shutdown()
