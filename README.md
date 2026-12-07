# ROS 2 Lab (Jazzy)

Lab programs and step-by-step notes for **ROS 2 Jazzy on Ubuntu 24.04 LTS**.

## Contents

| Folder | What you learn | Main files |
|---|---|---|
| [`turtlesim/`](turtlesim/) | ROS 2 CLI with turtlesim: nodes, topics, services, parameters, rqt | `README.md` (commands) |
| [`topics/`](topics/) | Publisher that drives turtle1 on `/turtle1/cmd_vel`; launch files | `mov.py`, `launch/talker_listener.launch.py` |
| [`services/`](services/) | `AddTwoInts` server and client in C++ and Python; calling turtlesim `/spawn` | `cpp/`, `python/` |
| [`tf/`](tf/) | TF2 broadcaster and listener: turtle2 follows turtle1 | `broadcaster.py`, `listener.py`, `launch/tf2_demo.launch.py` |
| [`rviz/`](rviz/) | RViz2 markers, and a URDF robot model shown in RViz2 | `markers/`, `urdf_model/` |
| [`gazebo/`](gazebo/) | Gazebo Harmonic custom world; lidar, camera and IMU sensors; `ros_gz_bridge` | `worlds/custom_world.sdf`, `README.md` |
| [`micro_ros/`](micro_ros/) | micro-ROS on ESP32 over USB serial, with an ultrasonic sensor | `.ino` sketches, `ros2_subscriber/sub.py` |

Suggested lab order: turtlesim → topics → services → tf → rviz → gazebo → micro_ros.

## Repository layout

```
ROS2_LAB/
├── README.md
├── turtlesim/
│   └── README.md
├── topics/
│   ├── README.md
│   ├── mov.py
│   └── launch/talker_listener.launch.py
├── services/
│   ├── README.md
│   ├── cpp/
│   │   ├── server.cpp
│   │   ├── client.cpp
│   │   └── CMakeLists_additions.txt
│   └── python/
│       ├── server.py
│       ├── client.py
│       ├── spawn.py
│       └── setup_entry_points.py
├── tf/
│   ├── README.md
│   ├── broadcaster.py
│   ├── listener.py
│   └── launch/tf2_demo.launch.py
├── rviz/
│   ├── README.md
│   ├── markers/
│   │   ├── README.md
│   │   └── basic_shapes.py
│   └── urdf_model/
│       ├── README.md
│       ├── setup.py
│       ├── urdf/my_robot.urdf
│       └── launch/display.launch.py
├── gazebo/
│   ├── README.md
│   └── worlds/custom_world.sdf
└── micro_ros/
    ├── README.md
    ├── esp32_hello_publisher/esp32_hello_publisher.ino
    ├── esp32_ultrasonic_publisher/esp32_ultrasonic_publisher.ino
    └── ros2_subscriber/sub.py
```

## Workspace basics

```bash
# one-time: create a workspace
mkdir -p ~/ros2_ws/src

# every new terminal
source /opt/ros/jazzy/setup.bash

# after creating or editing a package
cd ~/ros2_ws
colcon build
source install/setup.bash
```

Each folder holds only the files you write yourself. Create the package with `ros2 pkg create` as its README shows, then copy the files into it.
