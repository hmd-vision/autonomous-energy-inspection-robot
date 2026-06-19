import os
import random
import time
import yaml

import py_trees

import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory
from smart_energy_robot.navigation_client import NavigationClient

class SmartEnergyContext:
    def __init__(self, waypoints):
        self.waypoints = waypoints
        self.room_states = {}
        self.visit_order = []
        self.current_index = 0

        self.critical_room = None
        self.high_room = None

        self.initialise_world_state()
        self.create_priority_order()

    def initialise_world_state(self):
        room_names = list(self.waypoints.keys())

        self.critical_room = random.choice(room_names)
        remaining = [room for room in room_names if room != self.critical_room]
        self.high_room = random.choice(remaining)

        for room in room_names:
            if room == self.critical_room:
                energy_status = "critical_energy"
            elif room == self.high_room:
                energy_status = "high_energy"
            else:
                energy_status = "normal_energy"

            self.room_states[room] = {
                "visited": False,
                "occupied": random.choice([True, False]),
                "light_on": random.choice([True, False]),
                "energy_status": energy_status,
            }

    def create_priority_order(self):
        normal_rooms = [
            room for room in self.waypoints.keys()
            if room not in [self.critical_room, self.high_room]
        ]

        self.visit_order = [self.critical_room, self.high_room] + normal_rooms

    def all_rooms_visited(self):
        return all(state["visited"] for state in self.room_states.values())

    def current_room(self):
        if self.current_index >= len(self.visit_order):
            return None
        return self.visit_order[self.current_index]

    def advance_to_next_room(self):
        self.current_index += 1


class PrintInitialState(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="PrintInitialState")
        self.energy_context = context
        self.logger = logger
        self.done = False

    def update(self):
        if self.done:
            return py_trees.common.Status.SUCCESS

        self.logger.info("===== PYTREES SMART ENERGY EXECUTION =====")
        self.logger.info(f"Critical energy room: {self.energy_context.critical_room}")
        self.logger.info(f"High energy room: {self.energy_context.high_room}")
        self.logger.info(f"Planner-inspired priority order: {self.energy_context.visit_order}")

        for room, state in self.energy_context.room_states.items():
            self.logger.info(
                f"{room}: visited={state['visited']}, "
                f"occupied={state['occupied']}, "
                f"light_on={state['light_on']}, "
                f"energy_status={state['energy_status']}"
            )

        self.logger.info("==========================================")
        self.done = True
        return py_trees.common.Status.SUCCESS


class CheckMissionComplete(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="CheckMissionComplete")
        self.energy_context = context
        self.logger = logger

    def update(self):
        if self.energy_context.all_rooms_visited():
            self.logger.info("All rooms have been visited. Mission complete.")
            return py_trees.common.Status.SUCCESS

        return py_trees.common.Status.FAILURE


class SelectNextRoom(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="SelectNextRoom")
        self.energy_context = context
        self.logger = logger

    def update(self):
        room = self.energy_context.current_room()

        if room is None:
            return py_trees.common.Status.FAILURE

        self.logger.info(f"Selected next room: {room}")
        return py_trees.common.Status.SUCCESS


class NavigateToRoom(py_trees.behaviour.Behaviour):
    def __init__(self, energy_context, logger, navigation_client=None):
        super().__init__(name="NavigateToRoom")
        self.energy_context = energy_context
        self.logger = logger
        self.navigation_client = navigation_client

    def update(self):
        room = self.energy_context.current_room()

        if room is None:
            return py_trees.common.Status.FAILURE

        waypoint = self.energy_context.waypoints[room]

        self.logger.info(
            f"Navigating to {room}: "
            f"x={waypoint['x']}, y={waypoint['y']}, yaw={waypoint['yaw']}"
        )

        if self.navigation_client is None:
            self.logger.warn(
                f"No Nav2 client available. Simulating arrival at {room}."
            )
            time.sleep(0.5)
            return py_trees.common.Status.SUCCESS

        success = self.navigation_client.navigate_to_waypoint(room, waypoint)

        if success:
            self.logger.info(f"Arrived at {room}")
            return py_trees.common.Status.SUCCESS

        self.logger.warn(
            f"Failed to reach {room}. Continuing with simulated inspection fallback." 
        )
        return py_trees.common.Status.SUCCESS 

class InspectRoom(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="InspectRoom")
        self.energy_context = context
        self.logger = logger

    def update(self):
        room = self.energy_context.current_room()

        if room is None:
            return py_trees.common.Status.FAILURE

        state = self.energy_context.room_states[room]

        self.logger.info(
            f"Inspecting {room}: "
            f"occupied={state['occupied']}, "
            f"light_on={state['light_on']}, "
            f"energy_status={state['energy_status']}"
        )

        return py_trees.common.Status.SUCCESS


