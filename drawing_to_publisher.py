import json
import sys
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def main():
    rclpy.init()

    node = Node("drawing_publisher")

    publisher = node.create_publisher(
        String,
        "/drawing/paths",
        10
    )

    try:
        with open(sys.argv[1]) as f:
            drawing = json.load(f)

        message = String()
        message.data = json.dumps(drawing)

        # Wait for subscriber discovery.
        deadline = time.monotonic() + 10

        while publisher.get_subscription_count() == 0:
            if time.monotonic() > deadline:
                raise RuntimeError("No drawing subscriber found")

            rclpy.spin_once(node, timeout_sec=0.1)

        publisher.publish(message)

        node.get_logger().info(
            f"Published {len(drawing['waypoints'])} waypoints"
        )

        rclpy.spin_once(node, timeout_sec=1.0)

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
