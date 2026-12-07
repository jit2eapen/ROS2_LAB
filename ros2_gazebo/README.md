# Exp 8 – Gazebo Harmonic: Custom World and a Robot with Sensors

**Aim:**

1. Build a custom world for Gazebo Harmonic in SDF.
2. Spawn a robot with a lidar, a camera and an IMU into that world.
3. Bridge the sensor data to ROS 2 Jazzy topics, and view it with `ros2 topic` and RViz2.

| File | What it is |
| --- | --- |
| `worlds/custom_world.sdf` | The world: a 5 m × 5 m room with four walls and one obstacle box |
| `urdf/my_robot.urdf` | The robot: a box body with a lidar, a camera and an IMU |
| `launch/my_robot_gazebo.launch.py` | Starts Gazebo with the world, publishes and spawns the robot, and starts the topic bridge |
| `package.xml` | Package name, version and dependencies |
| `CMakeLists.txt` | Installs the `launch`, `urdf` and `worlds` folders |

This folder is the whole ROS 2 package `my_robot`. It is an `ament_cmake` package, because it has no Python or C++ programs, only files to install.

---

## What is Gazebo?

**Gazebo** (Gazebo Harmonic for ROS 2 Jazzy, started with `gz sim`) is a **physics simulator**. Unlike RViz2, which only draws data, Gazebo simulates gravity, collisions and sensors, so the robot falls, hits walls and "sees" its world.

| | RViz2 | Gazebo |
| --- | --- | --- |
| What it does | Draws data that nodes publish | Simulates the robot and its world |
| Physics | None | Gravity, collisions, friction |
| Sensors | Shows sensor data | Produces sensor data |
| Robot model needs | `<visual>` | `<visual>`, `<collision>` and `<inertial>` |

Gazebo and ROS 2 use different message systems. **`ros_gz_bridge`** connects them: it copies each Gazebo topic to a ROS 2 topic.

---

## Step 1 – Install

```bash
sudo apt update
sudo apt install \
  ros-jazzy-ros-gz \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-xacro \
  ros-jazzy-joint-state-publisher-gui
```

| Package | Why |
| --- | --- |
| `ros-jazzy-ros-gz` | Gazebo Harmonic plus the ROS 2 connection: `ros_gz_sim` (start Gazebo, spawn robots) and `ros_gz_bridge` (topic bridge) |
| `ros-jazzy-robot-state-publisher` | Publishes the robot model on `/robot_description` |
| `ros-jazzy-xacro` | Macros for URDF files (`.urdf.xacro`), for bigger robots later |
| `ros-jazzy-joint-state-publisher-gui` | Joint sliders, for robots with movable joints |

### Enable the dedicated GPU (DRI_PRIME)

Add the following line to your `.bashrc` file to enable the dedicated GPU.

1. Open `.bashrc`:

   ```bash
   gedit ~/.bashrc
   ```

2. Add the following line at the end of the file:

   ```bash
   export DRI_PRIME=1
   ```

3. Reload the configuration:

   ```bash
   source ~/.bashrc
   ```

`DRI_PRIME=1` forces applications to run using the dedicated GPU instead of the integrated GPU (useful for hybrid GPU systems).

---

## Step 2 – Try Gazebo on its own

Open the Gazebo Harmonic window with its example worlds:

```bash
gz sim
```

Or start it through ROS 2 with an empty world:

```bash
ros2 launch ros_gz_sim gz_sim.launch.py gz_args:=empty.sdf
```

You can also open any world file directly:

```bash
gz sim ~/ros2_ws/src/my_robot/worlds/custom_world.sdf
```

Press the **▶ Play** button (bottom left) to start the simulation.

---

## Step 3 – The world (`worlds/custom_world.sdf`)

| Part | What it does |
| --- | --- |
| `<sdf version="1.8">` and `<world name="custom_world">` | The file format version and the world's name |
| `<physics>` with `<max_step_size>0.001</max_step_size>` | Physics is calculated every 1 ms. `<real_time_factor>1.0</real_time_factor>` runs it at normal speed |
| `gz-sim-physics-system` | Gravity and collisions |
| `gz-sim-user-commands-system` | Lets you add, move and delete objects, and lets ROS 2 spawn the robot |
| `gz-sim-scene-broadcaster-system` | Sends the scene to the Gazebo window so you can see it |
| `gz-sim-sensors-system` with `<render_engine>ogre2</render_engine>` | Runs camera and lidar sensors |
| `gz-sim-imu-system` | Runs IMU sensors |
| `<light type="directional" name="sun">` | Sunlight from above, with shadows |
| `ground_plane` | A flat 20 m × 20 m floor |
| `wall_north`, `wall_south`, `wall_east`, `wall_west` | Four walls, each 5 m long, 1 m tall and 0.2 m thick, forming a 5 m × 5 m room around the centre |
| `obstacle_box` | A 0.5 m blue cube at (1, 1) inside the room |

