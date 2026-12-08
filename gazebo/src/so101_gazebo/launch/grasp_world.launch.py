import os
from pathlib import Path
from xml.etree import ElementTree

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def launch_grasp_world(context):
    package = Path(get_package_share_directory("so101_gazebo"))
    world_path = package / "worlds" / "grasp_world.sdf"
    robot_pose = ElementTree.parse(world_path).findtext("world/include[uri='grasp_robot.sdf']/pose")
    x, y, z, roll, pitch, yaw = robot_pose.split()
    robot_description = xacro.process_file(
        str(package / "urdf" / "grasp_robot.urdf.xacro"),
        mappings={"base_xyz": f"{x} {y} {z}", "base_rpy": f"{roll} {pitch} {yaw}"},
    ).toxml()

    command = ["gz", "sim", "-r", "-v", "3"]
    if LaunchConfiguration("gui").perform(context) == "false":
        command += ["-s", "--headless-rendering"]
    command.append(str(world_path))
    gazebo = ExecuteProcess(
        cmd=command,
        cwd=str(package),
        additional_env={
            "GZ_SIM_RESOURCE_PATH": os.pathsep.join(filter(None, (
                str(package.parent),
                str(world_path.parent),
                os.environ.get("GZ_SIM_RESOURCE_PATH"),
            ))),
            "GZ_SIM_SYSTEM_PLUGIN_PATH": os.pathsep.join(filter(None, (
                os.environ.get("GZ_SIM_SYSTEM_PLUGIN_PATH"),
                os.environ.get("LD_LIBRARY_PATH"),
            ))),
        },
        name="gazebo",
        output="screen",
        on_exit=Shutdown(reason="Gazebo exited"),
    )

    return [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": robot_description, "use_sim_time": True}],
            output="screen",
        ),
        gazebo,
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            parameters=[
                {"config_file": str(package / "config" / "grasp_bridge.yaml"), "use_sim_time": True}
            ],
            output="screen",
        ),
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=[
                "joint_state_broadcaster",
                "forward_position_controller",
                "--controller-manager-timeout", "30",
            ],
            output="screen",
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "gui", default_value="true", choices=["true", "false"],
            description="Open the Gazebo GUI; false runs the server with headless rendering.",
        ),
        OpaqueFunction(function=launch_grasp_world),
    ])
