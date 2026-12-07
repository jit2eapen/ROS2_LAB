from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # 1. the turtlesim window (starts with turtle1)
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim',
            output='screen'
        ),
        # 2. call the /spawn service to add turtle2 at (5, 5)
        Node(
            package='py_turtle',
            executable='spawn',
            output='screen'
        ),
        # 3. drive turtle1 in a circle (mov.py publishes on /turtle1/cmd_vel)
        Node(
            package='py_turtle',
            executable='mover',
            name='mover1',
            output='screen'
        ),
        # 4. the same mov.py drives turtle2, by remapping its topic
        Node(
            package='py_turtle',
            executable='mover',
            name='mover2',
            remappings=[('/turtle1/cmd_vel', '/turtle2/cmd_vel')],
            output='screen'
        ),
    ])
