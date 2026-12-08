import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    package_share = Path(get_package_share_directory("so101_gazebo"))
    ros_gz_share = Path(get_package_share_directory("ros_gz_sim"))
    world = package_share / "worlds" / "cube_pick_place.sdf"
    xacro_file = package_share / "urdf" / "so101_sim.urdf.xacro"
    bridge_config = package_share / "config" / "bridge.yaml"

    # sdformat converts package:// mesh URIs to model:// URIs. Gazebo therefore
    # needs the parent of the package directory on its model resource path.
    resource_paths = [str(package_share.parent)]
    existing_resource_path = os.environ.get("GZ_SIM_RESOURCE_PATH")
    if existing_resource_path:
        resource_paths.append(existing_resource_path)
    gazebo_resource_path = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=os.pathsep.join(resource_paths),
    )

    robot_description = xacro.process_file(str(xacro_file)).toxml()

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(ros_gz_share / "launch" / "gz_sim.launch.py")),
        launch_arguments={"gz_args": f"-r -v 3 {world}"}.items(),
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-topic", "robot_description",
            "-name", "so101",
            "-allow_renaming", "true",
        ],
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        output="screen",
        parameters=[{"config_file": str(bridge_config), "use_sim_time": True}],
    )

    joint_state_spawner = Node(
        package="controller_manager",
        executable="spawner",
        output="screen",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )

    trajectory_spawner = Node(
        package="controller_manager",
        executable="spawner",
        output="screen",
        arguments=["joint_trajectory_controller", "--controller-manager", "/controller_manager"],
    )

    delayed_controllers = TimerAction(
        period=8.0,
        actions=[joint_state_spawner, trajectory_spawner],
    )

    return LaunchDescription(
        [gazebo_resource_path, gazebo, robot_state_publisher, spawn_robot, bridge, delayed_controllers]
    )
