#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

import os
import cv2
import glob
import threading
import numpy as np

from cv_bridge import CvBridge

class CameraPublisher(Node):
    def __init__(self):
        super().__init__('camera_publisher')
        
        # Declare parameters
        self.declare_parameter('camera_device', 'auto')  # 'auto' will try to find available camera
        self.declare_parameter('camera_width', 640)
        self.declare_parameter('camera_height', 480)
        self.declare_parameter('camera_fps', 30)
        self.declare_parameter('frame_id', 'camera_link')
        self.declare_parameter('show_preview', True)
        
        # Get parameters
        self.camera_device = self.get_parameter('camera_device').value
        self.camera_width = self.get_parameter('camera_width').value
        self.camera_height = self.get_parameter('camera_height').value
        self.camera_fps = self.get_parameter('camera_fps').value
        self.frame_id = self.get_parameter('frame_id').value
        self.show_preview = self.get_parameter('show_preview').value
        
        # Initialize CV bridge
        self.bridge = CvBridge()

        # QoS: BestEffort
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        
        # Create publishers
        self.image_pub = self.create_publisher(
            Image,
            'camera/image_raw',
            10)
        
        self.camera_info_pub = self.create_publisher(
            CameraInfo,
            'camera/camera_info',
            qos)
        
        # Create camera info message
        self.camera_info_msg = self.create_camera_info()
        
        # Start camera in a separate thread
        self.camera_running = True
        self.camera_thread = threading.Thread(target=self.camera_loop)
        self.camera_thread.daemon = True
        self.camera_thread.start()
        
        self.get_logger().info('Camera publisher node initialized')
        self.get_logger().info(f'Using camera device: {self.camera_device}')
        self.get_logger().info(f'Camera resolution: {self.camera_width}x{self.camera_height}')
        self.get_logger().info(f'Camera FPS: {self.camera_fps}')
    
    def find_available_camera(self):
        """Find an available camera on the LIMO system"""
        # Try indexed devices first (0, 1, 2)
        for i in range(5):
            self.get_logger().info(f"Trying camera index: {i}")
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cap.release()
                return i
        
        # Try specific NVIDIA capture channels for LIMO
        vi_channels = glob.glob('/dev/capture-vi-channel*')
        for channel in vi_channels:
            self.get_logger().info(f"Trying VI channel: {channel}")
            cap = cv2.VideoCapture(channel)
            if cap.isOpened():
                cap.release()
                return channel
        
        # Try USB camera devices
        usb_devices = glob.glob('/dev/video*')
        for device in usb_devices:
            self.get_logger().info(f"Trying USB device: {device}")
            cap = cv2.VideoCapture(device)
            if cap.isOpened():
                cap.release()
                return device
                
        return None
    
    def create_camera_info(self):
        """Create camera info message"""
        camera_info = CameraInfo()
        camera_info.header.frame_id = self.frame_id
        
        # Set camera parameters (these should be calibrated for your specific camera)
        camera_info.width = self.camera_width
        camera_info.height = self.camera_height
        
        # Default camera matrix (should be calibrated)
        camera_info.k = [
            525.0, 0.0, self.camera_width / 2.0,
            0.0, 525.0, self.camera_height / 2.0,
            0.0, 0.0, 1.0
        ]
        
        # Default distortion parameters
        camera_info.d = [0.0, 0.0, 0.0, 0.0, 0.0]
        
        # Rectification matrix (identity)
        camera_info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
        
        # Projection matrix
        camera_info.p = [
            525.0, 0.0, self.camera_width / 2.0, 0.0,
            0.0, 525.0, self.camera_height / 2.0, 0.0,
            0.0, 0.0, 1.0, 0.0
        ]
        
        return camera_info
    
    def camera_loop(self):
        """Main camera loop that runs in a separate thread"""
        camera_source = self.camera_device

        # If set to 'auto', try to find an available camera
        if camera_source == 'auto':
            self.get_logger().info("Searching for available cameras...")
            camera_source = self.find_available_camera()
            if camera_source is None:
                self.get_logger().error("No available cameras found")
                return
            self.get_logger().info(f"Found camera: {camera_source}")
        
        # Initialize camera
        if isinstance(camera_source, str) and camera_source.startswith('/'):
            self.get_logger().info(f"Using device path: {camera_source}")
            cap = cv2.VideoCapture(camera_source)
        elif isinstance(camera_source, int) or (isinstance(camera_source, str) and camera_source.isdigit()):
            index = int(camera_source) if isinstance(camera_source, str) else camera_source
            self.get_logger().info(f"Using camera index: {index}")
            cap = cv2.VideoCapture(index)
        else:
            self.get_logger().error(f"Unrecognized camera source format: {camera_source}")
            return
            
        # Check if camera opened successfully
        if not cap.isOpened():
            self.get_logger().error(f"Failed to open camera: {camera_source}")
            return
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.camera_width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.camera_height)
        cap.set(cv2.CAP_PROP_FPS, self.camera_fps)
        
        # Get actual camera properties
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        
        self.get_logger().info(f"Camera opened successfully: {actual_width}x{actual_height} @ {actual_fps}fps")
        
        # Update camera info with actual resolution
        self.camera_info_msg.width = actual_width
        self.camera_info_msg.height = actual_height
        
        # Calculate frame delay based on FPS
        frame_delay = 1.0 / self.camera_fps if self.camera_fps > 0 else 0.033  # Default to ~30fps
        
        frame_count = 0
        while self.camera_running and rclpy.ok():
            ret, frame = cap.read()
            
            if not ret:
                self.get_logger().warn("Failed to capture frame")
                continue
            
            # Get current timestamp
            timestamp = self.get_clock().now().to_msg()
            
            # Convert frame to ROS Image message using cv_bridge
            try:
                image_msg = self.bridge.cv2_to_imgmsg(frame, "bgr8")
                image_msg.header.stamp = timestamp
                image_msg.header.frame_id = self.frame_id
                
                # Publish image
                self.image_pub.publish(image_msg)
                
                # Update and publish camera info
                self.camera_info_msg.header.stamp = timestamp
                self.camera_info_pub.publish(self.camera_info_msg)
                
            except Exception as e:
                self.get_logger().error(f"Error converting frame: {e}")
                continue
            
            # Display preview if enabled and display is available
            if self.show_preview:
                try:
                    # Check if display is available
                    import os
                    if 'DISPLAY' in os.environ:
                        # Add timestamp and frame info to the image
                        display_frame = frame.copy()
                        cv2.putText(display_frame, f"FPS: {actual_fps:.1f}", 
                                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        cv2.putText(display_frame, f"Size: {actual_width}x{actual_height}", 
                                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        cv2.putText(display_frame, f"Device: {camera_source}", 
                                   (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        
                        cv2.imshow('Camera Preview', display_frame)
                        key = cv2.waitKey(1)
                        if key == 27:  # ESC key
                            break
                    else:
                        # No display available, just log periodically
                        if frame_count % (self.camera_fps * 5) == 0:  # Log every 5 seconds
                            self.get_logger().info(f"Camera running: {actual_width}x{actual_height} @ {actual_fps:.1f}fps")
                except Exception as e:
                    self.get_logger().warn(f"Could not display preview: {e}")
                    # Disable preview for future frames
                    self.show_preview = False
            
            # Increment frame counter
            frame_count += 1
            
            # Control frame rate
            if frame_delay > 0:
                import time
                time.sleep(frame_delay)
                
        # Release camera when done
        cap.release()
        cv2.destroyAllWindows()
        self.get_logger().info("Camera released")

    def destroy_node(self):
        self.camera_running = False
        if self.camera_thread.is_alive():
            self.camera_thread.join(timeout=1.0)
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    camera_publisher = CameraPublisher()
    
    try:
        rclpy.spin(camera_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        camera_publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
