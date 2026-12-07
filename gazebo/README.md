# Gazebo Harmonic: custom world and robot sensors

**Aim:** Build a custom SDF world in Gazebo Harmonic, spawn a robot with lidar, camera and IMU sensors, bridge the sensor data to ROS 2 Jazzy topics, and view it in RViz2.

---

## Step 1 — Install Required Packages

```bash
sudo apt update
sudo apt install \
  ros-jazzy-ros-gz \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-xacro \
  ros-jazzy-joint-state-publisher-gui
```

---

## Step 2 — Launch Gazebo and Create the World

Launch Gazebo Harmonic editor:

```bash
gz sim
```

Or launch through ROS2 with an empty world:

```bash
ros2 launch ros_gz_sim gz_sim.launch.py gz_args:=empty.sdf
```

To reopen a saved world file:

```bash
gz sim ~/ros2_ws/src/my_robot/worlds/custom_world.sdf
```

---

## Step 3 — Custom World File

**File:** `my_robot/worlds/custom_world.sdf`

The complete world used in the lab (a 5 m × 5 m walled room with one obstacle box) is in [`worlds/custom_world.sdf`](worlds/custom_world.sdf). The snippets below explain each part.

### 3.1 SDF header and world opening tag

```xml
<?xml version="1.0" ?>
<sdf version="1.8">
  <world name="custom_world">
```

### 3.2 Physics settings

```xml
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
```

### 3.3 Required system plugins

```xml
    <plugin filename="gz-sim-physics-system"
            name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system"
            name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system"
            name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system"
            name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
```

### 3.4 Lighting

```xml
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
    </light>
```

### 3.5 Ground plane

```xml
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal></plane></geometry>
        </collision>
        <visual name="visual">
          <geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry>
          <material>
            <ambient>0.8 0.8 0.8 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
```

### 3.6 Example wall obstacle

```xml
    <model name="wall_1">
      <static>true</static>
      <pose>2 0 0.5 0 0 0</pose>
      <link name="link">
        <collision name="collision">
          <geometry><box><size>0.2 4 1</size></box></geometry>
        </collision>
        <visual name="visual">
          <geometry><box><size>0.2 4 1</size></box></geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
            <diffuse>0.5 0.5 0.5 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

  </world>
</sdf>
```

---

## Step 4 — Robot URDF with Sensor Links

**File:** `my_robot/urdf/my_robot.urdf.xacro`

### 4.1 XML header and robot tag

```xml
<?xml version="1.0"?>
<robot name="my_robot" xmlns:xacro="http://www.ros.org/wiki/xacro">
```

### 4.2 Base link

```xml
  <link name="base_link">
    <visual>
      <geometry><box size="0.3 0.2 0.1"/></geometry>
      <material name="blue">
        <color rgba="0 0 0.8 1"/>
      </material>
    </visual>
    <collision>
      <geometry><box size="0.3 0.2 0.1"/></geometry>
    </collision>
    <inertial>
      <mass value="1.0"/>
      <inertia ixx="0.01" ixy="0" ixz="0"
               iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>
  </link>
```

### 4.3 Laser link

```xml
  <link name="laser_link">
    <visual>
      <geometry><cylinder radius="0.03" length="0.04"/></geometry>
      <material name="black"><color rgba="0 0 0 1"/></material>
    </visual>
    <collision>
      <geometry><cylinder radius="0.03" length="0.04"/></geometry>
    </collision>
    <inertial>
      <mass value="0.1"/>
      <inertia ixx="0.001" ixy="0" ixz="0"
               iyy="0.001" iyz="0" izz="0.001"/>
    </inertial>
  </link>
```

### 4.4 Laser joint

```xml
  <joint name="laser_joint" type="fixed">
    <parent link="base_link"/>
    <child link="laser_link"/>
    <origin xyz="0.1 0 0.1" rpy="0 0 0"/>
  </joint>
```

### 4.5 Camera link

