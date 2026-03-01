import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, TextSubstitution
from launch_ros.actions import Node
from launch.actions import SetEnvironmentVariable




def generate_launch_description():
    ld = LaunchDescription()
    
    gz_bridge_config_path = os.path.join(get_package_share_directory('my_robot_bringup'), 'config', 'gz_bridge.yaml')
    rviz_config_path = os.path.join(get_package_share_directory('my_robot_bringup'), 'config', 'urdf_config.rviz')
    world_sdf_path = os.path.join(get_package_share_directory('my_robot_bringup'), 'worlds', 'my_world.sdf')
    urdf_path = os.path.join(get_package_share_directory('my_robot_description'), 'urdf', 'my_robot.urdf.xacro')
    print(f'WORLD PATH: {world_sdf_path}')
    
    robot_xacro = Command([ FindExecutable(name='xacro'), ' ', urdf_path])
    
    # Start robot description TF publisher at /robot_description
    ld.add_action(
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_xacro}],
        ),
    )
    
    # Start Gazebo
    ld.add_action(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('ros_gz_sim'),
                    'launch', 'gz_sim.launch.py'
                )
            ),
            launch_arguments={'gz_args': TextSubstitution(text=f'{world_sdf_path} -r')}.items()
        )
    )
            
    # Spawn Robot
    ld.add_action(
        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=['-topic', '/robot_description']
            ),
    )
    
    # Run Rviz
    ld.add_action(
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config_path],
        ),
    )
    
    # ros_gz bridge
    ld.add_action(
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            parameters=[{'config_file': gz_bridge_config_path}],
        ),
    )
    
    return ld
