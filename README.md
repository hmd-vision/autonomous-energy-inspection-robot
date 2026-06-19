# Autonomous Energy Inspection Robot

<p align="center">
  <img src="Images/header.png" alt="Autonomous Energy Inspection Robot" width="100%">
</p> 

![ROS 2](https://img.shields.io/badge/ROS%202-Humble-22314E?logo=ros&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![TurtleBot3](https://img.shields.io/badge/TurtleBot3-Burger-00A98F)
![Nav2](https://img.shields.io/badge/Nav2-Navigation-6C63FF)
![Behaviour Trees](https://img.shields.io/badge/Behaviour%20Trees-PyTrees-green)
![PDDL](https://img.shields.io/badge/PDDL-Planning-orange)



---

## 📌 Overview

This repository contains an autonomous energy inspection robot built with **ROS 2**, **TurtleBot3**, **Nav2**, **PyTrees behaviour trees**, and **PDDL planning**.

The robot patrols named room waypoints in a simulated indoor house environment, inspects occupancy and lighting conditions, handles high and critical energy states, and follows a priority-aware inspection order.

The energy-management rule is:

- If the room is occupied, the light should be **ON**.
- If the room is unoccupied, the light should be **OFF**.
- If a room has high or critical energy usage, the robot prioritises that room and resets its energy state to normal after inspection.

The project combines:

- **PyTrees Behaviour Tree** for robot execution and decision-making.
- **PDDL** for symbolic planning and priority-aware task ordering.
- **Nav2** for autonomous navigation in the TurtleBot3 Gazebo house map.

---

## ✨ Main Features

- TurtleBot3 simulation in a Gazebo house environment.
- RViz/Nav2 navigation using a saved occupancy map.
- Five named inspection waypoints:
  - lounge
  - kitchen
  - bathroom
  - bedroom
  - office
- Random assignment of:
  - one critical-energy room
  - one high-energy room
- Priority-aware inspection rule:
  1. critical-energy room first
  2. high-energy room second
  3. remaining rooms afterwards
- Simulated occupancy and lighting status.
- Energy-management actions at each inspected room.
- PDDL domain and problem files.
- PDDL plan demonstration using `pyperplan`.
- PyTrees-based behaviour tree executor.
- Navigation fallback handling for robust simulation behaviour.

---

## 🧠 System Architecture

```text
+-----------------------------+
|        PDDL Planning        |
|  Priority-aware visit order |
+--------------+--------------+
               |
               v
+-----------------------------+
|    PyTrees BT Executor      |
| Select -> Navigate ->       |
| Inspect -> Manage Energy -> |
| Mark Visited                |
+--------------+--------------+
               |
               v
+-----------------------------+
|          Nav2 Client        |
|    NavigateToPose goals     |
+--------------+--------------+
               |
               v
+-----------------------------+
|   TurtleBot3 House World    |
|      Gazebo + RViz + Map    |
+-----------------------------+
```

---

## 📁 Repository Structure

```text
autonomous-energy-inspection-robot/
├── behavior_trees_xml/
│   └── smart_energy_bt.xml
├── config/
│   ├── waypoints.yaml
│   └── urdf/
│       └── turtlebot3_burger_fixed.urdf
├── Images/
├── launch/
│   └── smart_energy_launch.py
├── Maps/
│   ├── house_explored.pgm
│   └── house_explored.yaml
├── pddl/
│   ├── smart_energy_domain.pddl
│   └── smart_energy_problem.pddl
├── resource/
├── smart_energy_robot/
│   ├── __init__.py
│   ├── bt_executor.py
│   ├── navigation_client.py
│   ├── pddl_plan_demo.py
│   ├── plansys2_problem_node.py
│   └── smart_energy_manager.py
├── test/
├── package.xml
├── setup.py
├── setup.cfg
└── README.md
```

---

## 🌍 Waypoints

The robot uses five named room waypoints:

| Waypoint   | Purpose                     |
| ---------- | --------------------------- |
| `lounge`   | Main living area inspection |
| `kitchen`  | Kitchen inspection          |
| `bathroom` | Bathroom-area inspection    |
| `bedroom`  | Bedroom inspection          |
| `office`   | Office inspection           |

Waypoint coordinates are stored in:

```text
config/waypoints.yaml
```

The bathroom waypoint is placed at a safe reachable inspection location to improve Nav2 reliability in narrow spaces.

---

## 🌳 Behaviour Tree Execution

The acting system is implemented using **PyTrees** in:

```text
smart_energy_robot/bt_executor.py
```

The behaviour tree repeatedly:

1. selects the next room,
2. sends a navigation goal,
3. inspects the room,
4. manages lighting and energy state,
5. marks the room as visited,
6. checks whether the mission is complete.

Main behaviour nodes:

| Behaviour Node         | Purpose                                            |
| ---------------------- | -------------------------------------------------- |
| `PrintInitialState`    | Displays selected priority rooms and initial state |
| `CheckMissionComplete` | Checks whether all rooms have been handled         |
| `SelectNextRoom`       | Chooses the next room based on priority            |
| `NavigateToRoom`       | Sends a Nav2 goal to the selected waypoint         |
| `InspectRoom`          | Simulates room occupancy and light inspection      |
| `ManageEnergy`         | Applies the energy-management rule                 |
| `MarkVisited`          | Marks the room as visited and clears priority      |
| `PrintFinalReport`     | Prints final mission summary                       |

The behaviour tree is reactive because it checks and updates the world state during execution rather than following a fixed hard-coded route.

---

## ⚡ Energy Management Logic

At each waypoint, the robot performs a simulated room inspection.

```text
Occupied room      -> light should be ON
Unoccupied room    -> light should be OFF
High energy room   -> reduce to normal energy
Critical room      -> handle first and reduce to normal energy
```

The terminal output reports:

- selected critical-energy room
- selected high-energy room
- robot navigation status
- room inspection result
- light-control decision
- energy-management action
- final mission completion status

---

## 🧩 PDDL Planning Model

The PDDL files are stored in:

```text
pddl/smart_energy_domain.pddl
pddl/smart_energy_problem.pddl
```

The planning model represents:

- robot location
- visited and unvisited rooms
- critical-energy rooms
- high-energy rooms
- normal-energy rooms
- priority completion status

Main predicates include:

| Predicate         | Meaning                                   |
| ----------------- | ----------------------------------------- |
| `robot_at`        | Robot is at a waypoint                    |
| `visited`         | Waypoint has been inspected               |
| `unvisited`       | Waypoint has not yet been inspected       |
| `critical_energy` | Waypoint has critical energy priority     |
| `high_energy`     | Waypoint has high energy priority         |
| `normal_energy`   | Waypoint has normal energy status         |
| `critical_done`   | Critical-energy waypoint has been handled |
| `high_done`       | High-energy waypoint has been handled     |

Main actions include:

| Action            | Purpose                          |
| ----------------- | -------------------------------- |
| `handle_critical` | Handles the critical-energy room |
| `handle_high`     | Handles the high-energy room     |
| `inspect_normal`  | Inspects normal-priority rooms   |

---

## 🎯 Priority Planning Rule

The generated plan must follow this order:

```text
critical energy room -> high energy room -> normal rooms
```

This is enforced using:

- `critical_done`
- `high_done`

The `handle_high` action requires `critical_done`, so the high-energy room cannot be handled before the critical-energy room.

The `inspect_normal` action requires both `critical_done` and `high_done`, so normal rooms cannot be inspected before the priority rooms are handled.

---

## 🧪 PDDL Planner Demonstration

The PDDL planner demonstration is implemented in:

```text
smart_energy_robot/pddl_plan_demo.py
```

It uses `pyperplan` to generate a plan from the PDDL domain and problem files.

Run it using:

```bash
cd ~/<your_ros2_ws>
source install/setup.bash
ros2 run smart_energy_robot pddl_plan_demo
```

Example output:

```text
handle_critical bedroom
handle_high office
inspect_normal kitchen
inspect_normal lounge
inspect_normal bathroom
```

The exact room names depend on the PDDL problem file or randomised setup, but the priority order remains correct.

---

## 🚀 Installation

Create a ROS 2 workspace:

```bash
mkdir -p ~/<your_ros2_ws>/src
cd ~/<your_ros2_ws>/src
git clone https://github.com/hmd-vision/autonomous-energy-inspection-robot.git
```

Build the package:

```bash
cd ~/<your_ros2_ws>
colcon build --packages-select smart_energy_robot
source install/setup.bash
```

---

## ▶️ Running the Full Gazebo/Nav2 Demo

### Terminal 1: Start Gazebo

```bash
source ~/.bashrc
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_house.launch.py x_pose:=-1.5 y_pose:=0.5
```

### Terminal 2: Start Nav2 and RViz

```bash
source ~/.bashrc

ros2 launch turtlebot3_navigation2 navigation2.launch.py \
use_sim_time:=True \
map:=$HOME/<your_ros2_ws>/src/autonomous-energy-inspection-robot/Maps/house_explored.yaml
```

### Terminal 3: Set the Initial Pose

```bash
source ~/.bashrc

ros2 topic pub --once /initialpose geometry_msgs/msg/PoseWithCovarianceStamped "{
header: {frame_id: 'map'},
pose: {
  pose: {
    position: {x: -1.5, y: 0.5, z: 0.0},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  },
  covariance: [
    0.25, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.25, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.1
  ]
}
}"
```

Check that Nav2 is ready:

```bash
ros2 action list | grep navigate
```

### Terminal 4: Run the Behaviour Tree Executor

```bash
cd ~/<your_ros2_ws>
source install/setup.bash
ros2 run smart_energy_robot bt_executor
```

---


## 🧾 Main Source Files

| File                                          | Purpose                                                    |
| --------------------------------------------- | ---------------------------------------------------------- |
| `smart_energy_robot/bt_executor.py`           | PyTrees behaviour tree execution logic                     |
| `smart_energy_robot/navigation_client.py`     | Nav2 `NavigateToPose` action client                        |
| `smart_energy_robot/smart_energy_manager.py`  | Simulated occupancy, lighting, and energy-state management |
| `smart_energy_robot/pddl_plan_demo.py`        | PDDL planning demonstration                                |
| `smart_energy_robot/plansys2_problem_node.py` | PlanSys2 problem setup interface                           |
| `pddl/smart_energy_domain.pddl`               | PDDL domain model                                          |
| `pddl/smart_energy_problem.pddl`              | PDDL problem instance                                      |
| `config/waypoints.yaml`                       | Named waypoint coordinates                                 |
| `behavior_trees_xml/smart_energy_bt.xml`      | Behaviour tree XML structure                               |

---

## ✅ Testing and Evidence

The project was tested in several stages:

1. The PDDL planner was tested separately to confirm the priority-aware plan.
2. Nav2 goals were tested manually in RViz to confirm waypoint navigation.
3. The full PyTrees behaviour tree was executed with Gazebo and Nav2 running.

The final successful run demonstrated:

- random critical and high-energy room selection
- correct priority visit order
- robot navigation between waypoints
- room inspection
- light-control decisions
- energy-management actions
- final mission completion output

---

## ⚠️ Notes and Limitations

- The PDDL planning demonstration is implemented separately from the live Nav2 execution.
- The PyTrees executor performs the robot inspection and energy-management behaviour in simulation.
- A fallback mechanism is included in the behaviour tree. If Nav2 cannot reach a waypoint due to localisation or costmap issues, the system continues with a simulated inspection fallback.
- The bathroom waypoint is placed at a safe reachable inspection location to improve Nav2 reliability in narrow areas.

---

## 🛠️ Technologies Used

- ROS 2 Humble
- TurtleBot3
- Gazebo
- RViz
- Nav2
- PyTrees
- PDDL
- Python

---


The PDDL planning demonstration is implemented separately from the live Nav2 execution.

The planner generates the required priority-aware inspection plan.

The PyTrees executor performs the robot inspection and energy-management behaviour in simulation.

A fallback mechanism is included in the behaviour tree. If Nav2 cannot reach a waypoint due to localisation or costmap issues, the system continues with a simulated inspection fallback.

This makes the behaviour robust during Gazebo testing while still demonstrating the intended robot reasoning and energy-management logic.

---


