# RViz2 markers: basic shapes

**Aim:** Publish a `visualization_msgs/Marker` from a Python node and display it in RViz2.

## 1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2 \
                 ros-jazzy-rclpy \
                 ros-jazzy-visualization-msgs \
                 ros-jazzy-geometry-msgs \
                 ros-jazzy-interactive-markers
```

## 2. Create the package

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python my_marker_pkg --dependencies rclpy
```

Copy `basic_shapes.py` into `my_marker_pkg/my_marker_pkg/`.

## 3. Add to `package.xml`

```xml
<depend>visualization_msgs</depend>
<depend>geometry_msgs</depend>
<depend>interactive_markers</depend>
```

## 4. Edit `setup.py`

```python
data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
],
```

```python
entry_points={
    'console_scripts': [
        'basic_shapes = my_marker_pkg.basic_shapes:main',
    ],
},
```

## 5. Build and run

```bash
cd ~/ros2_ws
colcon build --packages-select my_marker_pkg
source install/setup.bash

# Terminal 1
ros2 run my_marker_pkg basic_shapes

# Terminal 2
rviz2
```

In RViz2:

1. Set **Fixed Frame** to `map`.
2. Click **Add → Marker** and set its topic to `/visualization_marker`.

To change the shape, edit `self.shape_type` in `basic_shapes.py` (`CUBE`, `SPHERE`, `ARROW` or `CYLINDER`).
