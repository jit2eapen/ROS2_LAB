# Exp 4 – TF2: Broadcaster and Listener (turtle2 follows turtle1)

**Aim:**

1. Write a TF2 **broadcaster** that publishes each turtle's position as a coordinate frame.
2. Write a TF2 **listener** that uses those frames to make turtle2 follow turtle1.
3. Start everything at once with a launch file.

| File | Executable | What it does |
| --- | --- | --- |
| `broadcaster.py` | `broad` | Subscribes to `/<turtle>/pose` and broadcasts the transform `world → <turtle>` |
| `listener.py` | `list` | Spawns turtle2, looks up the transform `turtle2 → turtle1`, and sends speed commands on `turtle2/cmd_vel` so turtle2 drives towards turtle1 |
| `mov.py` | `mover` | Drives turtle1 in a circle (the same program as Exp 3) |
| `launch/tf2_demo.launch.py` |  | Starts turtlesim, two broadcasters, the mover and the listener |

---

## What is TF2?

A robot has many parts, each with its own **coordinate frame**, for example `world`, `base_link` and `camera`. TF2 keeps track of how every frame is placed relative to the others, over time.

- A **broadcaster** publishes a transform: where one frame is, relative to another (translation x, y, z and rotation as a quaternion).
- A **listener** asks TF2 for a transform between any two frames, even if no one broadcast that pair directly.

In this experiment there are three frames:

```
          world
         /     \
   turtle1     turtle2
```

The broadcasters publish `world → turtle1` and `world → turtle2`. The listener asks for `turtle2 → turtle1`, meaning where turtle1 is as seen from turtle2. TF2 works that out from the two broadcast transforms.

---

## Part A – Set up

### A1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-turtlesim ros-jazzy-tf2-ros-py ros-jazzy-tf2-tools
```

| Package | Why |
| --- | --- |
| `ros-jazzy-turtlesim` | The simulator with the turtles |
| `ros-jazzy-tf2-ros-py` | The Python TF2 library (`TransformBroadcaster`, `Buffer`, `TransformListener`) |
| `ros-jazzy-tf2-tools` | Tools to inspect frames: `tf2_echo`, `view_frames` |

### A2. Create the package

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 py_tf2 --dependencies rclpy geometry_msgs tf2_ros_py turtlesim
```

### A3. Edit `package.xml`

`--dependencies` adds most of these. Make sure all four are there, after the `<license>` line. `python3-numpy` usually needs adding by hand, because the broadcaster uses `numpy`:

```xml
<depend>geometry_msgs</depend>
<depend>python3-numpy</depend>
<depend>tf2_ros_py</depend>
<depend>turtlesim</depend>
```

---

## Part B – Program 1: The broadcaster (`broadcaster.py`)

The broadcaster listens to a turtle's pose (`/turtle1/pose`) and turns it into a TF2 transform from `world` to that turtle.

| Part of the code | What it does |
| --- | --- |
| `declare_parameter('turtlename', 'turtle')` | Reads which turtle to follow from a parameter, so the same program works for turtle1 and turtle2 |
| `TransformBroadcaster(self)` | Creates the object that sends transforms |
| `create_subscription(Pose, f'/{self.turtlename}/pose', ...)` | Gets the turtle's x, y and angle (theta) every time it moves |
| `t.header.frame_id = 'world'`, `t.child_frame_id = self.turtlename` | The transform goes from the `world` frame to the turtle's frame |
| `t.transform.translation.x/y/z` | Position: the turtle's x and y; z is 0 because turtlesim is 2D |
| `quaternion_from_euler(0, 0, msg.theta)` | Converts the turtle's angle into a quaternion, the form TF2 uses for rotation |
| `self.tf_broadcaster.sendTransform(t)` | Publishes the transform |

### B1. Add the code

```bash
cd ~/ros2_ws/src/py_tf2
gedit py_tf2/broadcaster.py      # paste broadcaster.py
```

### B2. Edit `setup.py` (`entry_points`)

```python
entry_points={
    'console_scripts': [
        'broad = py_tf2.broadcaster:main',
    ],
},
```

### B3. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_tf2
source install/setup.bash
```

### B4. Run

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2: broadcast world → turtle1
ros2 run py_tf2 broad --ros-args -p turtlename:=turtle1

# Terminal 3: move turtle1 with the arrow keys
ros2 run turtlesim turtle_teleop_key

# Terminal 4: watch the transform change as turtle1 moves
ros2 run tf2_ros tf2_echo world turtle1
```

`--ros-args -p turtlename:=turtle1` sets the `turtlename` parameter, so this broadcaster publishes turtle1's frame.

Expected output in Terminal 4:

```
At time 1733580000.123456789
- Translation: [5.544, 5.544, 0.000]
- Rotation: in Quaternion [0.000, 0.000, 0.000, 1.000]
...
```

---

## Part C – Program 2: The listener (`listener.py`)

The listener spawns turtle2, then once a second asks TF2 where turtle1 is relative to turtle2 and steers turtle2 towards it.

| Part of the code | What it does |
| --- | --- |
| `declare_parameter('target_frame', 'turtle1')` | The frame to follow, turtle1 by default |
| `Buffer()` and `TransformListener(self.tf_buffer, self)` | Receive all transforms and store them, so they can be looked up |
| `create_client(Spawn, 'spawn')` | Service client used once to create turtle2 at (4, 2) |
| `create_publisher(Twist, 'turtle2/cmd_vel', 1)` | Sends speed commands to turtle2 |
| `create_timer(1.0, self.on_timer)` | Runs `on_timer` every second |
| `lookup_transform('turtle2', 'turtle1', rclpy.time.Time())` | Gets the latest position of turtle1 as seen from turtle2 |
| `math.atan2(y, x)` | Angle to turn towards turtle1 → `angular.z` |
| `math.sqrt(x**2 + y**2)` | Distance to turtle1 → `linear.x`. Far away = faster, close = slower |

