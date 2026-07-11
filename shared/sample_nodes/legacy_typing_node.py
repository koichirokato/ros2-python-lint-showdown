from typing import List, Optional

import rclpy
from rclpy.node import Node


class LegacyTypingNode(Node):
    """A node using pre-3.9-style type hints such as typing.List / Optional.

    Violates Google Style Guide 2.21 (modern type hints): uses List[int] /
    Optional[X] instead of list[int] / X | None.
    """

    def __init__(self):
        super().__init__('legacy_typing_node')
        self.values: List[int] = []
        self.last_error: Optional[str] = None

    def add_value(self, v: int) -> List[int]:
        self.values.append(v)
        return self.values


def main():
    rclpy.init()
    node = LegacyTypingNode()
    rclpy.spin(node)
    rclpy.shutdown()
