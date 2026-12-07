from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='py_pubsub',      # use 'cpp_pubsub' for the C++ package
            executable='talker',
            name='publisher',
            output='screen'
        ),
        Node(
            package='py_pubsub',      # use 'cpp_pubsub' for the C++ package
            executable='listener',
            name='subscriber',
            output='screen'
        )
    ])
