import math
import time

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose


def yaw_to_quaternion(yaw):
    """
    Convert a yaw angle into a simple quaternion.

    In this project, the robot is moving on a flat map, so only the z rotation
    is needed.
    """
    qz = math.sin(yaw / 2.0)
    qw = math.cos(yaw / 2.0)
    return qz, qw


class NavigationClient:
    """
    Small helper class for sending navigation goals to Nav2.

    The behaviour tree uses this class when it needs the robot to move to one
    of the saved room waypoints.
    """

    def __init__(self, node: Node):
        self.node = node

        # Create an action client connected to the Nav2 NavigateToPose action.
        self.action_client = ActionClient(
            self.node,
            NavigateToPose,
            "navigate_to_pose"
        )

    def wait_for_server(self, timeout_sec=10.0):
        """
        Wait until the Nav2 action server is ready.
        """
        self.node.get_logger().info("Waiting for Nav2 action server...")
        available = self.action_client.wait_for_server(timeout_sec=timeout_sec)

        if available:
            self.node.get_logger().info("Nav2 action server is available.")
        else:
            self.node.get_logger().error("Nav2 action server is NOT available.")

        return available

    def navigate_to_waypoint(self, room_name, waypoint):
        """
        Send one Nav2 goal to a waypoint and wait for the result.
        """
        if not self.wait_for_server(timeout_sec=10.0):
            return False

        # Read the waypoint values from the YAML file data.
        x = float(waypoint["x"])
        y = float(waypoint["y"])
        yaw = float(waypoint["yaw"])

        qz, qw = yaw_to_quaternion(yaw)

        # Build the Nav2 goal message in the map frame.
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = PoseStamped()
        goal_msg.pose.header.frame_id = "map"
        goal_msg.pose.header.stamp = self.node.get_clock().now().to_msg()

        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.position.z = 0.0

        goal_msg.pose.pose.orientation.x = 0.0
        goal_msg.pose.pose.orientation.y = 0.0
        goal_msg.pose.pose.orientation.z = qz
        goal_msg.pose.pose.orientation.w = qw

        self.node.get_logger().info(
            f"Sending Nav2 goal to {room_name}: x={x}, y={y}, yaw={yaw}"
        )

        # Send the goal asynchronously, then spin until the request is finished.
        send_goal_future = self.action_client.send_goal_async(goal_msg)

        while rclpy.ok() and not send_goal_future.done():
            rclpy.spin_once(self.node, timeout_sec=0.1)

        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.node.get_logger().error(f"Goal to {room_name} was rejected.")
            return False

        self.node.get_logger().info(f"Goal to {room_name} accepted.")

        # Wait for Nav2 to finish moving the robot.
        result_future = goal_handle.get_result_async()

        while rclpy.ok() and not result_future.done():
            rclpy.spin_once(self.node, timeout_sec=0.1)
            time.sleep(0.05)

        result = result_future.result()

        if result is None:
            self.node.get_logger().error(f"No result received for {room_name}.")
            return False

        status = result.status

        # In ROS2 action status codes, 4 means the goal succeeded.
        if status == 4:
            self.node.get_logger().info(f"Successfully reached {room_name}.")
            return True

        self.node.get_logger().warn(
            f"Navigation to {room_name} finished with status code: {status}"
        )
        return False
