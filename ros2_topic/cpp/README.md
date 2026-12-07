# Exp 1 – ROS 2 Topics: Publisher and Subscriber (C++)

**Aim:** Write a publisher node and a subscriber node in C++ that talk over a ROS 2 topic.

| File | Node | What it does |
|---|---|---|
| `pub.cpp` | `minimal_publisher` | Publishes `"Hello, world! <n>"` on the topic `topic` every 500 ms |
| `sub.cpp` | `minimal_subscriber` | Subscribes to `topic` and prints each message it receives |

Message type: `std_msgs/msg/String`

---

## Step 1 – Create a workspace (skip if you already have one)

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

## Step 2 – Create the package

```bash
ros2 pkg create --build-type ament_cmake --license Apache-2.0 cpp_pubsub
```

This creates:

```
cpp_pubsub/
├── CMakeLists.txt
├── package.xml
├── include/cpp_pubsub/
└── src/
```

## Step 3 – Add the code

Copy `pub.cpp` and `sub.cpp` into `cpp_pubsub/src/`.

```bash
cd ~/ros2_ws/src/cpp_pubsub/src
gedit pub.cpp     # paste the publisher code
gedit sub.cpp     # paste the subscriber code
```

## Step 4 – Edit `package.xml`

Open `~/ros2_ws/src/cpp_pubsub/package.xml`.

1. Fill in `<description>`, `<maintainer>` and `<license>`.
2. Add these lines **after** `<buildtool_depend>ament_cmake</buildtool_depend>`:

```xml
<depend>rclcpp</depend>
<depend>std_msgs</depend>
```

## Step 5 – Edit `CMakeLists.txt`

Open `~/ros2_ws/src/cpp_pubsub/CMakeLists.txt`.

**a) Find the dependencies.** Below the existing `find_package(ament_cmake REQUIRED)` line, add:

```cmake
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
```

**b) Build the two executables.** Add these lines:

```cmake
add_executable(talker src/pub.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

add_executable(listener src/sub.cpp)
ament_target_dependencies(listener rclcpp std_msgs)
```

**c) Install them** so `ros2 run` can find them:

```cmake
install(TARGETS
  talker
  listener
  DESTINATION lib/${PROJECT_NAME})
```

Keep `ament_package()` as the **last** line of the file.

The finished file looks like this. You can delete the `BUILD_TESTING` block if it is there.

```cmake
cmake_minimum_required(VERSION 3.8)
project(cpp_pubsub)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

add_executable(talker src/pub.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

add_executable(listener src/sub.cpp)
ament_target_dependencies(listener rclcpp std_msgs)

install(TARGETS
  talker
  listener
  DESTINATION lib/${PROJECT_NAME})

ament_package()
```

## Step 6 – Build

```bash
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro jazzy -y
colcon build --packages-select cpp_pubsub
```

## Step 7 – Run

**Terminal 1: publisher**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run cpp_pubsub talker
```

**Terminal 2: subscriber**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run cpp_pubsub listener
```

Expected output:

```
[INFO] [minimal_publisher]: Publishing: 'Hello, world! 0'
[INFO] [minimal_publisher]: Publishing: 'Hello, world! 1'
...
[INFO] [minimal_subscriber]: I heard: 'Hello, world! 0'
[INFO] [minimal_subscriber]: I heard: 'Hello, world! 1'
```

Press `Ctrl+C` in each terminal to stop.

## Step 8 – Inspect the topic (Terminal 3)

```bash
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 topic list
ros2 topic info /topic
ros2 topic echo /topic
ros2 topic hz /topic
rqt_graph
```

## Common errors

| Error | Fix |
|---|---|
| `Package 'cpp_pubsub' not found` | Run `source install/setup.bash` in that terminal |
| `No executable found` | The `install(TARGETS ...)` block is missing from `CMakeLists.txt`; add it and rebuild |
| `Could not find a package configuration file provided by "rclcpp"` | Run `source /opt/ros/jazzy/setup.bash` before `colcon build` |
| `fatal error: rclcpp/rclcpp.hpp: No such file` | Add `find_package(rclcpp REQUIRED)` and the `ament_target_dependencies` lines |
| `Cannot find source file: src/pub.cpp` | The file must be in `cpp_pubsub/src/` with exactly that name |
