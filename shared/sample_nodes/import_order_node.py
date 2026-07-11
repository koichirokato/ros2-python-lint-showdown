from geometry_msgs.msg import Twist
from typing import List

import rclpy
from rclpy.node import Node


class ImportOrderNode(Node):
    """A node whose import order violates the Google style guide (third-party before stdlib)."""

    def __init__(self):
        super().__init__('import_order_node')
        self.history: List[Twist] = []

    def record(self, msg: Twist) -> None:
        self.history.append(msg)


def main():
    rclpy.init()
    node = ImportOrderNode()
    rclpy.spin(node)
    rclpy.shutdown()
