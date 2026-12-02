import os
import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _launch_setup(context, *args, **kwargs):
    garlileo_share = get_package_share_directory('garlileo')
    cfg_path = os.path.expanduser(LaunchConfiguration('config_path').perform(context))
    if not os.path.isfile(cfg_path):
        raise FileNotFoundError(f"GaRLILEO config file not found: '{cfg_path}'")

    with open(cfg_path, 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f) or {}

    data_stream = (cfg.get('Configor') or {}).get('DataStream') or {}

    bag_override = LaunchConfiguration('rosbag_path').perform(context).strip()
    bag_raw = bag_override or str(data_stream.get('BagPath', '')).strip()
    if not bag_raw:
        raise ValueError(
            f"No dataset bag path configured: set 'Configor.DataStream.BagPath' in '{cfg_path}' "
            "or pass 'rosbag_path:=/path/to/bag'."
        )
    bag_path = os.path.expanduser(bag_raw)
    if not os.path.exists(bag_path):
        raise FileNotFoundError(
            f"Dataset bag path does not exist: '{bag_path}' "
            f"(from '{cfg_path}' or 'rosbag_path' argument)."
        )

    start_override = LaunchConfiguration('start_time').perform(context).strip()
    start_time = start_override or str(data_stream.get('StartTime', 0))

    use_rviz = LaunchConfiguration('use_rviz').perform(context).strip().lower() in ('true', '1', 'yes')

    actions = [
        Node(
            package='spot_msgs',
            executable='spot_msgs_node',
            name='spot_msgs_node2',
            output='screen',
        ),
        ExecuteProcess(
            cmd=['ros2', 'bag', 'play', bag_path, '--clock', '--start-offset', start_time],
            output='screen',
        ),
        Node(
            package='garlileo',
            executable='garlileo_node_exe',
            name='garlileo_node',
            output='screen',
            parameters=[{'config_path': cfg_path}],
        ),
    ]

    if use_rviz:
        rviz_cfg = os.path.join(garlileo_share, 'config', 'rviz.rviz')
        actions.append(
            Node(
                package='rviz2',
                executable='rviz2',
                name='rviz',
                output='screen',
                arguments=['-d', rviz_cfg],
            )
        )

    return actions


def generate_launch_description():
    garlileo_share = get_package_share_directory('garlileo')
    default_cfg_path = os.path.join(garlileo_share, 'dataset', 'GaRLILEO', 'config.yaml')

    return LaunchDescription([
        DeclareLaunchArgument(
            'config_path',
            default_value=default_cfg_path,
            description='Path to GaRLILEO YAML config (defines BagPath and OutputPath).',
        ),
        DeclareLaunchArgument(
            'rosbag_path',
            default_value='',
            description='Optional override for Configor.DataStream.BagPath in config_path.',
        ),
        DeclareLaunchArgument(
            'start_time',
            default_value='',
            description='Optional override for Configor.DataStream.StartTime in config_path.',
        ),
        DeclareLaunchArgument(
            'use_rviz',
            default_value='true',
            description='Launch RViz2 visualization.',
        ),
        OpaqueFunction(function=_launch_setup),
    ])
