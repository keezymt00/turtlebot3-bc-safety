import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Talker(Node):
    """Publish a counting hello message on /chatter every 0.5 s."""

    def __init__(self):
        super().__init__('talker')                                 # node name
        self.pub = self.create_publisher(
            String, 'chatter', 10)    # topic "chatter", queue depth 10
        self.timer = self.create_timer(0.5, self.tick)             # every 0.5 s
        self.count = 0

    def tick(self):
        msg = String()
        msg.data = f'Hello Kevin #{self.count}'
        self.pub.publish(msg)
        self.get_logger().info(f'Sending: {msg.data}')
        self.count += 1


def main():
    rclpy.init()                 # start ROS
    rclpy.spin(Talker())         # run the node until Control + C
    rclpy.shutdown()
