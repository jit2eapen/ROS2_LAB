# TF2: turtle2 follows turtle1

**Aim:** Use a TF2 broadcaster and listener so that `turtle2` follows `turtle1` in turtlesim.

| File | Node | What it does |
|---|---|---|
| `broadcaster.py` | `broad` | Subscribes to `/<turtle>/pose` and broadcasts the `world → <turtle>` transform |
| `listener.py` | `list` | Spawns `turtle2`, looks up the `turtle2 → turtle1` transform and sends `turtle2/cmd_vel` |
| `../topics/mov.py` | `mover` | Publishes on `/turtle1/cmd_vel` so turtle1 drives in a circle |
| `launch/tf2_demo.launch.py` | | Starts turtlesim, two broadcasters, the mover and the listener |

This uses the same Python package `fourth` as the `services/` and `topics/` folders.

## 1. Install

```bash
sudo apt install ros-jazzy-turtlesim ros-jazzy-tf2-ros-py ros-jazzy-tf2-tools
```

## 2. Copy the files

```bash
cd ~/ros2_ws/src/fourth
mkdir -p launch
```

- `broadcaster.py`, `listener.py` → `fourth/fourth/`
- `../topics/mov.py` → `fourth/fourth/` (skip this if you already copied it for `topics/`)
- `launch/tf2_demo.launch.py` → `fourth/launch/`

## 3. Add to `package.xml`

```xml
<depend>geometry_msgs</depend>
<depend>python3-numpy</depend>
<depend>tf2_ros_py</depend>
<depend>turtlesim</depend>
```

## 4. Edit `setup.py`

`data_files`:

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/tf2_demo.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

`entry_points`: add these lines to the existing list.

```python
'broad = fourth.broadcaster:main',
'list = fourth.listener:main',
'mover = fourth.mov:main',
```

## 5. Build and run

```bash
cd ~/ros2_ws
colcon build --packages-select fourth
source install/setup.bash
ros2 launch fourth tf2_demo.launch.py
```

## 6. Inspect the frames

```bash
ros2 run tf2_ros tf2_echo turtle2 turtle1
ros2 run tf2_tools view_frames      # writes frames_<date>.pdf
```