### C1. Add the code

```bash
cd ~/ros2_ws/src/py_tf2
gedit py_tf2/listener.py      # paste listener.py
```

### C2. Edit `setup.py` (`entry_points`)

Add the `list` line:

```python
entry_points={
    'console_scripts': [
        'broad = py_tf2.broadcaster:main',
        'list = py_tf2.listener:main',
    ],
},
```

### C3. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_tf2
source install/setup.bash
```

### C4. Run

You need one broadcaster for each turtle.

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2: broadcast world → turtle1
ros2 run py_tf2 broad --ros-args -p turtlename:=turtle1

# Terminal 3: broadcast world → turtle2
ros2 run py_tf2 broad --ros-args -p turtlename:=turtle2

# Terminal 4: spawn turtle2 and make it follow turtle1
ros2 run py_tf2 list --ros-args -p target_frame:=turtle1

# Terminal 5: move turtle1 with the arrow keys
ros2 run turtlesim turtle_teleop_key
```

Expected output in Terminal 4:

```
[INFO] [turtle_tf2_frame_listener]: Successfully spawned turtle2
```

Drive turtle1 around. turtle2 should chase it.

---

## Part D – Launch everything together

The launch file starts turtlesim, both broadcasters, the listener, and `mov.py` to drive turtle1 in a circle automatically, so no teleop is needed.

### D1. Add `mov.py` and the launch file

```bash
cd ~/ros2_ws/src/py_tf2
gedit py_tf2/mov.py                  # paste mov.py
mkdir launch
gedit launch/tf2_demo.launch.py      # paste the launch code
```

The package now looks like this:

```
py_tf2/
├── launch/
│   └── tf2_demo.launch.py
├── package.xml
├── py_tf2/
│   ├── __init__.py
│   ├── broadcaster.py
│   ├── listener.py
│   └── mov.py
├── resource/py_tf2
├── setup.cfg
└── setup.py
```

### D2. Edit `setup.py`

**`data_files`**: add the launch line so the launch file gets installed.

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/tf2_demo.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

**`entry_points`**: add the `mover` line.

```python
entry_points={
    'console_scripts': [
        'broad = py_tf2.broadcaster:main',
        'list = py_tf2.listener:main',
        'mover = py_tf2.mov:main',
    ],
},
```

Adding `<exec_depend>ros2launch</exec_depend>` to `package.xml` is optional, since the launch runs without it on a normal ROS 2 Jazzy install.

### D3. Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select py_tf2
source install/setup.bash
ros2 launch py_tf2 tf2_demo.launch.py
```

The launch file starts these nodes:

| Node | From | Job |
| --- | --- | --- |
| `sim` | `turtlesim_node` | Opens the window with turtle1 |
| `broadcaster1` | `broad`, `turtlename:=turtle1` | Broadcasts `world → turtle1` |
| `broadcaster2` | `broad`, `turtlename:=turtle2` | Broadcasts `world → turtle2` |
| `mov` | `mover` | Drives turtle1 in a circle |
| `listener` | `list`, `target_frame:=turtle1` | Spawns turtle2 and makes it follow turtle1 |

turtle1 drives in a circle and turtle2 follows it. Press `Ctrl+C` once to stop everything.

To make turtle2 go to a different frame, change the launch argument. For example, `world` is at the bottom-left corner (0, 0):

```bash
ros2 launch py_tf2 tf2_demo.launch.py target_frame:=world
```

---

## Part E – Inspect the frames

Run these in a new terminal while the launch is running.

```bash
source /opt/ros/jazzy/setup.bash
ros2 run tf2_ros tf2_echo turtle2 turtle1
ros2 run tf2_tools view_frames
rviz2
```

| Command | What it does |
| --- | --- |
| `ros2 run tf2_ros tf2_echo turtle2 turtle1` | Prints where turtle1 is relative to turtle2, the same transform the listener uses |
| `ros2 run tf2_tools view_frames` | Listens for 5 s and saves `frames_<date>.pdf`, a drawing of the frame tree `world → turtle1, turtle2` |
| `rviz2` | Set **Fixed Frame** to `world`, then **Add → TF**. Each frame shows as a set of axes that moves with its turtle |

---

## Common errors

| Error | Fix |
| --- | --- |
| `Could not transform turtle2 to turtle1: ... does not exist` | A broadcaster is missing. Run one for each turtle, with `turtlename:=turtle1` and `turtlename:=turtle2` |
| `ModuleNotFoundError: No module named 'numpy'` | Run `sudo apt install python3-numpy` |
| `ModuleNotFoundError: No module named 'tf2_ros'` | Run `sudo apt install ros-jazzy-tf2-ros-py` |
| `A turtle named [turtle2] already exists` | turtle2 was already spawned. Restart turtlesim |
| `file 'tf2_demo.launch.py' was not found in the share directory` | Check the `data_files` line in `setup.py`, then rebuild |
| `No executable found` | Check the `entry_points` names in `setup.py`, then rebuild |
| `Package 'py_tf2' not found` | Run `source install/setup.bash` in that terminal |
