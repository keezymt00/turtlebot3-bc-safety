import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Talker(Node):
    def __init__(self):
        super().__init__('talker')                                 # Name des Nodes
        self.pub = self.create_publisher(
            String, 'chatter', 10)    # Topic "chatter"
        self.timer = self.create_timer(0.5, self.tick)             # alle 0,5 s
        self.count = 0

    def tick(self):
        msg = String()
        msg.data = f'Hallo Kevin #{self.count}'
        self.pub.publish(msg)
        self.get_logger().info(f'Sende: {msg.data}')
        self.count += 1


def main():
    rclpy.init()                 # ROS starten
    rclpy.spin(Talker())         # Node laufen lassen, bis Command + C
    rclpy.shutdown()
