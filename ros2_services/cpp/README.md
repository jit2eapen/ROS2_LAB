# Exp 2 – ROS 2 Services: Server and Client (C++)

**Aim:** Write a service server and a service client in C++. The client sends two integers and the server replies with their sum.

| File | Node | What it does |
|---|---|---|
| `server.cpp` | `add_two_ints_server` | Offers the service `add_two_ints` and returns `a + b` |
| `client.cpp` | `add_two_ints_client` | Reads two numbers from the command line, calls `add_two_ints` and prints the sum |

Service type: `example_interfaces/srv/AddTwoInts`

```
int64 a
int64 b
---
int64 sum
```

The part above `---` is the **request** and the part below is the **response**.

---

## Step 1 – Create a workspace (skip if you already have one)

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

## Step 2 – Create the package

```bash
ros2 pkg create --build-type ament_cmake --license Apache-2.0 cpp_srvcli --dependencies rclcpp example_interfaces
```

`--dependencies rclcpp example_interfaces` adds the needed lines to `package.xml` and the `find_package` lines to `CMakeLists.txt` for you.

## Step 3 – Add the code

Copy `server.cpp` and `client.cpp` into `cpp_srvcli/src/`.

```bash
cd ~/ros2_ws/src/cpp_srvcli/src
gedit server.cpp  # paste the server code
gedit client.cpp  # paste the client code
```

## Step 4 – Check `package.xml`

Open `~/ros2_ws/src/cpp_srvcli/package.xml`. Because of `--dependencies`, it should already have:

```xml
<depend>rclcpp</depend>
<depend>example_interfaces</depend>
```

If they are missing, add them after `<buildtool_depend>ament_cmake</buildtool_depend>`. Fill in `<description>`, `<maintainer>` and `<license>`.

## Step 5 – Edit `CMakeLists.txt`

Open `~/ros2_ws/src/cpp_srvcli/CMakeLists.txt`.

**a) Check the dependencies.** These should already be below `find_package(ament_cmake REQUIRED)`. Add them if they're missing:

```cmake
find_package(rclcpp REQUIRED)
find_package(example_interfaces REQUIRED)
```

**b) Build the two executables:**

```cmake
add_executable(server src/server.cpp)
ament_target_dependencies(server rclcpp example_interfaces)

add_executable(client src/client.cpp)
ament_target_dependencies(client rclcpp example_interfaces)
```

**c) Install them** so `ros2 run` can find them:

```cmake
install(TARGETS
  server
  client
  DESTINATION lib/${PROJECT_NAME})
```

Keep `ament_package()` as the **last** line of the file.

The finished file looks like this. You can delete the `BUILD_TESTING` block if it is there.

```cmake
cmake_minimum_required(VERSION 3.8)
project(cpp_srvcli)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(example_interfaces REQUIRED)

add_executable(server src/server.cpp)
ament_target_dependencies(server rclcpp example_interfaces)

add_executable(client src/client.cpp)
ament_target_dependencies(client rclcpp example_interfaces)

install(TARGETS
  server
  client
  DESTINATION lib/${PROJECT_NAME})

ament_package()
```

## Step 6 – Build

```bash
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro jazzy -y
colcon build --packages-select cpp_srvcli
```

## Step 7 – Run

**Terminal 1: server**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run cpp_srvcli server
```

**Terminal 2: client** (give two numbers)

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run cpp_srvcli client 2 3
```

Expected output:

```
# Terminal 1 (server)
[INFO] [rclcpp]: Ready to add two ints.
[INFO] [rclcpp]: Incoming request
a: 2 b: 3
[INFO] [rclcpp]: sending back response: [5]

# Terminal 2 (client)
[INFO] [rclcpp]: Sum: 5
```

The client exits after one answer. The server keeps running, so you can call it again with other numbers. Press `Ctrl+C` to stop the server.

## Step 8 – Inspect the service (Terminal 3)

```bash
source /opt/ros/jazzy/setup.bash
ros2 service list
ros2 service type /add_two_ints
ros2 interface show example_interfaces/srv/AddTwoInts
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 2, b: 3}"
```

`ros2 service call` sends a request from the terminal without writing a client.

## Topic vs Service

| | Topic (Exp 1) | Service (Exp 2) |
|---|---|---|
| Pattern | Publish / subscribe | Request / response |
| Direction | One way | Two way |
| Timing | Continuous stream | Only when called |
| Example | Sensor data | "Add these two numbers", "Spawn a turtle" |

## Common errors

| Error | Fix |
|---|---|
| Client keeps printing `service not available, waiting again...` | Start the server first, and use the same service name (`add_two_ints`) in both |
| `usage: add_two_ints_client X Y` | Give two numbers: `ros2 run cpp_srvcli client 2 3` |
| `No executable found` | The `install(TARGETS ...)` block is missing from `CMakeLists.txt`; add it and rebuild |
| `add_executable cannot create target "server" because another target with the same name already exists` | Each `add_executable` needs its own name: `server` for `server.cpp`, `client` for `client.cpp` |
| `Could not find a package configuration file provided by "example_interfaces"` | Run `sudo apt install ros-jazzy-example-interfaces` |
