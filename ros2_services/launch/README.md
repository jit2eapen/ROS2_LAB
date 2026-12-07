# Exp 2 – ROS 2 Services: Launch the Server and Client Together

**Aim:** Start the service server and client with one `ros2 launch` command, and pass the two numbers to the client from the command line.

Do the `python/` (or `cpp/`) part first. This launch file starts the `server` and `client` executables built there.

| File | What it is |
|---|---|
| `srvcli.launch.py` | Starts `server` and `client`, sending the numbers `a` and `b` (default 5 and 8) to the client |

## How the launch file works

```python
DeclareLaunchArgument('a', default_value='5'),   # makes  a:=...  available on the command line
DeclareLaunchArgument('b', default_value='8'),

Node(
    package='py_srvcli',
    executable='client',
    arguments=[LaunchConfiguration('a'), LaunchConfiguration('b')],  # same as: ros2 run py_srvcli client 5 8
    output='screen'
)
```

- `DeclareLaunchArgument` creates a launch argument with a default value.
- `LaunchConfiguration('a')` reads that value when the launch starts.
- `arguments=[...]` passes the values to the program, like typing them after `ros2 run`.

If the client starts before the server is ready, it prints `service not available, waiting again...` and waits, so the order doesn't matter.

> **Note:** Don't add `name=` to the client `Node(...)`. It makes the launch add extra `--ros-args` words after the numbers. The C++ client checks that it gets exactly two arguments (`argc != 3`), so it would stop with `usage: add_two_ints_client X Y`.

---

## A. Python package (`py_srvcli`)

### Step 1 – Make a `launch` folder and add the file

```bash
cd ~/ros2_ws/src/py_srvcli
mkdir launch
gedit launch/srvcli.launch.py     # paste the launch code
```

The package now looks like this:

```
py_srvcli/
├── launch/
│   └── srvcli.launch.py
├── package.xml
├── py_srvcli/
│   ├── __init__.py
│   ├── server.py
│   └── client.py
├── resource/py_srvcli
├── setup.cfg
└── setup.py
```

### Step 2 – Edit `setup.py` (`data_files`)

Add the launch line to `data_files` so the launch file gets installed:

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/srvcli.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

Keep the `entry_points` from the `python/` README (`server` and `client`).

### Step 3 – Edit `package.xml` (optional)

You can skip this step. The launch runs without it on a normal ROS 2 Jazzy install. Adding it is good practice, because it lets `rosdep` install the launch tools on a machine that doesn't have them:

```xml
<exec_depend>ros2launch</exec_depend>
```

### Step 4 – Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select py_srvcli
source install/setup.bash

ros2 launch py_srvcli srvcli.launch.py              # uses a=5, b=8
ros2 launch py_srvcli srvcli.launch.py a:=10 b:=20  # your own numbers
```

---

## B. C++ package (`cpp_srvcli`)

### Step 1 – Make a `launch` folder and add the file

```bash
cd ~/ros2_ws/src/cpp_srvcli
mkdir launch
gedit launch/srvcli.launch.py     # paste the launch code
```

In the file, change both `package='py_srvcli'` lines to `package='cpp_srvcli'`.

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
colcon build --packages-select cpp_srvcli
source install/setup.bash

ros2 launch cpp_srvcli srvcli.launch.py              # uses a=5, b=8
ros2 launch cpp_srvcli srvcli.launch.py a:=10 b:=20  # your own numbers
```

---

## Expected output (Python, a=5 b=8)

```
[INFO] [server-1]: process started with pid [...]
[INFO] [client-2]: process started with pid [...]
[server-1] [INFO] [minimal_service]: Incoming request
[server-1] a: 5 b: 8
[client-2] [INFO] [minimal_client_async]: Result of add_two_ints: for 5 + 8 = 13
[INFO] [client-2]: process has finished cleanly [pid ...]
```

The client finishes after one answer, but the server keeps running. Press `Ctrl+C` once to stop it.

While the server is still running, you can send more requests from another terminal:

```bash
source /opt/ros/jazzy/setup.bash
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 7, b: 6}"
```

## Common errors

| Error | Fix |
|---|---|
| `file 'srvcli.launch.py' was not found in the share directory` | The launch file isn't installed. Check `data_files` (Python) or `install(DIRECTORY launch ...)` (C++), then rebuild |
| C++ client prints `usage: add_two_ints_client X Y` | Remove any `name=`, `parameters=` or `remappings=` from the client `Node(...)` (see the note above) |
| `ValueError: invalid literal for int()` | `a` and `b` must be whole numbers, for example `a:=10 b:=20` |
| `executable 'server' not found` | The `package=` name in the launch file doesn't match the package, or the executable isn't built |
| `Package 'py_srvcli' not found` | Run `source install/setup.bash` in that terminal |
