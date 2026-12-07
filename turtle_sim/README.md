# Exp 3 – Turtlesim: ROS 2 Commands, Moving and Spawning Turtles

**Aim:**

1. Use turtlesim to explore ROS 2 nodes, topics, services and parameters from the terminal.
2. Write a publisher (`mov.py`) that drives a turtle and a service client (`spawn.py`) that creates a new turtle.
3. Start everything at once with a launch file.

| File | Executable | What it does |
| --- | --- | --- |
| `mov.py` | `mover` | Publishes `geometry_msgs/Twist` on `/turtle1/cmd_vel` every 0.1 s (linear x = 0.5, angular z = 0.4), so the turtle drives in a circle |
| `spawn.py` | `spawn` | Calls the `/spawn` service (`turtlesim/srv/Spawn`) to create `turtle2` at (5, 5) |
| `launch/turtle_sim.launch.py` |  | Starts turtlesim, spawns turtle2 and makes both turtles drive in circles |

---

## Part A – Turtlesim from the terminal

### A1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-turtlesim
sudo apt install '~nros-jazzy-rqt*'
```

What each command does:

| Command | What it does |
| --- | --- |
| `sudo apt update` | Refreshes the list of packages Ubuntu can install, so you get the latest versions |
| `sudo apt install ros-jazzy-turtlesim` | Installs turtlesim, a simple 2D simulator with a turtle that you control through ROS 2 topics and services |
| `sudo apt install '~nros-jazzy-rqt*'` | Installs every package whose name starts with `ros-jazzy-rqt`: the rqt GUI and all its plugins, including `rqt_graph` |

### A2. Run turtlesim and drive the turtle

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2 (use the arrow keys in this terminal)
ros2 run turtlesim turtle_teleop_key
```

What each command does:

| Command | What it does |
| --- | --- |
| `ros2 run turtlesim turtlesim_node` | `ros2 run <package> <executable>` starts one node. This opens the turtlesim window with `turtle1` in the middle |
| `ros2 run turtlesim turtle_teleop_key` | Starts a keyboard control node. The arrow keys send velocity commands to the turtle. Keep this terminal selected while pressing keys |

### A3. Nodes and topics

```bash
ros2 node list
ros2 topic list
ros2 topic info /turtle1/cmd_vel
ros2 topic echo /turtle1/cmd_vel
ros2 interface show geometry_msgs/msg/Twist
```

What each command does (run them while turtlesim and teleop are running):

| Command | What it does |
| --- | --- |
| `ros2 node list` | Lists the running nodes: `/turtlesim` and `/teleop_turtle` |
| `ros2 topic list` | Lists every active topic, e.g. `/turtle1/cmd_vel`, `/turtle1/pose`, `/turtle1/color_sensor` |
| `ros2 topic info /turtle1/cmd_vel` | Shows the topic's message type (`geometry_msgs/msg/Twist`) and how many publishers and subscribers it has |
| `ros2 topic echo /turtle1/cmd_vel` | Prints each velocity message as it is sent. Press the arrow keys in the teleop terminal to see messages appear |
| `ros2 interface show geometry_msgs/msg/Twist` | Shows the fields of a Twist message: `linear` (x, y, z) for forward speed and `angular` (x, y, z) for turning speed. Turtlesim uses only `linear.x` and `angular.z` |

Publish a velocity command from the terminal:

```bash
ros2 topic pub /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
```

How the command is built:

| Part | Meaning |
| --- | --- |
| `ros2 topic pub` | Publish a message on a topic from the terminal. It keeps sending at 1 message per second until you press `Ctrl+C`. Add `--once` to send just one |
| `/turtle1/cmd_vel` | The topic turtle1 listens to for velocity commands |
| `geometry_msgs/msg/Twist` | The message type of that topic |
| `linear: {x: 2.0, ...}` | Forward speed of 2.0 units per second |
| `angular: {..., z: 1.8}` | Turning speed of 1.8 radians per second, so the turtle drives in a circle |

### A4. rqt tools

```bash
rqt_graph
rqt
```

What each command does (keep turtlesim and teleop running):

| Command | What it does |
| --- | --- |
| `rqt_graph` | Opens a picture of the running system. Nodes are ovals, topics are boxes, and arrows show who publishes and who subscribes, e.g. `/teleop_turtle` → `/turtle1/cmd_vel` → `/turtlesim`. Click the refresh button after starting a new node |
| `rqt` | Opens the rqt window, which holds many GUI tools as plugins. Use the **Plugins** menu to open, for example, **Topics → Message Publisher** (send velocity commands with buttons) or **Services → Service Caller** (call `/spawn` from a form) |

### A5. Services

```bash
ros2 service list
ros2 service call /clear std_srvs/srv/Empty
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"
```

What each command does:

| Command | What it does |
| --- | --- |
| `ros2 service list` | Lists the services turtlesim offers, e.g. `/clear`, `/reset`, `/spawn`, `/kill`, `/turtle1/set_pen`, `/turtle1/teleport_absolute` |
| `ros2 service call /clear std_srvs/srv/Empty` | Calls the `/clear` service, which erases the lines the turtle has drawn. `Empty` means the request has no data |
| `ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"` | Calls `/spawn` to create a new turtle named `turtle2` at x = 2, y = 2, facing right (theta = 0 rad). The reply is the new turtle's name |

Drive the new turtle by remapping the teleop topic:

```bash
ros2 run turtlesim turtle_teleop_key --ros-args --remap turtle1/cmd_vel:=turtle2/cmd_vel
```

`--ros-args --remap turtle1/cmd_vel:=turtle2/cmd_vel` changes the topic name inside the teleop node only for this run. It now publishes on `turtle2/cmd_vel`, so the arrow keys move turtle2 instead of turtle1. The code is not changed.