class ManageEnergy(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="ManageEnergy")
        self.energy_context = context
        self.logger = logger

    def update(self):
        room = self.energy_context.current_room()

        if room is None:
            return py_trees.common.Status.FAILURE

        state = self.energy_context.room_states[room]

        if not state["occupied"] and state["light_on"]:
            self.logger.info(f"{room}: room empty and light is ON -> turning light OFF.")
            state["light_on"] = False
        elif state["occupied"] and not state["light_on"]:
            self.logger.info(f"{room}: room occupied and light is OFF -> keeping/turning light ON for comfort.")
            state["light_on"] = True
        else:
            self.logger.info(f"{room}: lighting state acceptable.")

        if state["energy_status"] == "critical_energy":
            self.logger.info(f"{room}: critical energy handled -> setting energy to normal.")
            state["energy_status"] = "normal_energy"
        elif state["energy_status"] == "high_energy":
            self.logger.info(f"{room}: high energy handled -> setting energy to normal.")
            state["energy_status"] = "normal_energy"
        else:
            self.logger.info(f"{room}: energy already normal.")

        return py_trees.common.Status.SUCCESS


class MarkVisited(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="MarkVisited")
        self.energy_context = context
        self.logger = logger

    def update(self):
        room = self.energy_context.current_room()

        if room is None:
            return py_trees.common.Status.FAILURE

        self.energy_context.room_states[room]["visited"] = True
        self.logger.info(f"{room}: marked as visited.")

        self.energy_context.advance_to_next_room()

        return py_trees.common.Status.SUCCESS


class PrintFinalReport(py_trees.behaviour.Behaviour):
    def __init__(self, context, logger):
        super().__init__(name="PrintFinalReport")
        self.energy_context = context
        self.logger = logger
        self.done = False

    def update(self):
        if self.done:
            return py_trees.common.Status.SUCCESS

        if not self.energy_context.all_rooms_visited():
            return py_trees.common.Status.FAILURE

        self.logger.info("===== FINAL SMART ENERGY REPORT =====")

        for room, state in self.energy_context.room_states.items():
            self.logger.info(
                f"{room}: visited={state['visited']}, "
                f"occupied={state['occupied']}, "
                f"light_on={state['light_on']}, "
                f"energy_status={state['energy_status']}"
            )

        self.logger.info("All priority energy issues have been handled.")
        self.logger.info("=====================================")

        self.done = True
        return py_trees.common.Status.SUCCESS


class SmartEnergyBTExecutor(Node):
    def __init__(self):
        super().__init__("bt_executor")

        self.waypoints = self.load_waypoints()
        self.energy_context = SmartEnergyContext(self.waypoints)

        self.navigation_client = NavigationClient(self)

        self.tree = self.create_tree()
        self.tree.setup(timeout=15)

       # self.timer = self.create_timer(1.0, self.tick_tree)

    def load_waypoints(self):
        package_share = get_package_share_directory("smart_energy_robot")
        waypoint_file = os.path.join(package_share, "config", "waypoints.yaml")

        self.get_logger().info(f"Loading waypoints from: {waypoint_file}")

        with open(waypoint_file, "r") as file:
            data = yaml.safe_load(file)

        return data["waypoints"]

    def create_tree(self):
        root = py_trees.composites.Sequence(
            name="SmartEnergyMission",
            memory=True
        )

        print_initial_state = PrintInitialState(
            self.energy_context,
            self.get_logger()
        )

        mission_loop = py_trees.composites.Selector(
            name="MissionLoop",
            memory=False
        )

        mission_complete = CheckMissionComplete(
            self.energy_context,
            self.get_logger()
        )

        visit_one_room = py_trees.composites.Sequence(
            name="VisitOneRoom",
            memory=True
        )

        visit_one_room.add_children([
            SelectNextRoom(self.energy_context, self.get_logger()),
            NavigateToRoom(self.energy_context, self.get_logger(),self.navigation_client),
            InspectRoom(self.energy_context, self.get_logger()),
            ManageEnergy(self.energy_context, self.get_logger()),
            MarkVisited(self.energy_context, self.get_logger()),
        ])

        mission_loop.add_children([
            mission_complete,
            visit_one_room,
        ])

        final_report = PrintFinalReport(
            self.energy_context,
            self.get_logger()
        )

        root.add_children([
            print_initial_state,
            mission_loop,
            final_report,
        ])

        return py_trees.trees.BehaviourTree(root)

    def tick_tree(self):
        self.tree.tick()

        if self.energy_context.all_rooms_visited():
            self.get_logger().info("BT execution finished. Shutting down node.")
            rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)

    node = SmartEnergyBTExecutor()

    try:
        while rclpy.ok() and not node.energy_context.all_rooms_visited():
            node.tree.tick()
            rclpy.spin_once(node, timeout_sec=0.1)
            time.sleep(0.5)

        node.get_logger().info("BT execution finished. Shutting down node.")

    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
