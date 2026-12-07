# Exp 3 – Turtlesim: ROS 2 Commands, Moving and Spawning Turtles

**Aim:**
1. Use turtlesim to explore ROS 2 nodes, topics, services and parameters from the terminal.
2. Write a publisher (`mov.py`) that drives a turtle and a service client (`spawn.py`) that creates a new turtle.
3. Start everything at once with a launch file.

| File | Executable | What it does |
|---|---|---|
| `mov.py` | `mover` | Publishes `geometry_msgs/Twist` on `/turtle1/cmd_vel` every 0.1 s (linear x = 0.5, angular z = 0.4), so the turtle drives in a circle |
| `spawn.py` | `spawn` | Calls the `/spawn` service (`turtlesim/srv/Spawn`) to create `turtle2` at (5, 5) |
| `launch/turtle_sim.launch.py` | | Starts turtlesim, spawns turtle2 and makes both turtles drive in circles |

---

## Part A – Turtlesim from the terminal

### A1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-turtlesim
sudo apt install '~nros-jazzy-rqt*'
```

### A2. Run turtlesim and drive the turtle

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2 (use the arrow keys in this terminal)
ros2 run turtlesim turtle_teleop_key
```

### A3. Nodes and topics

```bash
ros2 node list
ros2 topic list
ros2 topic info /turtle1/cmd_vel
ros2 topic echo /turtle1/cmd_vel
ros2 interface show geometry_msgs/msg/Twist
```

Publish a velocity command from the terminal:

```bash
ros2 topic pub /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
```

### A4. rqt tools

```bash
rqt_graph
rqt
```

### A5. Services

```bash
ros2 service list
ros2 service call /clear std_srvs/srv/Empty
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"
```

Drive the new turtle by remapping the teleop topic:

```bash
ros2 run turtlesim turtle_teleop_key --ros-args --remap turtle1/cmd_vel:=turtle2/cmd_vel
```

### A6. Parameters

```bash
ros2 param list
ros2 param get /turtlesim background_g
ros2 param set /turtlesim background_r 150
```

---

## Part B – Code: move and spawn turtles

### B1. Create the package

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 py_turtle --dependencies rclpy geometry_msgs turtlesim
```

### B2. Add the code and launch file

```bash
cd ~/ros2_ws/src/py_turtle
gedit py_turtle/mov.py        # paste mov.py
gedit py_turtle/spawn.py      # paste spawn.py
mkdir launch
gedit launch/turtle_sim.launch.py   # paste the launch code
```

The package now looks like this:

```
py_turtle/
├── launch/
│   └── turtle_sim.launch.py
├── package.xml
├── py_turtle/
│   ├── __init__.py
│   ├── mov.py
│   └── spawn.py
├── resource/py_turtle
├── setup.cfg
└── setup.py
```

### B3. Check `package.xml`

Because of `--dependencies`, it should already have:

```xml
<depend>rclpy</depend>
<depend>geometry_msgs</depend>
<depend>turtlesim</depend>
```

If they are missing, add them after the `<license>` line. Adding `<exec_depend>ros2launch</exec_depend>` is optional, since the launch runs without it on a normal ROS 2 Jazzy install.

### B4. Edit `setup.py`

**`data_files`**: add the launch line so the launch file gets installed.

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/turtle_sim.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

**`entry_points`**:

```python
entry_points={
    'console_scripts': [
        'mover = py_turtle.mov:main',
        'spawn = py_turtle.spawn:main',
    ],
},
```

### B5. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_turtle
source install/setup.bash
```

### B6. Run each node by itself

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2: turtle1 drives in a circle
ros2 run py_turtle mover

# Terminal 3: turtle2 appears at (5, 5)
ros2 run py_turtle spawn
```

Expected output:

```
[INFO] [minimal_publisher]: Publishing: "geometry_msgs.msg.Vector3(x=0.5, y=0.0, z=0.0)"
[INFO] [turtle_spawner]: Spawned turtle named: turtle2
```

To make `mov.py` drive turtle2 instead, remap its topic:

```bash
ros2 run py_turtle mover --ros-args --remap /turtle1/cmd_vel:=/turtle2/cmd_vel
```

---

## Part C – Launch everything together

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 launch py_turtle turtle_sim.launch.py
```

The launch file starts four nodes:

| Node | From | Job |
|---|---|---|
| `turtlesim` | `turtlesim_node` | Opens the window with turtle1 |
| `turtle_spawner` | `spawn` | Adds turtle2 at (5, 5), then exits |
| `mover1` | `mover` | Drives turtle1 in a circle |
| `mover2` | `mover` + remapping | Same code, but `remappings=[('/turtle1/cmd_vel', '/turtle2/cmd_vel')]` makes it drive turtle2 |

Both turtles should draw circles. Press `Ctrl+C` once to stop everything.

Check it in a new terminal:

```bash
source /opt/ros/jazzy/setup.bash
ros2 node list      # /turtlesim, /mover1, /mover2
ros2 topic list     # /turtle1/cmd_vel and /turtle2/cmd_vel
rqt_graph
```

---

## Common errors

| Error | Fix |
|---|---|
| `Spawn service not available, waiting...` | Start `turtlesim_node` first |
| `A turtle named [turtle2] already exists` | turtle2 was already spawned. Restart turtlesim, or change `request.name` in `spawn.py` |
| Turtle doesn't move | Check the topic name with `ros2 topic list`; it must be `/turtle1/cmd_vel` (or the remapped one) |
| `file 'turtle_sim.launch.py' was not found in the share directory` | Check the `data_files` line in `setup.py`, then rebuild |
| `No executable found` | Check the `entry_points` names in `setup.py`, then rebuild |
| `Package 'py_turtle' not found` | Run `source install/setup.bash` in that terminal |