```xml
  <link name="camera_link">
    <visual>
      <geometry><box size="0.02 0.04 0.02"/></geometry>
      <material name="red"><color rgba="0.8 0 0 1"/></material>
    </visual>
    <collision>
      <geometry><box size="0.02 0.04 0.02"/></geometry>
    </collision>
    <inertial>
      <mass value="0.05"/>
      <inertia ixx="0.0001" ixy="0" ixz="0"
               iyy="0.0001" iyz="0" izz="0.0001"/>
    </inertial>
  </link>
```

### 4.6 Camera joint

```xml
  <joint name="camera_joint" type="fixed">
    <parent link="base_link"/>
    <child link="camera_link"/>
    <origin xyz="0.15 0 0.05" rpy="0 0 0"/>
  </joint>
```

### 4.7 IMU link

```xml
  <link name="imu_link">
    <visual>
      <geometry><box size="0.01 0.01 0.01"/></geometry>
    </visual>
    <inertial>
      <mass value="0.01"/>
      <inertia ixx="0.00001" ixy="0" ixz="0"
               iyy="0.00001" iyz="0" izz="0.00001"/>
    </inertial>
  </link>
```

### 4.8 IMU joint

```xml
  <joint name="imu_joint" type="fixed">
    <parent link="base_link"/>
    <child link="imu_link"/>
    <origin xyz="0 0 0" rpy="0 0 0"/>
  </joint>
```

### 4.9 Gazebo — Lidar sensor plugin

```xml
  <gazebo reference="laser_link">
    <sensor name="lidar" type="gpu_lidar">
      <topic>/scan</topic>
      <update_rate>10</update_rate>
      <ray>
        <scan>
          <horizontal>
            <samples>360</samples>
            <resolution>1</resolution>
            <min_angle>-3.14159</min_angle>
            <max_angle>3.14159</max_angle>
          </horizontal>
        </scan>
        <range>
          <min>0.12</min>
          <max>3.5</max>
          <resolution>0.01</resolution>
        </range>
      </ray>
      <gz_frame_id>laser_link</gz_frame_id>
    </sensor>
  </gazebo>
```

### 4.10 Gazebo — Camera sensor plugin

```xml
  <gazebo reference="camera_link">
    <sensor name="camera" type="camera">
      <topic>/camera/image_raw</topic>
      <update_rate>30</update_rate>
      <camera>
        <horizontal_fov>1.047</horizontal_fov>
        <image>
          <width>640</width>
          <height>480</height>
          <format>R8G8B8</format>
        </image>
        <clip>
          <near>0.1</near>
          <far>100</far>
        </clip>
      </camera>
      <gz_frame_id>camera_link</gz_frame_id>
    </sensor>
  </gazebo>
```

### 4.11 Gazebo — IMU sensor plugin

```xml
  <gazebo reference="imu_link">
    <sensor name="imu" type="imu">
      <topic>/imu</topic>
      <update_rate>100</update_rate>
      <imu>
        <angular_velocity>
          <x><noise type="gaussian"><mean>0</mean><stddev>0.009</stddev></noise></x>
          <y><noise type="gaussian"><mean>0</mean><stddev>0.009</stddev></noise></y>
          <z><noise type="gaussian"><mean>0</mean><stddev>0.009</stddev></noise></z>
        </angular_velocity>
        <linear_acceleration>
          <x><noise type="gaussian"><mean>0</mean><stddev>0.021</stddev></noise></x>
          <y><noise type="gaussian"><mean>0</mean><stddev>0.021</stddev></noise></y>
          <z><noise type="gaussian"><mean>0</mean><stddev>0.021</stddev></noise></z>
        </linear_acceleration>
      </imu>
      <gz_frame_id>imu_link</gz_frame_id>
    </sensor>
  </gazebo>

</robot>
```

---

## Step 5 — Launch File

**File:** `my_robot/launch/my_robot_gazebo.launch.py`

### 5.1 Imports

```python
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os
```

### 5.2 Function definition and package path

```python
def generate_launch_description():

    pkg = get_package_share_directory('my_robot')
```

### 5.3 Gazebo Harmonic launch action

```python
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': os.path.join(pkg, 'worlds', 'custom_world.sdf')
        }.items()
    )
```

### 5.4 Robot state publisher node

