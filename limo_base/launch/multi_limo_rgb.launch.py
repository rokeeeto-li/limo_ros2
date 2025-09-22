#!/usr/bin/env python3

import os
import launch
import launch_ros
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('limo_base')
    
    # Multi-robot support
    namespace_arg = DeclareLaunchArgument(
        'namespace',
        default_value='',
        description='Robot namespace (e.g., robot1, robot2). Leave empty for single robot.'
    )
    robot_name_arg = DeclareLaunchArgument(
        'robot_name',
        default_value='limo',
        description='Robot name identifier'
    )
    
    # Base arguments
    port_name_arg = DeclareLaunchArgument('port_name', default_value='ttyTHS0')
    odom_frame_arg = DeclareLaunchArgument('odom_frame', default_value='odom')
    base_link_frame_arg = DeclareLaunchArgument('base_frame', default_value='base_link')
    odom_topic_arg = DeclareLaunchArgument('odom_topic_name', default_value='odom')
    odom_tf_arg = DeclareLaunchArgument('pub_odom_tf', default_value='True')
    sim_control_rate_arg = DeclareLaunchArgument('control_rate', default_value='50')
    use_mcnamu_arg = DeclareLaunchArgument('use_mcnamu', default_value='False')
    
    # Camera arguments
    camera_device_arg = DeclareLaunchArgument('camera_device', default_value='auto')
    camera_width_arg = DeclareLaunchArgument('camera_width', default_value='640')
    camera_height_arg = DeclareLaunchArgument('camera_height', default_value='480')
    camera_fps_arg = DeclareLaunchArgument('camera_fps', default_value='30')
    camera_frame_id_arg = DeclareLaunchArgument('camera_frame_id', default_value='camera_link')
    show_preview_arg = DeclareLaunchArgument('show_preview', default_value='true')
    
    # LaunchConfigurations
    namespace = LaunchConfiguration('namespace')
    robot_name = LaunchConfiguration('robot_name')
    odom_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('odom_frame')])
    base_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('base_frame')])
    camera_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('camera_frame_id')])
    
    # Base node
    limo_base_node = Node(
        package='limo_base',
        executable='limo_base',
        name='limo_base',
        namespace=namespace,
        output='screen',
        emulate_tty=True,
        parameters=[{
            'port_name': LaunchConfiguration('port_name'),
            'odom_frame': odom_frame_with_ns,
            'base_frame': base_frame_with_ns,
            'odom_topic_name': LaunchConfiguration('odom_topic_name'),
            'pub_odom_tf': LaunchConfiguration('pub_odom_tf'),
            'control_rate': LaunchConfiguration('control_rate'),
            'use_mcnamu': LaunchConfiguration('use_mcnamu'),
        }]
    )
    
    # Camera publisher
    camera_publisher_node = Node(
        package='limo_base',
        executable='camera_publisher.py',
        name='camera_publisher',
        namespace=namespace,
        output='screen',
        emulate_tty=True,
        parameters=[{
            'camera_device': LaunchConfiguration('camera_device'),
            'camera_width': LaunchConfiguration('camera_width'),
            'camera_height': LaunchConfiguration('camera_height'),
            'camera_fps': LaunchConfiguration('camera_fps'),
            'frame_id': camera_frame_with_ns,
            'show_preview': LaunchConfiguration('show_preview'),
        }],
    )

    # Image republish (raw → compressed)
    # ROS2-style configuration using remappings
    # This creates the compressed topic at: /namespace/camera/image_raw/compressed
    
    # Method 1: ROS2 standard with explicit remapping (RECOMMENDED)
    image_republish_node = Node(
        package='image_transport',
        executable='republish',
        name='camera_republish',
        namespace=namespace,
        arguments=['raw', 'compressed'],  # input and output transport types
        remappings=[
            ('in', 'camera/image_raw'),
            ('out', 'camera/image_raw'),
        ],
        parameters=[{
            'use_sim_time': False,  # Set to True if using simulation
        }],
        output='screen'
    )
    
    # Method 2: If Method 1 doesn't work, use this backward-compatible approach
    # image_republish_node = Node(
    #     package='image_transport',
    #     executable='republish',
    #     name='camera_republish',
    #     namespace=namespace,
    #     arguments=['raw', 'in:=camera/image_raw', 'compressed', 'out:=camera/image_raw'],
    #     output='screen'
    # )
    
    return LaunchDescription([
        namespace_arg,
        robot_name_arg,
        port_name_arg,
        odom_frame_arg,
        base_link_frame_arg,
        odom_topic_arg,
        odom_tf_arg,
        sim_control_rate_arg,
        use_mcnamu_arg,
        camera_device_arg,
        camera_width_arg,
        camera_height_arg,
        camera_fps_arg,
        camera_frame_id_arg,
        show_preview_arg,
        limo_base_node,
        camera_publisher_node,
        image_republish_node 
    ])