from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # numbers sent by the client; change them with  a:=10 b:=20
        DeclareLaunchArgument('a', default_value='5'),
        DeclareLaunchArgument('b', default_value='8'),

        Node(
            package='py_srvcli',      # use 'cpp_srvcli' for the C++ package
            executable='server',
            output='screen'
        ),
        Node(
            package='py_srvcli',      # use 'cpp_srvcli' for the C++ package
            executable='client',
            arguments=[LaunchConfiguration('a'), LaunchConfiguration('b')],
            output='screen'
        )
    ])