Every model has `<static>true</static>`, so walls and boxes stay in place and don't fall or get pushed.

A model is built like a URDF link: a `<collision>` shape for physics and a `<visual>` shape for the picture. For example, the north wall:

```xml
<model name="wall_north">
  <static>true</static>
  <pose>0 2.5 0.5 0 0 0</pose>        <!-- x y z roll pitch yaw -->
  <link name="link">
    <collision name="collision">
      <geometry><box><size>5 0.2 1</size></box></geometry>
    </collision>
    <visual name="visual">
      <geometry><box><size>5 0.2 1</size></box></geometry>
    </visual>
  </link>
</model>
```

To add your own obstacle, copy the `obstacle_box` model, give it a new `name`, and change its `<pose>` and `<size>`.

---

## Step 4 – The robot (`urdf/my_robot.urdf`)

```
base_link            box 0.3 × 0.2 × 0.1 m, 1 kg, blue
├── laser_link       fixed, x = 0.1, z = 0.1   → lidar
├── camera_link      fixed, x = 0.15, z = 0.05 → camera
└── imu_link         fixed, at the centre      → IMU
```

| Link | Shape | Mass | Colour |
| --- | --- | --- | --- |
| `base_link` | box 0.3 × 0.2 × 0.1 m | 1.0 kg | blue |
| `laser_link` | cylinder, radius 0.03 m, length 0.04 m | 0.1 kg | black |
| `camera_link` | box 0.02 × 0.04 × 0.02 m | 0.05 kg | red |
| `imu_link` | box 0.01 m | 0.01 kg | – |

Every link has `<inertial>` (mass and inertia), because Gazebo needs it for physics. A link without it is ignored or causes errors.

### The sensors

Each sensor goes in a `<gazebo reference="<link name>">` block. That tag tells Gazebo which link the sensor is attached to.

| Sensor | Type | Gazebo topic | Rate | Settings |
| --- | --- | --- | --- | --- |
| Lidar | `gpu_lidar` | `/scan` | 10 Hz | 360 samples over a full circle (−π to π), range 0.12–3.5 m |
| Camera | `camera` | `/camera/image_raw` | 30 Hz | 640 × 480 pixels, RGB, 60° field of view (1.047 rad), sees 0.1–100 m |
| IMU | `imu` | `/imu` | 100 Hz | Angular velocity and linear acceleration, with Gaussian noise |

`<gz_frame_id>` sets the frame name in each message, so ROS 2 knows where the sensor is on the robot.

The lidar block, for example:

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

---

## Step 5 – The launch file (`launch/my_robot_gazebo.launch.py`)

The launch file starts four things:

| Part | Package / executable | What it does |
| --- | --- | --- |
| `gz_sim` | `ros_gz_sim` / `gz_sim.launch.py` | Starts Gazebo with `custom_world.sdf`. `-r` starts the simulation running instead of paused |
| `rsp` | `robot_state_publisher` | Reads the URDF and publishes it on `/robot_description` |
| `spawn` | `ros_gz_sim` / `create` | Reads `/robot_description` and puts the robot named `my_robot` into Gazebo at (0, 0, 0.1) |
| `bridge` | `ros_gz_bridge` / `parameter_bridge` | Copies the sensor topics from Gazebo to ROS 2 |

Each bridge argument has the form `/topic@ROS2_message_type@Gazebo_message_type`:

| Argument | Topic in ROS 2 |
| --- | --- |
| `/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan` | `/scan` (lidar) |
| `/camera/image_raw@sensor_msgs/msg/Image@gz.msgs.Image` | `/camera/image_raw` (camera) |
| `/imu@sensor_msgs/msg/Imu@gz.msgs.IMU` | `/imu` |
| `/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock` | `/clock` (simulation time) |

---

## Step 6 – `package.xml`

The `package.xml` in this folder declares the package `my_robot` as `ament_cmake`, with these dependencies:

```xml
<depend>ros_gz_sim</depend>
<depend>ros_gz_bridge</depend>
<depend>robot_state_publisher</depend>
<depend>xacro</depend>
<depend>sensor_msgs</depend>
<depend>rosgraph_msgs</depend>
```

Change the `<maintainer>` line to your own name and email.

---

