#!/usr/bin/env python3

import os
import launch
import launch_ros
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Get the package share directory
    pkg_share = get_package_share_directory('limo_base')
    
    # Declare launch arguments for multi-robot support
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
    
    # Declare launch arguments for base functionality
    port_name_arg = DeclareLaunchArgument('port_name', default_value='ttyTHS0',
                                         description='usb bus name, e.g. ttyTHS0')
    odom_frame_arg = DeclareLaunchArgument('odom_frame', default_value='odom',
                                           description='Odometry frame id')
    base_link_frame_arg = DeclareLaunchArgument('base_frame', default_value='base_link',
                                                description='Base link frame id')
    odom_topic_arg = DeclareLaunchArgument('odom_topic_name', default_value='odom',
                                           description='Odometry topic name')
    odom_tf_arg = DeclareLaunchArgument('pub_odom_tf', default_value='True',
                                           description='Publish odometry transform')
    sim_control_rate_arg = DeclareLaunchArgument('control_rate', default_value='50',
                                                 description='Control loop update rate')
    use_mcnamu_arg = DeclareLaunchArgument('use_mcnamu', default_value='False',
                                                 description='use mcnamu')
    
    # Declare launch arguments for camera functionality
    camera_device_arg = DeclareLaunchArgument(
        'camera_device',
        default_value='auto',
        description='Camera device to use (auto, 0, 1, 2, or device path)'
    )
    
    camera_width_arg = DeclareLaunchArgument(
        'camera_width',
        default_value='640',
        description='Camera width in pixels'
    )
    
    camera_height_arg = DeclareLaunchArgument(
        'camera_height',
        default_value='480',
        description='Camera height in pixels'
    )
    
    camera_fps_arg = DeclareLaunchArgument(
        'camera_fps',
        default_value='30',
        description='Camera frame rate (FPS)'
    )
    
    camera_frame_id_arg = DeclareLaunchArgument(
        'camera_frame_id',
        default_value='camera_link',
        description='Frame ID for camera messages'
    )
    
    show_preview_arg = DeclareLaunchArgument(
        'show_preview',
        default_value='true',
        description='Show camera preview window'
    )
    
    # Get namespace and robot_name configurations
    namespace = LaunchConfiguration('namespace')
    robot_name = LaunchConfiguration('robot_name')
    
    # Create namespace-aware frame IDs
    odom_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('odom_frame')])
    base_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('base_frame')])
    camera_frame_with_ns = PathJoinSubstitution([namespace, LaunchConfiguration('camera_frame_id')])
    
    # Topic names should remain relative; namespace will be applied by ROS2
    
    # Create limo_base node with namespace support
    limo_base_node = launch_ros.actions.Node(
        package='limo_base',
        executable='limo_base',
        name='limo_base',
        namespace=namespace,
        output='screen',
        emulate_tty=True,
        parameters=[{
            'port_name': launch.substitutions.LaunchConfiguration('port_name'),
            'odom_frame': odom_frame_with_ns,
            'base_frame': base_frame_with_ns,
            'odom_topic_name': launch.substitutions.LaunchConfiguration('odom_topic_name'),
            'pub_odom_tf': launch.substitutions.LaunchConfiguration('pub_odom_tf'),
            'control_rate': launch.substitutions.LaunchConfiguration('control_rate'),
            'use_mcnamu': launch.substitutions.LaunchConfiguration('use_mcnamu'),
        }]
    )
    
    # Camera publisher node with namespace support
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
        # No remappings needed - namespace is automatically applied
    )
    
    return LaunchDescription([
        # Multi-robot support arguments
        namespace_arg,
        robot_name_arg,
        
        # Base functionality arguments
        port_name_arg,
        odom_frame_arg,
        base_link_frame_arg,
        odom_topic_arg,
        odom_tf_arg,
        sim_control_rate_arg,
        use_mcnamu_arg,
        
        # Camera functionality arguments
        camera_device_arg,
        camera_width_arg,
        camera_height_arg,
        camera_fps_arg,
        camera_frame_id_arg,
        show_preview_arg,
        
        # Add limo_base node
        limo_base_node,
        
        # Add camera publisher
        camera_publisher_node
    ])
