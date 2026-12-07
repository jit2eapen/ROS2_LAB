# Exp 1 – ROS 2 Topics: Launch the Publisher and Subscriber Together

**Aim:** Start the publisher and subscriber nodes with one `ros2 launch` command instead of opening two terminals.

Do the `python/` (or `cpp/`) part first. This launch file starts the `talker` and `listener` executables built there.

| File | What it is |
|---|---|
| `pubsub.launch.py` | Starts `talker` (renamed to node `publisher`) and `listener` (renamed to node `subscriber`) and prints both outputs in the same terminal |

## How the launch file works

```python
Node(
    package='py_pubsub',   # package that has the executable
    executable='talker',   # name from entry_points (Python) or add_executable (C++)
    name='publisher',      # node name to use at runtime (overrides the name in the code)
    output='screen'        # print the node's log messages in this terminal
),
```

`generate_launch_description()` returns a `LaunchDescription` holding a list of nodes. `ros2 launch` starts all of them together.

---

## A. Python package (`py_pubsub`)

### Step 1 – Make a `launch` folder and add the file

```bash
cd ~/ros2_ws/src/py_pubsub
mkdir launch
gedit launch/pubsub.launch.py     # paste the launch code
```

The package now looks like this:

```
py_pubsub/
├── launch/
│   └── pubsub.launch.py
├── package.xml
├── py_pubsub/
│   ├── __init__.py
│   ├── pub.py
│   └── sub.py
├── resource/py_pubsub
├── setup.cfg
└── setup.py
```

### Step 2 – Edit `setup.py` (`data_files`)

Add the launch line to `data_files` so the launch file gets installed:

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/pubsub.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

Keep the `entry_points` from the `python/` README (`talker` and `listener`).

### Step 3 – Edit `package.xml` (optional)

You can skip this step. The launch runs without it on a normal ROS 2 Jazzy install. Adding it is good practice, because it lets `rosdep` install the launch tools on a machine that doesn't have them:

```xml
<exec_depend>ros2launch</exec_depend>
```

### Step 4 – Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select py_pubsub
source install/setup.bash
ros2 launch py_pubsub pubsub.launch.py
```

---

## B. C++ package (`cpp_pubsub`)

### Step 1 – Make a `launch` folder and add the file

```bash
cd ~/ros2_ws/src/cpp_pubsub
mkdir launch
gedit launch/pubsub.launch.py     # paste the launch code
```

In the file, change both `package='py_pubsub'` lines to `package='cpp_pubsub'`.

### Step 2 – Edit `CMakeLists.txt`

Add this **before** `ament_package()` so the launch folder gets installed:

```cmake
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/)
```

### Step 3 – Edit `package.xml` (optional)

You can skip this step, as for Python. Adding it is good practice:

```xml
<exec_depend>ros2launch</exec_depend>
```

### Step 4 – Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select cpp_pubsub
source install/setup.bash
ros2 launch cpp_pubsub pubsub.launch.py
```

---

## Expected output

Both nodes print to the same terminal:

```
[INFO] [launch]: All log files can be found below ...
[INFO] [talker-1]: process started with pid [...]
[INFO] [listener-2]: process started with pid [...]
[talker-1] [INFO] [publisher]: Publishing: "Hello World: 0"
[listener-2] [INFO] [subscriber]: I heard: "Hello World: 0"
[talker-1] [INFO] [publisher]: Publishing: "Hello World: 1"
[listener-2] [INFO] [subscriber]: I heard: "Hello World: 1"
```

Press `Ctrl+C` once to stop both nodes.

## Check it (new terminal)

```bash
source /opt/ros/jazzy/setup.bash
ros2 node list        # /publisher and /subscriber, the names given in the launch file
ros2 topic list
ros2 topic echo /topic
rqt_graph
```

## Common errors

| Error | Fix |
|---|---|
| `file 'pubsub.launch.py' was not found in the share directory` | The launch file isn't installed. Check `data_files` (Python) or `install(DIRECTORY launch ...)` (C++), then rebuild |
| `Package 'py_pubsub' not found` | Run `source install/setup.bash` in that terminal |
| `executable 'talker' not found` | The `package=` name in the launch file doesn't match the package, or the executable isn't built |
| Only one node starts | Both `Node(...)` entries must be inside the same `LaunchDescription([...])` list, separated by a comma |
