# Exp 5 – RViz2: Display Markers (Basic Shapes)

**Aim:**

1. Write a node that publishes a `visualization_msgs/Marker` (a 3D shape).
2. Display the marker in RViz2, and change its shape, colour, size and position.
3. Start the node and RViz2 together with a launch file.

| File | Executable | What it does |
| --- | --- | --- |
| `basic_shapes.py` | `basic_shapes` | Publishes a green 1 m cube on `/visualization_marker` every 1 s, in the `map` frame |
| `launch/markers.launch.py` |  | Starts `basic_shapes` and opens RViz2 already set up to show the marker |
| `config/markers.rviz` |  | Saved RViz2 settings: Fixed Frame `map`, a Grid, and a Marker display on `/visualization_marker` |

---

## What is RViz2?

**RViz2** is the 3D viewer of ROS 2. It doesn't simulate anything. It only **draws data** that nodes publish: robot models, sensor data, TF frames and **markers**.

A **marker** is a simple shape (cube, sphere, arrow, cylinder, line, text, …) that a node publishes to show something in RViz2, for example a goal point, an obstacle or a planned path.

---

## Part A – Install

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2 \
                 ros-jazzy-rclpy \
                 ros-jazzy-visualization-msgs \
                 ros-jazzy-geometry-msgs \
                 ros-jazzy-interactive-markers
```

| Package | Why |
| --- | --- |
| `ros-jazzy-rviz2` | The 3D viewer |
| `ros-jazzy-rclpy` | The ROS 2 Python library |
| `ros-jazzy-visualization-msgs` | The `Marker` message type |
| `ros-jazzy-geometry-msgs` | Position and orientation types used inside a marker |
| `ros-jazzy-interactive-markers` | Markers you can drag with the mouse (for later experiments) |

---

## Part B – Program: Publish a marker (`basic_shapes.py`)

| Part of the code | What it does |
| --- | --- |
| `create_publisher(Marker, 'visualization_marker', 10)` | Makes a publisher on `/visualization_marker`, the topic RViz2's Marker display listens to |
| `create_timer(1.0, self.timer_callback)` | Publishes the marker every 1 s |
| `marker.header.frame_id = "map"` | The frame the marker is drawn in. RViz2's Fixed Frame must be `map` too |
| `marker.ns = "basic_shapes"`, `marker.id = 0` | Namespace and ID together name the marker. Publishing again with the same pair updates it instead of adding a new one |
| `marker.type = self.shape_type` | The shape: `Marker.CUBE`, `SPHERE`, `ARROW` or `CYLINDER` |
| `marker.action = Marker.ADD` | Add the marker, or update it if it already exists |
| `marker.pose.orientation.w = 1.0` | No rotation. A quaternion must not be all zeros |
| `marker.scale.x/y/z = 1.0` | Size in metres along x, y and z |
| `marker.color.a = 1.0`, `marker.color.g = 1.0` | Colour as r, g, b from 0.0 to 1.0. `a` is opacity; with `a = 0` the marker is invisible |

### B1. Create the package

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 py_markers --dependencies rclpy visualization_msgs geometry_msgs
```

### B2. Add the code

```bash
cd ~/ros2_ws/src/py_markers
gedit py_markers/basic_shapes.py      # paste basic_shapes.py
```

### B3. Edit `package.xml`

`--dependencies` adds most of these. Make sure they are there, after the `<license>` line:

```xml
<depend>visualization_msgs</depend>
<depend>geometry_msgs</depend>
<depend>interactive_markers</depend>
```

### B4. Edit `setup.py` (`entry_points`)

```python
entry_points={
    'console_scripts': [
        'basic_shapes = py_markers.basic_shapes:main',
    ],
},
```

### B5. Build

```bash
cd ~/ros2_ws
colcon build --packages-select py_markers
source install/setup.bash
```

### B6. Run and view in RViz2

```bash
# Terminal 1
ros2 run py_markers basic_shapes

# Terminal 2
rviz2
```

Expected output in Terminal 1, once a second:

```
[INFO] [basic_shapes]: Publishing a marker
```

In RViz2:

1. In **Global Options**, set **Fixed Frame** to `map`. Type it in if it isn't in the list.
2. Click **Add** (bottom left) → **By display type** → **Marker** → **OK**.
3. In the new Marker display, set **Topic** to `/visualization_marker`.

A green cube appears in the middle of the grid.

---

## Part C – Try changes

Change one thing at a time in `basic_shapes.py`, rebuild (B5), and run again.

| Change | Code | Result |
| --- | --- | --- |
| Shape | `self.shape_type = Marker.SPHERE` (or `ARROW`, `CYLINDER`) | A different shape |
| Colour | `marker.color.r = 1.0` and `marker.color.g = 0.0` | A red marker |
| See-through | `marker.color.a = 0.5` | Half transparent |
| Size | `marker.scale.x = 2.0` | Twice as long along x |
| Position | `marker.pose.position.x = 2.0` | Moves 2 m along the red x-axis |
| A second marker | Publish another `Marker` with `marker.id = 1` and a different position | Both markers show together |

---

## Part D – Launch the node and RViz2 together

The launch file starts `basic_shapes` and opens RViz2 with the settings saved in `config/markers.rviz`, so you don't have to set the Fixed Frame or add the Marker display by hand.

### D1. Add the launch file and RViz2 config

```bash
cd ~/ros2_ws/src/py_markers
mkdir launch config
gedit launch/markers.launch.py      # paste the launch code
gedit config/markers.rviz           # paste the RViz2 config
```

The package now looks like this:

```
py_markers/
├── config/
│   └── markers.rviz
├── launch/
│   └── markers.launch.py
├── package.xml
├── py_markers/
│   ├── __init__.py
│   └── basic_shapes.py
├── resource/py_markers
├── setup.cfg
└── setup.py
```

### D2. Edit `setup.py` (`data_files`)

Install both the launch file and the RViz2 config:

```python
data_files=[
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/markers.launch.py']),
    ('share/' + package_name + '/config', ['config/markers.rviz']),
],
```

Adding `<exec_depend>ros2launch</exec_depend>` and `<exec_depend>rviz2</exec_depend>` to `package.xml` is optional. The launch runs without them on a normal ROS 2 Jazzy install.

### D3. Build and launch

```bash
cd ~/ros2_ws
colcon build --packages-select py_markers
source install/setup.bash
ros2 launch py_markers markers.launch.py
```

RViz2 opens with the green cube already showing. Press `Ctrl+C` once to close both.

**Make your own config:** set up RViz2 the way you like, then use **File → Save Config As** and save it over `config/markers.rviz`. Rebuild, and the launch file will open RViz2 with your settings.

---

## Common errors

| Problem | Fix |
| --- | --- |
| RViz2 shows nothing | Fixed Frame must be `map`, the Marker display's Topic must be `/visualization_marker`, and `basic_shapes` must be running |
| Global Status shows a warning about frame `map` | You can ignore it while the marker shows. Nothing publishes TF for `map`, but a marker drawn in `map` needs no TF when the Fixed Frame is also `map` |
| Marker is invisible | `marker.color.a` is 0. Set it to 1.0 |
| Warning about an uninitialized or invalid quaternion | Set `marker.pose.orientation.w = 1.0` |
| `file 'markers.launch.py' was not found in the share directory` | Check the `data_files` lines in `setup.py`, then rebuild |
| RViz2 opens empty from the launch file | `config/markers.rviz` isn't installed. Check the `config` line in `data_files`, then rebuild |
| `Package 'py_markers' not found` | Run `source install/setup.bash` in that terminal |
