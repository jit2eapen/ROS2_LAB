from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # serial port of the ESP32; change with  dev:=/dev/ttyUSB0
        DeclareLaunchArgument('dev', default_value='/dev/ttyACM0'),

        # 1. micro-ROS agent: connects the ESP32 to ROS 2 over USB serial
        Node(
            package='micro_ros_agent',
            executable='micro_ros_agent',
            arguments=['serial', '--dev', LaunchConfiguration('dev'), '-b', '115200'],
            output='screen'
        ),
        # 2. ROS 2 subscriber that prints the ESP32's /chatter messages
        Node(
            package='second',
            executable='chatter',
            output='screen'
        ),
    ])
