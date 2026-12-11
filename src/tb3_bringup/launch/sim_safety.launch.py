"""Start Gazebo with the TurtleBot3 world and the safety filter in one command."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Build the launch description: simulation + safety filter."""
    # Reuse the official TurtleBot3 world launch file instead of copying it.
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('turtlebot3_gazebo'),
            'launch', 'turtlebot3_world.launch.py')))

    params_file = os.path.join(
        get_package_share_directory('tb3_safety_filter'), 'config', 'safety_filter.yaml')

    safety_filter = Node(
        package='tb3_safety_filter',
        executable='safety_filter',
        name='safety_filter',
        # use_sim_time: take the clock from Gazebo instead of the wall clock.
        parameters=[params_file, {'use_sim_time': True}],
        output='screen',
    )

    return LaunchDescription([gazebo, safety_filter])
