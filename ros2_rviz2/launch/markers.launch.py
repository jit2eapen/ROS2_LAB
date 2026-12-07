import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # RViz2 settings saved in config/markers.rviz
    # (Fixed Frame = map, Marker display on /visualization_marker)
    rviz_config = os.path.join(
        get_package_share_directory('py_markers'), 'config', 'markers.rviz')

    return LaunchDescription([
        # 1. the node that publishes the marker
        Node(
            package='py_markers',
            executable='basic_shapes',
            output='screen'
        ),
        # 2. RViz2, opened with the saved settings
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            output='screen'
        ),
    ])
