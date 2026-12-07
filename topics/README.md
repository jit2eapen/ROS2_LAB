# Topics: publisher and launch file

**Aim:** Write a publisher node that drives turtle1 by sending `geometry_msgs/Twist` messages on `/turtle1/cmd_vel`. Then start several nodes at once with a launch file.

| File | What it is |
|---|---|
| `mov.py` | Publisher: sends linear x = 0.5 and angular z = 0.4 every 0.1 s, so turtle1 drives in a circle |
| `launch/talker_listener.launch.py` | Launch file that starts the `talker` and `listener` nodes of package `second` |

## Part A: Publisher (`mov.py`)

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python fourth --dependencies rclpy geometry_msgs
```

1. Copy `mov.py` into `fourth/fourth/`.
2. In `fourth/setup.py`, add this to `entry_points`:

   ```python
   entry_points={
       'console_scripts': [
           'mover = fourth.mov:main',
       ],
   },
   ```

Build and run:

```bash
cd ~/ros2_ws
colcon build --packages-select fourth
source install/setup.bash

# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2
ros2 run fourth mover

# Terminal 3: watch the messages
ros2 topic echo /turtle1/cmd_vel
```

## Part B: Launch file

The package `second` needs `talker` and `listener` executables (a publisher/subscriber pair).

1. Make a `launch` folder in the package and copy `launch/talker_listener.launch.py` into it:

   ```bash
   cd ~/ros2_ws/src/second
   mkdir launch
   ```

2. In `second/setup.py`, change `data_files` so the launch file gets installed:

   ```python
   data_files=[
       ('share/' + package_name, ['package.xml']),
       ('share/' + package_name + '/launch', ['launch/talker_listener.launch.py']),
       ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
   ],
   ```

3. Build and launch:

   ```bash
   cd ~/ros2_ws
   colcon build --packages-select second
   source install/setup.bash
   ros2 launch second talker_listener.launch.py
   ```
