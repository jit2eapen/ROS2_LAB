# Exp 7 – URDF: A Four-Wheel Car Robot in RViz2

**Aim:**

1. Build a robot model from several links connected by joints.
2. Give each link its visual, collision and inertial properties.
3. View the robot in RViz2, and turn its wheels with `joint_state_publisher_gui`.

| File | What it is |
| --- | --- |
| `urdf/my_robot.urdf` | The car robot (`car_robot`): a chassis plate with four wheels |
| `launch/display.launch.py` | Starts `joint_state_publisher` and `robot_state_publisher` |
| `setup.py` | The package's `setup.py`, which installs the launch and URDF files |

This uses the same package as Exp 6, `my_robot_description`. Only the URDF changes: the one-cylinder model becomes the car.

---

## The robot

```
base_link                      (empty reference link)
└── chassis-link               fixed, 0.03 m up
    ├── front-right-wheel-link continuous, x = +0.06, y = +0.065
    ├── front-left-wheel-link  continuous, x = +0.06, y = -0.065
    ├── rear-right-wheel-link  continuous, x = -0.06, y = +0.065
    └── rear-left-wheel-link   continuous, x = -0.06, y = -0.065
```

### Links

| Link | Shape | Size | Mass | Colour |
| --- | --- | --- | --- | --- |
| `base_link` | none | – | – | – |
| `chassis-link` | box | 0.2 × 0.12 × 0.01 m | 0.4 kg | purple (`0.3 0 0.4`) |
| each wheel | cylinder | radius 0.03 m, width 0.01 m | 0.2 kg | blue (`0 0.4 0.5`) |

### Joints

| Joint | Type | Parent → child | Position (xyz) | Axis |
| --- | --- | --- | --- | --- |
| `joint-base-chassis` | fixed | `base_link` → `chassis-link` | `0 0 0.03` | – |
| `joint-chassis-front-right-wheel` | continuous | `chassis-link` → `front-right-wheel-link` | `0.06 0.065 0` | `0 1 0` |
| `joint-chassis-front-left-wheel` | continuous | `chassis-link` → `front-left-wheel-link` | `0.06 -0.065 0` | `0 1 0` |
| `joint-chassis-rear-right-wheel` | continuous | `chassis-link` → `rear-right-wheel-link` | `-0.06 0.065 0` | `0 1 0` |
| `joint-chassis-rear-left-wheel` | continuous | `chassis-link` → `rear-left-wheel-link` | `-0.06 -0.065 0` | `0 1 0` |

The chassis sits 0.03 m above `base_link`, the same as the wheel radius, so the wheels just touch the ground.

---

## How the URDF is written

| Part | What it does |
| --- | --- |
| `<material name="blue">` at the top | Defines a colour once. The wheels use it with `<material name="blue"/>` |
| `<link name="base_link"/>` | An empty link with no shape. It marks the robot's reference point on the ground. Tools like the navigation stack expect a link called `base_link` |
| `<visual>` | What the link looks like in RViz2 |
| `<collision>` | The shape used for contact in a simulator such as Gazebo. Here it is the same as the visual |
| `<inertial>` | Mass (kg) and inertia (kg·m²). RViz2 ignores it, but Gazebo needs it to simulate physics |
| `<origin rpy="1.57079 0 0">` in a wheel | A URDF cylinder stands upright along z. Rotating it 90° (1.57 rad) about x lays it on its side, so it can roll |
| `type="fixed"` | The chassis is bolted to `base_link` |
| `type="continuous"` | The wheel can spin forever, with no limits |
| `<axis xyz="0 1 0"/>` | The wheel spins about the y-axis, the axle |

**Where the inertia values come from:**

| Part | Formula | Values in the URDF |
| --- | --- | --- |
| Chassis (box, m = 0.4 kg, sides x = 0.2, y = 0.12, z = 0.01 m) | ixx = m/12 × (y² + z²), iyy = m/12 × (x² + z²), izz = m/12 × (x² + y²) | `ixx = 0.00048333`, `iyy = 0.0013367`, `izz = 0.0018133` |
| Wheel (cylinder, m = 0.2 kg, r = 0.03 m, h = 0.01 m) | ixx = iyy = m/12 × (3r² + h²), izz = m × r² / 2 | `ixx = iyy = 0.00004667`, `izz = 0.00009` |

---

## Part A – Install

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2 \
                 ros-jazzy-robot-state-publisher \
                 ros-jazzy-joint-state-publisher \
                 ros-jazzy-joint-state-publisher-gui \
                 liburdfdom-tools
```

| Package | Why |
| --- | --- |
| `ros-jazzy-rviz2` | The 3D viewer |
| `ros-jazzy-robot-state-publisher` | Publishes the robot model and the TF frame of every link |
| `ros-jazzy-joint-state-publisher` | Publishes the wheel angles (0 by default) |
| `ros-jazzy-joint-state-publisher-gui` | A window with a slider for each wheel (Part D) |
| `liburdfdom-tools` | `check_urdf`, which checks a URDF file for mistakes |

---

## Part B – Set up the package

### B1. Create it (skip if you did Exp 6)

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 my_robot_description
cd my_robot_description
mkdir urdf launch
```

