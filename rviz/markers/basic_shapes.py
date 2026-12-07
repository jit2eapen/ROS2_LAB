import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker


class BasicShapes(Node):
    def __init__(self):
        super().__init__('basic_shapes')
        self.publisher_ = self.create_publisher(Marker, 'visualization_marker', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.shape_type = Marker.CUBE  # Change to SPHERE, ARROW, CYLINDER

    def timer_callback(self):
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "basic_shapes"
        marker.id = 0
        marker.type = self.shape_type
        marker.action = Marker.ADD

        marker.pose.orientation.w = 1.0
        marker.scale.x = 1.0
        marker.scale.y = 1.0
        marker.scale.z = 1.0

        marker.color.a = 1.0
        marker.color.g = 1.0  # Green

        self.publisher_.publish(marker)
        self.get_logger().info("Publishing a marker")


def main(args=None):
    rclpy.init(args=args)
    node = BasicShapes()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
