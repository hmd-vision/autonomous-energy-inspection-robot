import os
import random
import yaml

import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory


class SmartEnergyManager(Node):
    """
    Simple ROS2 node for creating and printing the smart energy world state.

    This file is mainly used to test the room/waypoint energy model separately
    before running the full behaviour tree executor.
    """

    def __init__(self):
        super().__init__("smart_energy_manager")

        self.waypoints = self.load_waypoints()
        self.room_states = {}

        self.critical_waypoint = None
        self.high_waypoint = None

        self.initialise_world_state()
        self.print_world_state()

    def load_waypoints(self):
        """
        Load the waypoint coordinates from the YAML file in the package.
        """
        package_share = get_package_share_directory("smart_energy_robot")
        waypoint_file = os.path.join(package_share, "config", "waypoints.yaml")

        self.get_logger().info(f"Loading waypoints from: {waypoint_file}")

        with open(waypoint_file, "r") as file:
            data = yaml.safe_load(file)

        waypoints = data.get("waypoints", {})

        # The assignment requires at least five named waypoints.
        if len(waypoints) < 5:
            raise RuntimeError("At least five waypoints are required for the assignment.")

        return waypoints

    def initialise_world_state(self):
        """
        Create the simulated room states.

        One waypoint is selected as critical energy, one different waypoint is
        selected as high energy, and all other waypoints are normal energy.
        Occupancy and light status are randomly simulated.
        """
        waypoint_names = list(self.waypoints.keys())

        self.critical_waypoint = random.choice(waypoint_names)

        remaining = [wp for wp in waypoint_names if wp != self.critical_waypoint]
        self.high_waypoint = random.choice(remaining)

        for waypoint in waypoint_names:
            occupied = random.choice([True, False])
            light_on = random.choice([True, False])

            if waypoint == self.critical_waypoint:
                energy_status = "critical_energy"
            elif waypoint == self.high_waypoint:
                energy_status = "high_energy"
            else:
                energy_status = "normal_energy"

            self.room_states[waypoint] = {
                "visited": False,
                "occupied": occupied,
                "light_on": light_on,
                "energy_status": energy_status,
            }

    def print_world_state(self):
        """
        Print the generated world state to the terminal.
        This is useful for screenshots and checking that randomisation works.
        """
        self.get_logger().info("===== SMART ENERGY WORLD STATE =====")
        self.get_logger().info(f"Critical energy waypoint: {self.critical_waypoint}")
        self.get_logger().info(f"High energy waypoint: {self.high_waypoint}")

        for waypoint, state in self.room_states.items():
            self.get_logger().info(
                f"{waypoint}: "
                f"visited={state['visited']}, "
                f"occupied={state['occupied']}, "
                f"light_on={state['light_on']}, "
                f"energy_status={state['energy_status']}"
            )

        self.get_logger().info("====================================")


def main(args=None):
    rclpy.init(args=args)

    node = SmartEnergyManager()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
