#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class ESP32Subscriber(Node):
    def __init__(self):
        super().__init__('esp32_subscriber')
        self.subscription = self.create_subscription(
            String,
            'chatter',
            self.listener_callback,
            10)
        self.get_logger().info('ESP32 Subscriber Node has been started')

    def listener_callback(self, msg):
        self.get_logger().info('Received: "%s"' % msg.data)

def main(args=None):
    rclpy.init(args=args)
    esp32_subscriber = ESP32Subscriber()
    rclpy.spin(esp32_subscriber)
    esp32_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