```python
    robot_description = open(
        os.path.join(pkg, 'urdf', 'my_robot.urdf.xacro')
    ).read()

    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}]
    )
```

### 5.5 Spawn robot into Gazebo

```python
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'my_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.1'
        ],
        output='screen'
    )
```

### 5.6 Topic bridge — Gazebo → ROS2

```python
    # Format: /topic@ROS2_msg_type@gz_msg_type
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
            '/camera/image_raw@sensor_msgs/msg/Image@gz.msgs.Image',
            '/imu@sensor_msgs/msg/Imu@gz.msgs.IMU',
            '/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock',
        ]
    )
```

### 5.7 Return LaunchDescription

```python
    return LaunchDescription([gz_sim, rsp, spawn, bridge])
```

---

## Step 6 — `package.xml`

```xml
<?xml version="1.0"?>
<package format="3">
  <name>my_robot</name>
  <version>0.0.1</version>
  <description>Mobile robot with sensors — ROS2 Jazzy + Gazebo Harmonic</description>
  <maintainer email="you@example.com">Your Name</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>

  <depend>ros_gz_sim</depend>
  <depend>ros_gz_bridge</depend>
  <depend>robot_state_publisher</depend>
  <depend>xacro</depend>
  <depend>sensor_msgs</depend>
  <depend>rosgraph_msgs</depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

---

## Step 7 — `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.8)
project(my_robot)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch urdf worlds models
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
```

---

## Step 8 — Build and Launch

### Build the package

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot
```

### Source the workspace

```bash
source install/setup.bash
```

### Run the launch file

```bash
ros2 launch my_robot my_robot_gazebo.launch.py
```

---

## Step 9 — Verify Sensor Topics

### List all active topics

```bash
ros2 topic list
```

Expected output:

```
/camera/image_raw
/clock
/imu
/robot_description
/scan
/tf
/tf_static
```

### Echo lidar data

```bash
ros2 topic echo /scan
```

### Echo camera data

```bash
ros2 topic echo /camera/image_raw
```

### Echo IMU data

```bash
ros2 topic echo /imu
```

### Check publishing rates

```bash
ros2 topic hz /scan
ros2 topic hz /camera/image_raw
ros2 topic hz /imu
```

### Visualise in RViz2

```bash
ros2 run rviz2 rviz2
```

In RViz2:
1. Set **Fixed Frame** → `base_link`
2. Add `LaserScan` display → topic `/scan`
3. Add `Image` display → topic `/camera/image_raw`
4. Add `Imu` display → topic `/imu`

---

## Common Errors and Fixes

| Error | Cause | Fix |
|---|---|---|
| `No executable found: gazebo` | Classic Gazebo not in Jazzy | Use `gz sim` instead |
| Topic missing in `ros2 topic list` | Bridge node not running | Add `ros_gz_bridge` node to launch file |
| Robot not appearing in Gazebo | `robot_description` not published before spawn | Ensure `rsp` starts before `spawn` |
| `libgazebo_ros_laser.so not found` | Classic plugin used in Jazzy | Replace with `<sensor type="gpu_lidar">` in URDF |
| Sensor on wrong TF frame | Missing `gz_frame_id` tag | Add `<gz_frame_id>link_name</gz_frame_id>` in sensor block |
| Time sync issues | `/clock` not bridged | Add `/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock` to bridge args |

---

## Result / Observation

The robot was successfully launched in the Gazebo Harmonic custom SDF world. Lidar, Camera, and IMU sensors produced simulated data bridged to ROS2 topics via `ros_gz_bridge`. Data was verified using `ros2 topic echo` and visualised in RViz2, confirming correct sensor integration for ROS2 Jazzy.

---

## References

- [ROS2 Jazzy Documentation](https://docs.ros.org/en/jazzy/)
- [Gazebo Harmonic Documentation](https://gazebosim.org/docs/harmonic/)
- [ros_gz GitHub](https://github.com/gazebosim/ros_gz)
- [Gazebo Sensors Reference](https://gazebosim.org/api/sensors/9/)
- [SDF Format Reference](http://sdformat.org/spec)
