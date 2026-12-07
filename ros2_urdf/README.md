# Exp 6 – URDF: Build a Robot Model and View It in RViz2

**Aim:**

1. Describe a simple robot in **URDF** (Unified Robot Description Format).
2. Publish it with `robot_state_publisher` and view it in RViz2.
3. Extend the model with a second link and a joint.

| File | What it is |
| --- | --- |
| `urdf/my_robot.urdf` | The robot model: one link, `base_link`, a blue cylinder 0.6 m tall with a 0.2 m radius |
| `launch/display.launch.py` | Starts `joint_state_publisher`, `robot_state_publisher` and RViz2 |
| `config/display.rviz` | Saved RViz2 settings: Fixed Frame `base_link`, RobotModel and TF displays |
| `setup.py` | The package's `setup.py`, which installs the launch, URDF and config files |

---

## What is URDF?

A **URDF** file is an XML description of a robot. It is built from two parts:

- **Links**: the rigid parts of the robot (body, wheel, arm). Each link has a shape, size and colour (`<visual>`), and can also have `<collision>` and `<inertial>` parts.
- **Joints**: how two links are connected (`fixed`, `revolute`, `continuous`, `prismatic`), and where the child link sits relative to its parent.

The nodes that bring the model to life:

| Node | Job |
| --- | --- |
| `robot_state_publisher` | Reads the URDF, publishes it on `/robot_description`, and publishes the TF frame of every link |
| `joint_state_publisher` | Publishes the angle of every movable joint on `/joint_states` (all 0 by default) |
| `rviz2` | Draws the robot from `/robot_description` and the TF frames |

---

## Part A – Install

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2
sudo apt install ros-jazzy-joint-state-publisher
sudo apt install ros-jazzy-robot-state-publisher
sudo apt install ros-jazzy-xacro
```

| Package | Why |
| --- | --- |
| `ros-jazzy-rviz2` | The 3D viewer |
| `ros-jazzy-joint-state-publisher` | Publishes joint angles |
| `ros-jazzy-robot-state-publisher` | Publishes the robot model and its TF frames |
| `ros-jazzy-xacro` | Macros for URDF files (`.urdf.xacro`), used in later experiments |

---

## Part B – The robot model (`my_robot.urdf`)

```xml
<?xml version="1.0"?>
<robot name="myfirst">

  <link name="base_link">
    <visual>
      <geometry>
        <cylinder length="0.6" radius="0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0.1 0.1 0.8 1.0"/>
      </material>
    </visual>
  </link>

</robot>
```

| Part of the file | What it does |
| --- | --- |
| `<robot name="myfirst">` | The robot's name. Everything else goes inside this tag |
| `<link name="base_link">` | One rigid part, named `base_link`. This name becomes a TF frame |
| `<visual>` | What the link looks like in RViz2 |
| `<cylinder length="0.6" radius="0.2"/>` | The shape and its size in metres. Other shapes: `<box size="x y z"/>`, `<sphere radius="r"/>` |
| `<material name="blue">` with `<color rgba="0.1 0.1 0.8 1.0"/>` | Colour as red, green, blue, alpha (opacity), each from 0 to 1 |

---

## Part C – Create the package and view the robot

### C1. Create the package

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 my_robot_description
cd my_robot_description
mkdir urdf launch config
```

### C2. Add the files

```bash
gedit urdf/my_robot.urdf            # paste the URDF
gedit launch/display.launch.py      # paste the launch code
gedit config/display.rviz           # paste the RViz2 config
gedit setup.py                      # replace everything with setup.py from this folder
```

The package now looks like this:

```
my_robot_description/
├── config/
│   └── display.rviz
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

### C3. Check `setup.py` (`data_files`)

The `setup.py` in this folder already installs all three kinds of file. These are the lines that matter:

```python
data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/display.launch.py']),
    ('share/' + package_name + '/urdf', ['urdf/my_robot.urdf']),
    ('share/' + package_name + '/config', ['config/display.rviz']),
],
```

There are no `entry_points`, because this package has no Python program of its own. It only holds files.

### C4. Edit `package.xml`

Add these after the `<license>` line:

```xml
<depend>rviz2</depend>
<depend>joint_state_publisher</depend>
<depend>robot_state_publisher</depend>
```

### C5. Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot_description
source install/setup.bash
ros2 launch my_robot_description display.launch.py
```