### B2. Add the files

```bash
cd ~/ros2_ws/src/my_robot_description
gedit urdf/my_robot.urdf            # replace everything with the car URDF
gedit launch/display.launch.py      # paste the launch code
```

The package now looks like this:

```
my_robot_description/
├── launch/
│   └── display.launch.py
├── my_robot_description/
│   └── __init__.py
├── package.xml
├── resource/my_robot_description
├── setup.cfg
├── setup.py
└── urdf/
    └── my_robot.urdf
```

### B3. Check the URDF

```bash
check_urdf urdf/my_robot.urdf
```

It should print `Successfully Parsed XML` and the link tree:

```
robot name is: car_robot
---------- Successfully Parsed XML ---------------
root Link: base_link has 1 child(ren)
    child(1):  chassis-link
        child(1):  front-right-wheel-link
        child(2):  front-left-wheel-link
        child(3):  rear-right-wheel-link
        child(4):  rear-left-wheel-link
```

### B4. Edit `package.xml`

Add these after the `<license>` line:

```xml
<depend>tf2_ros_py</depend>
<depend>turtlesim</depend>
<depend>rviz2</depend>
<depend>joint_state_publisher</depend>
<depend>robot_state_publisher</depend>
```

### B5. Edit `setup.py` (`data_files`)

```python
data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/display.launch.py']),
    ('share/' + package_name + '/urdf', ['urdf/my_robot.urdf']),
],
```

`entry_points` stays empty (`entry_points={}`). This package has no Python program of its own, only the URDF and launch files.

---

## Part C – Launch and view the robot

### C1. Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot_description
source install/setup.bash
ros2 launch my_robot_description display.launch.py
```

### C2. Open RViz2 (new terminal)

```bash
source /opt/ros/jazzy/setup.bash
rviz2
```

In RViz2:

1. In **Global Options**, set **Fixed Frame** to `base_link`.
2. Click **Add** → **RobotModel** → **OK**, then set **Description Topic** to `/robot_description`.
3. Click **Add** → **TF** → **OK** to see the axes of all six frames.

The purple chassis with four blue wheels appears. The robot is small (20 cm long), so zoom in with the mouse wheel.

To skip these steps next time, use **File → Save Config As** and save it, for example as `~/car.rviz`. Then open RViz2 with `rviz2 -d ~/car.rviz`.

### C3. Inspect it (new terminal)

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic echo /joint_states
ros2 run tf2_ros tf2_echo base_link front-left-wheel-link
ros2 run tf2_tools view_frames
rqt_graph
```

| Command | What you see |
| --- | --- |
| `ros2 topic echo /joint_states` | The `name` and `position` (radians, all 0) of the four wheel joints |
| `tf2_echo base_link front-left-wheel-link` | Where that wheel is: translation `[0.060, -0.065, 0.030]` |
| `view_frames` | Saves `frames_<date>.pdf`, a drawing of the frame tree, the same as the robot diagram above |
| `rqt_graph` | `joint_state_publisher` → `/joint_states` → `robot_state_publisher` → `/tf` → `rviz2` |

---

## Part D – Turn the wheels with sliders

`joint_state_publisher` keeps every wheel at 0. To turn them by hand, use the GUI version.

In `launch/display.launch.py`, change the first node to:

```python
Node(
    package='joint_state_publisher_gui',
    executable='joint_state_publisher_gui',
    name='joint_state_publisher_gui'
),
```

Rebuild and launch again (C1), then open RViz2 (C2). A **Joint State Publisher** window opens with one slider per wheel. Drag a slider and watch that wheel turn in RViz2. **Randomize** sets every wheel to a random angle, and **Center** sets them all back to 0.

---

## Common errors

| Problem | Fix |
| --- | --- |
| `Error parsing URDF` or `check_urdf` fails | The XML has a mistake. The first line must be exactly `<?xml version='1.0'?>`, and every tag must be closed |
| Wheels missing, with a TF warning in RViz2 | No angles for the continuous joints. `joint_state_publisher` (or the GUI version) must be running |
| `package 'joint_state_publisher_gui' not found` | Run `sudo apt install ros-jazzy-joint-state-publisher-gui` |
| RViz2 shows no robot | Fixed Frame must be `base_link`, and the RobotModel display's Description Topic must be `/robot_description` |
| Wheels stand upright like coins on their edge | The wheel's `<origin rpy="1.57079 0 0">` is missing from `<visual>` |
| `file 'display.launch.py' was not found in the share directory` | Check the `data_files` lines in `setup.py`, then rebuild |
| RViz2 still shows the old cylinder from Exp 6 | Rebuild with `colcon build` and launch again. The installed copy is what gets loaded |
