import rclpy
from rclpy.node import Node

from custom_interfaces.msg import RobotStatus


class CleanNode(Node):
    """A node that violates none of the rules (used to check for false positives)."""

    def __init__(self) -> None:
        super().__init__('clean_node')
        self.publisher = self.create_publisher(RobotStatus, 'robot_status', 10)
        self.history: list[float] = []

    def publish_status(self, voltage: float, code: int, text: str) -> None:
        msg = RobotStatus()
        msg.battery_voltage = voltage
        msg.error_code = code
        msg.status_text = text
        self.publisher.publish(msg)
        self.history.append(voltage)


def main() -> None:
    rclpy.init()
    node = CleanNode()
    rclpy.spin(node)
    rclpy.shutdown()