RViz2 opens with the blue cylinder and the `base_link` axes in the middle of the grid. Press `Ctrl+C` once to close everything.

**If RViz2 opens empty**, set it up by hand:

1. In **Global Options**, set **Fixed Frame** to `base_link`.
2. Click **Add** → **RobotModel** → **OK**, then set **Description Topic** to `/robot_description`.
3. Click **Add** → **TF** → **OK** to see the frame axes.
4. **File → Save Config As** over `config/display.rviz`, then rebuild, so it opens this way next time.

### C6. Inspect it (new terminal)

```bash
source /opt/ros/jazzy/setup.bash
ros2 node list                                   # /robot_state_publisher, /joint_state_publisher, /rviz2
ros2 topic echo /robot_description --once        # the URDF text
ros2 run tf2_tools view_frames                   # frames_<date>.pdf
```

---

## Part D – Try changes

Edit `urdf/my_robot.urdf`, rebuild (C5), and launch again.

| Change | Code | Result |
| --- | --- | --- |
| Shape | `<box size="0.6 0.4 0.2"/>` instead of the cylinder | A box 0.6 × 0.4 × 0.2 m |
| Shape | `<sphere radius="0.3"/>` | A ball |
| Colour | `<color rgba="0.8 0.1 0.1 1.0"/>` | Red |
| See-through | `<color rgba="0.1 0.1 0.8 0.5"/>` | Half transparent |

### D1. Add a second link and a joint

Paste this inside `<robot>`, after `base_link`, to put a red box on top of the cylinder:

```xml
  <link name="top_link">
    <visual>
      <geometry>
        <box size="0.3 0.3 0.1"/>
      </geometry>
      <material name="red">
        <color rgba="0.8 0.1 0.1 1.0"/>
      </material>
    </visual>
  </link>

  <joint name="base_to_top" type="fixed">
    <parent link="base_link"/>
    <child link="top_link"/>
    <origin xyz="0 0 0.35" rpy="0 0 0"/>
  </joint>
```

| Part | What it does |
| --- | --- |
| `<joint type="fixed">` | The two links are locked together |
| `<parent>` / `<child>` | `top_link` is attached to `base_link` |
| `<origin xyz="0 0 0.35">` | `top_link` sits 0.35 m above the centre of `base_link`: half the cylinder (0.3 m) plus half the box (0.05 m) |
| `rpy="0 0 0"` | Roll, pitch, yaw rotation in radians. None here |

In RViz2 you now see two frames in the TF display, `base_link` and `top_link`.

**Make it move:** change `type="fixed"` to `type="continuous"` and add `<axis xyz="0 0 1"/>` inside the joint, so the box can spin around z. Then install `ros-jazzy-joint-state-publisher-gui`, and in the launch file change `package` and `executable` of the first node to `joint_state_publisher_gui`. A window with a slider opens. Drag it to rotate the box.

---

## Common errors

| Problem | Fix |
| --- | --- |
| RViz2 shows no robot | Fixed Frame must be `base_link`, and the RobotModel display's Description Topic must be `/robot_description` |
| `No transform from [top_link] to [base_link]` | `robot_state_publisher` isn't running, or the joint's `parent`/`child` names don't match the link names |
| `Error parsing URDF` or `robot_state_publisher` exits | The XML has a mistake. Check every tag is closed. Run `check_urdf urdf/my_robot.urdf` (`sudo apt install liburdfdom-tools`) |
| A movable joint shows a warning and its link is missing | `joint_state_publisher` must be running to publish the joint's angle |
| `file 'display.launch.py' was not found in the share directory` | Check the `data_files` lines in `setup.py`, then rebuild |
| Changes to the URDF don't show | Rebuild with `colcon build` and launch again. The installed copy is what gets loaded |
| `Package 'my_robot_description' not found` | Run `source install/setup.bash` in that terminal |
