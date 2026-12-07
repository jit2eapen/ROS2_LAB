# URDF robot model in RViz2

**Aim:** Make a robot description package with a simple URDF and view it in RViz2 through `robot_state_publisher`.

| File | Copy to |
|---|---|
| `setup.py` | `my_robot_description/setup.py` (replaces the generated one) |
| `urdf/my_robot.urdf` | `my_robot_description/urdf/` |
| `launch/display.launch.py` | `my_robot_description/launch/` |

## 1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2
sudo apt install ros-jazzy-joint-state-publisher
sudo apt install ros-jazzy-robot-state-publisher
sudo apt install ros-jazzy-xacro
```

## 2. Create the package

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python my_robot_description
cd my_robot_description
mkdir urdf launch
```

Copy the three files from the table above.

## 3. Add to `package.xml`

```xml
<depend>rviz2</depend>
<depend>joint_state_publisher</depend>
<depend>robot_state_publisher</depend>
```

## 4. Build and run

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot_description
source install/setup.bash

# Terminal 1
ros2 launch my_robot_description display.launch.py

# Terminal 2
rviz2
```

In RViz2:

1. Set **Fixed Frame** to `base_link`.
2. Click **Add → RobotModel** and set **Description Topic** to `/robot_description`.

The robot appears as a blue cylinder, 0.6 m tall with a 0.2 m radius.
