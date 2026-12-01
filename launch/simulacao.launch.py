"""Sobe o turtlebot3_world, o Nav2 (mapa oficial do TurtleBot3) e o no da missao."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    tb3_nav = get_package_share_directory('turtlebot3_navigation2')
    pkg = get_package_share_directory('atividade_final_base')
    return LaunchDescription([
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            os.path.join(tb3_gazebo, 'launch', 'turtlebot3_world.launch.py'))),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            os.path.join(tb3_nav, 'launch', 'navigation2.launch.py')),
            launch_arguments={'use_sim_time': 'True'}.items()),
        # espera o Gazebo e o Nav2 subirem antes de iniciar a missao
        TimerAction(period=20.0, actions=[
            Node(package='atividade_final_base', executable='missao',
                 parameters=[os.path.join(pkg, 'config', 'params.yaml')],
                 output='screen', emulate_tty=True),
        ]),
    ])