## Step 7 – `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.8)
project(my_robot)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch urdf worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
```

`install(DIRECTORY ...)` copies the three folders into the package's `share` folder, where the launch file finds them. Every folder listed here must exist, or the build fails.

---

## Step 8 – Build and launch

### Create the package and add the files

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_cmake --license Apache-2.0 my_robot
cd my_robot
mkdir launch urdf worlds
gedit worlds/custom_world.sdf
gedit urdf/my_robot.urdf
gedit launch/my_robot_gazebo.launch.py
gedit package.xml              # replace everything with package.xml from this folder
gedit CMakeLists.txt           # replace everything with CMakeLists.txt from this folder
```

The package now looks like this:

```
my_robot/
├── CMakeLists.txt
├── package.xml
├── launch/
│   └── my_robot_gazebo.launch.py
├── urdf/
│   └── my_robot.urdf
└── worlds/
    └── custom_world.sdf
```

`ros2 pkg create` also makes empty `include/my_robot/` and `src/` folders. You can delete them.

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

The Gazebo window opens with the room, the blue obstacle and the robot in the middle. In the Gazebo window, right-click the robot → **View** → **Collisions** or **Inertia** to check its physics shapes.

---

## Step 9 – Verify the sensor topics

Run these in a new terminal (run `source /opt/ros/jazzy/setup.bash` first).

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

### Echo the sensor data

```bash
ros2 topic echo /scan                  # 360 ranges; walls and the box show as smaller numbers
ros2 topic echo /camera/image_raw      # a long list of pixel values
ros2 topic echo /imu                   # linear_acceleration.z close to 9.8 (gravity)
```

### Check publishing rates

```bash
ros2 topic hz /scan                    # about 10 Hz
ros2 topic hz /camera/image_raw        # about 30 Hz
ros2 topic hz /imu                     # about 100 Hz
```

### See what the robot sees in RViz2

```bash
ros2 run rviz2 rviz2
```

In RViz2:

1. Set **Fixed Frame** → `base_link`.
2. **Add** → **LaserScan** → topic `/scan`. Red dots outline the walls and the box.
3. **Add** → **Image** → topic `/camera/image_raw`. A small window shows the camera view.
4. **Add** → **Imu** → topic `/imu`. You may need to install `ros-jazzy-rviz-imu-plugin` for this display.
5. **Add** → **RobotModel** → Description Topic `/robot_description`.

Move the obstacle in Gazebo (select it, press **T** for the move tool, drag it) and watch the scan and camera image change.

---

## Common errors and fixes

| Error | Cause | Fix |
| --- | --- | --- |
| `No executable found: gazebo` | Classic Gazebo isn't part of Jazzy | Use `gz sim` instead |
| A topic is missing in `ros2 topic list` | The bridge node isn't running, or that topic isn't in its arguments | Check the `ros_gz_bridge` node in the launch file |
| `/scan`, `/camera/image_raw` or `/imu` is listed but `echo` shows nothing | The simulation is paused, or a sensor plugin is missing from the world | Press **▶ Play**, or keep `-r` in `gz_args`. The world needs `gz-sim-sensors-system` (lidar, camera) and `gz-sim-imu-system` (IMU) |
| Robot doesn't appear in Gazebo | `robot_description` wasn't published, so there was nothing to spawn | Make sure the `rsp` node is in the launch file and starts without errors |
| `libgazebo_ros_laser.so not found` | A Classic Gazebo plugin in a Jazzy URDF | Use `<sensor type="gpu_lidar">` as in this URDF |
| Sensor data on the wrong TF frame | `gz_frame_id` is missing | Add `<gz_frame_id>link_name</gz_frame_id>` in the sensor block |
| Time sync problems | `/clock` isn't bridged | Add `/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock` to the bridge arguments |
| `colcon build` fails with an error that an install directory does not exist | `CMakeLists.txt` lists a folder that doesn't exist | Only list folders you created (`launch urdf worlds`) |
| Gazebo window is black or very slow | Graphics driver or virtual machine | Try `export LIBGL_ALWAYS_SOFTWARE=1` before launching |

---

## Result / observation

The robot was launched in the custom Gazebo Harmonic world. The lidar, camera and IMU produced simulated data, which `ros_gz_bridge` passed to ROS 2 topics. The data was checked with `ros2 topic echo` and `ros2 topic hz`, and shown in RViz2, confirming the sensors work with ROS 2 Jazzy.

---

## References

- [ROS 2 Jazzy documentation](https://docs.ros.org/en/jazzy/)
- [Gazebo Harmonic documentation](https://gazebosim.org/docs/harmonic/)
- [ros_gz on GitHub](https://github.com/gazebosim/ros_gz)
- [Gazebo Sensors reference](https://gazebosim.org/api/sensors/9/)
- [SDF format reference](http://sdformat.org/spec)
