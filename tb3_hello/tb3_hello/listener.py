import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Listener(Node):
    def __init__(self):
        super().__init__('listener')
        self.sub = self.create_subscription(String, 'chatter', self.on_msg, 10)

    def on_msg(self, msg):                       # wird bei jeder Nachricht aufgerufen
        self.get_logger().info(f'Empfangen: {msg.data}')


def main():
    rclpy.init()
    rclpy.spin(Listener())
    rclpy.shutdown()
