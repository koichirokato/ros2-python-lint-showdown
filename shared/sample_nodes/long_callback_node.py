import rclpy
from rclpy.node import Node


class LongCallbackNode(Node):
    """A node whose callback is over 40 lines long.

    Violates Google Style Guide 3.18.2 (function length): flake8-functions' CFQ001.
    """

    def __init__(self):
        super().__init__('long_callback_node')
        self.timer = self.create_timer(1.0, self.long_callback)

    def long_callback(self):
        total = 0
        for i in range(5):
            total += i
        for i in range(5, 10):
            total += i
        for i in range(10, 15):
            total += i
        for i in range(15, 20):
            total += i
        for i in range(20, 25):
            total += i
        for i in range(25, 30):
            total += i
        for i in range(30, 35):
            total += i
        for i in range(35, 40):
            total += i
        for i in range(40, 45):
            total += i
        self.get_logger().info('total=%d' % total)
        self.get_logger().info('done step 1')
        self.get_logger().info('done step 2')
        self.get_logger().info('done step 3')
        self.get_logger().info('done step 4')
        self.get_logger().info('done step 5')
        self.get_logger().info('done step 6')
        self.get_logger().info('done step 7')
        self.get_logger().info('done step 8')
        self.get_logger().info('done step 9')
        self.get_logger().info('done step 10')
        self.get_logger().info('done step 11')
        self.get_logger().info('done step 12')
        self.get_logger().info('done step 13')
        self.get_logger().info('done step 14')
        self.get_logger().info('done step 15')
        self.get_logger().info('done step 16')
        self.get_logger().info('done step 17')
        self.get_logger().info('done step 18')
        self.get_logger().info('done step 19')
        self.get_logger().info('done step 20')
        return total


def main():
    rclpy.init()
    node = LongCallbackNode()
    rclpy.spin(node)
    rclpy.shutdown()