### A6. Parameters

```bash
ros2 param list
ros2 param get /turtlesim background_g
ros2 param set /turtlesim background_r 150
```

What each command does:

| Command | What it does |
| --- | --- |
| `ros2 param list` | Lists every node's parameters. For `/turtlesim` these include `background_r`, `background_g` and `background_b`, the red, green and blue values (0–255) of the window's background |
| `ros2 param get /turtlesim background_g` | Prints the current value of one parameter, here the green part of the background |
| `ros2 param set /turtlesim background_r 150` | Changes a parameter while the node runs. The background turns redder straight away. The change is lost when turtlesim restarts |

---

## Part B – Program 1: Move the turtle (`mov.py`)

`mov.py` is a **publisher**. Every 0.1 s it sends a `Twist` message on `/turtle1/cmd_vel` with forward speed 0.5 and turning speed 0.4, so turtle1 drives in a circle.

| Part of the code | What it does |
| --- | --- |
| `create_publisher(Twist, '/turtle1/cmd_vel', 10)` | Makes a publisher on turtle1's velocity topic. `10` is the queue size |
| `create_timer(0.1, self.timer_callback)` | Calls `timer_callback` every 0.1 s |
| `msg.linear.x = 0.5` | Forward speed |
| `msg.angular.z = 0.4` | Turning speed. Forward + turning = a circle |
| `self.publisher_.publish(msg)` | Sends the message to the turtle |

### B1. Create the package

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 py_turtle --dependencies rclpy geometry_msgs turtlesim
```

### B2. Add the code

```bash
cd ~/ros2_ws/src/py_turtle
gedit py_turtle/mov.py        # paste mov.py
```

The package now looks like this:

```
py_turtle/
├── package.xml
├── py_turtle/
│   ├── __init__.py
│   └── mov.py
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

If they are missing, add them after the `<license>` line.

### B4. Edit `setup.py` (`entry_points`)

```python
entry_points={
    'console_scripts': [
        'mover = py_turtle.mov:main',
    ],
},
```

### B5. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_turtle
source install/setup.bash
```

### B6. Run

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2: turtle1 drives in a circle
ros2 run py_turtle mover
```

Expected output:

```
[INFO] [minimal_publisher]: Publishing: "geometry_msgs.msg.Vector3(x=0.5, y=0.0, z=0.0)"
```

Press `Ctrl+C` to stop the mover. Change `0.5` and `0.4` in the code, rebuild, and watch the circle get bigger or smaller.

---

## Part C – Program 2: Spawn a turtle (`spawn.py`)

`spawn.py` is a **service client**. It calls turtlesim's `/spawn` service once to create `turtle2` at (5, 5), prints the reply, and exits.

| Part of the code | What it does |
| --- | --- |
| `create_client(Spawn, 'spawn')` | Makes a client for the `/spawn` service of type `turtlesim/srv/Spawn` |
| `wait_for_service(timeout_sec=1.0)` | Waits until turtlesim is running and the service is ready |
| `request.x`, `request.y`, `request.theta`, `request.name` | The request: position (5, 5), facing angle 0 rad, and the new turtle's name |
| `call_async(request)` | Sends the request without blocking |
| `response_callback` | Runs when the reply arrives and prints the new turtle's name |

### C1. Add the code

Use the same `py_turtle` package from Part B.

```bash
cd ~/ros2_ws/src/py_turtle
gedit py_turtle/spawn.py      # paste spawn.py
```

### C2. Edit `setup.py` (`entry_points`)

Add the `spawn` line to the list:

```python
entry_points={
    'console_scripts': [
        'mover = py_turtle.mov:main',
        'spawn = py_turtle.spawn:main',
    ],
},
```

### C3. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_turtle
source install/setup.bash
```

### C4. Run

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2: turtle2 appears at (5, 5)
ros2 run py_turtle spawn
```

Expected output:

```
[INFO] [turtle_spawner]: Spawned turtle named: turtle2
```

### C5. Move turtle2 with Program 1

`mov.py` publishes on `/turtle1/cmd_vel`. Remap that topic to drive turtle2 instead, without changing the code:

```bash
ros2 run py_turtle mover --ros-args --remap /turtle1/cmd_vel:=/turtle2/cmd_vel
```

---

## Part D – Launch everything together

One launch file starts turtlesim, spawns turtle2 and runs Program 1 twice, once for each turtle.

### D1. Add the launch file

```bash
cd ~/ros2_ws/src/py_turtle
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

### D2. Edit `setup.py` (`data_files`)

Add the launch line so the launch file gets installed:

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/turtle_sim.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

Adding `<exec_depend>ros2launch</exec_depend>` to `package.xml` is optional, since the launch runs without it on a normal ROS 2 Jazzy install.

### D3. Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select py_turtle
source install/setup.bash
ros2 launch py_turtle turtle_sim.launch.py
```

The launch file starts four nodes:

| Node | From | Job |
| --- | --- | --- |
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
| --- | --- |
| `Spawn service not available, waiting...` | Start `turtlesim_node` first |
| `A turtle named [turtle2] already exists` | turtle2 was already spawned. Restart turtlesim, or change `request.name` in `spawn.py` |
| Turtle doesn't move | Check the topic name with `ros2 topic list`; it must be `/turtle1/cmd_vel` (or the remapped one) |
| `file 'turtle_sim.launch.py' was not found in the share directory` | Check the `data_files` line in `setup.py`, then rebuild |
| `No executable found` | Check the `entry_points` names in `setup.py`, then rebuild |
| `Package 'py_turtle' not found` | Run `source install/setup.bash` in that terminal |
