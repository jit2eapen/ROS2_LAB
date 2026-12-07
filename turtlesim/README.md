# Turtlesim and ROS 2 CLI basics

**Aim:** Explore ROS 2 nodes, topics, services and parameters using turtlesim and the `ros2` command-line tools.

## 1. Install

```bash
sudo apt update
sudo apt install ros-jazzy-turtlesim
sudo apt install '~nros-jazzy-rqt*'
```

## 2. Run turtlesim and drive the turtle

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2
ros2 run turtlesim turtle_teleop_key
```

```bash
ros2 node list
```

## 3. Topics

```bash
ros2 topic list
ros2 topic info /turtle1/cmd_vel
ros2 topic echo /turtle1/cmd_vel
ros2 interface show geometry_msgs/msg/Twist
```

Publish a velocity command from the terminal:

```bash
ros2 topic pub /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
```

## 4. rqt tools

```bash
rqt_graph
rqt
```

## 5. Services

```bash
ros2 service list
ros2 service call /clear std_srvs/srv/Empty
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"
```

Drive the new turtle by remapping the teleop topic:

```bash
ros2 run turtlesim turtle_teleop_key --ros-args --remap turtle1/cmd_vel:=turtle2/cmd_vel
```

## 6. Parameters

```bash
ros2 param list
ros2 param get /turtlesim background_g
ros2 param set /turtlesim background_r 150
```
