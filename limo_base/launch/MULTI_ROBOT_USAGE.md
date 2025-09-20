# Multi-Robot LIMO RGB Launch Usage Guide

## Overview

`multi_limo_rgb.launch.py` is a multi-robot LIMO RGB camera launch file that uses namespaces to distinguish topics and coordinate frames between different robots.

## Key Features

- **Namespace Support**: Each robot uses an independent namespace
- **Topic Isolation**: Prevents topic conflicts between multiple robots
- **Coordinate Frame Isolation**: Each robot has an independent coordinate frame tree
- **Backward Compatibility**: Behaves identically to the original version when no namespace is specified

## Usage

### Single Robot Usage (Same as Original Version)

```bash
ros2 launch limo_base multi_limo_rgb.launch.py
```

### Multi-Robot Usage

#### Launch Two Robots

```bash
# Terminal 1 - Launch Robot 1
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot1 port_name:=ttyTHS0

# Terminal 2 - Launch Robot 2  
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot2 port_name:=ttyTHS1
```

#### Launch Three Robots

```bash
# Terminal 1 - Robot 1
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot1 port_name:=ttyTHS0

# Terminal 2 - Robot 2
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot2 port_name:=ttyTHS1

# Terminal 3 - Robot 3
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot3 port_name:=ttyTHS2
```

## Topic Structure

### Single Robot (No Namespace)
```
/cmd_vel
/odom
/limo_status
/imu
/camera/image_raw
/camera/camera_info
```

### Multi-Robot (With Namespace)
```
/robot1/cmd_vel          /robot2/cmd_vel
/robot1/odom             /robot2/odom
/robot1/limo_status      /robot2/limo_status
/robot1/imu              /robot2/imu
/robot1/camera/image_raw /robot2/camera/image_raw
/robot1/camera/camera_info /robot2/camera/camera_info
```

**Note**: All topics from both `limo_base` and `camera_publisher` nodes will be properly namespaced when using the `multi_limo_rgb.launch.py` file.

## Coordinate Frame Structure

### Single Robot
```
odom -> base_link
camera_link
imu_link
```

### Multi-Robot
```
robot1/odom -> robot1/base_link    robot2/odom -> robot2/base_link
robot1/camera_link                 robot2/camera_link
robot1/imu_link                    robot2/imu_link
```

## Parameter Description

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `namespace` | `''` | Robot namespace, e.g., 'robot1', 'robot2' |
| `robot_name` | `'limo'` | Robot name identifier |
| `port_name` | `'ttyTHS0'` | USB port name |
| `camera_device` | `'auto'` | Camera device |
| `camera_width` | `'640'` | Image width |
| `camera_height` | `'480'` | Image height |
| `camera_fps` | `'30'` | Frame rate |

## Controlling Multiple Robots

### Sending Velocity Commands

```bash
# Control Robot 1
ros2 topic pub /robot1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"

# Control Robot 2
ros2 topic pub /robot2/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.5}}"
```

### Monitoring Robot Status

```bash
# List all topics
ros2 topic list

# Monitor Robot 1's odometry
ros2 topic echo /robot1/odom

# Monitor Robot 2's camera image
ros2 topic echo /robot2/camera/image_raw
```

## Important Notes

1. **Port Configuration**: Ensure each robot uses different USB ports
2. **Camera Device**: If using multiple cameras, you may need to specify different device IDs
3. **Network Bandwidth**: Multiple robots increase network load, be aware of bandwidth limitations
4. **TF Tree**: Each robot's TF tree is independent, requiring additional transforms to unify coordinate systems

## Troubleshooting

### Topic Conflicts
If you see topic conflict errors, ensure each robot uses a different namespace.

### Camera Cannot Open
Check camera device ID, try specifying a specific device path:
```bash
ros2 launch limo_base multi_limo_rgb.launch.py namespace:=robot1 camera_device:=/dev/video0
```

### Port Errors
Ensure USB ports are correct:
```bash
ls /dev/ttyTHS*
```
