import rclpy
from rclpy.node import Node


class ComplexBranchNode(Node):
    """A node with many branches, so its cyclomatic complexity is too high (mccabe C901)."""

    def __init__(self):
        super().__init__('complex_branch_node')

    def classify(self, x: int, y: int) -> str:
        if x == 1:
            return 'a'
        elif x == 2:
            if y == 1:
                return 'b1'
            elif y == 2:
                return 'b2'
            else:
                return 'b3'
        elif x == 3:
            if y > 0:
                return 'c_pos'
            else:
                return 'c_neg'
        elif x == 4:
            return 'd'
        elif x == 5:
            return 'e'
        elif x == 6:
            return 'f'
        else:
            return 'unknown'


def main():
    rclpy.init()
    node = ComplexBranchNode()
    rclpy.spin(node)
    rclpy.shutdown()
