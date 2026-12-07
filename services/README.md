# Services: server and client (C++ and Python)

**Aim:** Write a ROS 2 service server and client using `example_interfaces/srv/AddTwoInts`, first in C++ and then in Python. Then call the turtlesim `/spawn` service from code.

## Part A: C++ (`ament_cmake` package `third`)

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_cmake third --dependencies rclcpp example_interfaces
```

1. Copy `cpp/server.cpp` and `cpp/client.cpp` into `third/src/`.
2. Open `third/CMakeLists.txt` and paste the lines from `cpp/CMakeLists_additions.txt` **before** `ament_package()`.

Build and run:

```bash
cd ~/ros2_ws
colcon build --packages-select third
source install/setup.bash

# Terminal 1
ros2 run third server

# Terminal 2
ros2 run third client 2 3
```

## Part B: Python (`ament_python` package `fourth`)

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python fourth --dependencies rclpy example_interfaces turtlesim
```

1. Copy `python/server.py`, `python/client.py` and `python/spawn.py` into `fourth/fourth/`.
2. Open `fourth/setup.py` and replace the `entry_points` block with the one in `python/setup_entry_points.py`.

Build and run:

```bash
cd ~/ros2_ws
colcon build --packages-select fourth
source install/setup.bash

# Terminal 1
ros2 run fourth server

# Terminal 2
ros2 run fourth client 5 8
```

## Part C: Spawn a turtle from code (`python/spawn.py`)

`spawn.py` is a client for turtlesim's `/spawn` service. It creates `turtle2` at (5, 5).

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2
ros2 run fourth spawn
```
