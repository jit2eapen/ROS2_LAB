# Exp 1 – ROS 2 Topics: Publisher and Subscriber (Python)

**Aim:** Write a publisher node and a subscriber node in Python that talk over a ROS 2 topic.

| File | Node | What it does |
|---|---|---|
| `pub.py` | `minimal_publisher` | Publishes `"Hello World: <n>"` on the topic `topic` every 0.5 s |
| `sub.py` | `minimal_subscriber` | Subscribes to `topic` and prints each message it receives |

Message type: `std_msgs/msg/String`

---

## Step 1 – Create a workspace (skip if you already have one)

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

## Step 2 – Create the package

```bash
ros2 pkg create --build-type ament_python --license Apache-2.0 py_pubsub
```

This creates:

```
py_pubsub/
├── package.xml
├── setup.py
├── setup.cfg
├── resource/py_pubsub
└── py_pubsub/
    └── __init__.py
```

## Step 3 – Add the code

Copy `pub.py` and `sub.py` into the inner folder `py_pubsub/py_pubsub/` (the one next to `__init__.py`).

```bash
cd ~/ros2_ws/src/py_pubsub/py_pubsub
gedit pub.py      # paste the publisher code
gedit sub.py      # paste the subscriber code
```

## Step 4 – Edit `package.xml`

Open `~/ros2_ws/src/py_pubsub/package.xml`.

1. Fill in `<description>`, `<maintainer>` and `<license>`.
2. Add these lines **after** the `<license>` line, so the package knows what it needs to run:

```xml
<exec_depend>rclpy</exec_depend>
<exec_depend>std_msgs</exec_depend>
```

## Step 5 – Edit `setup.py`

Open `~/ros2_ws/src/py_pubsub/setup.py`. Fill in `maintainer`, `maintainer_email`, `description` and `license` to match `package.xml`, then change `entry_points` to:

```python
entry_points={
    'console_scripts': [
        'talker = py_pubsub.pub:main',
        'listener = py_pubsub.sub:main',
    ],
},
```

`talker` and `listener` are the names you type after `ros2 run`. `py_pubsub.pub:main` means "run `main()` from `pub.py` in the `py_pubsub` package".

## Step 6 – Check `setup.cfg`

It should already contain the lines below. They tell ROS 2 where to put the executables. Don't change them.

```
[develop]
script_dir=$base/lib/py_pubsub
[install]
install_scripts=$base/lib/py_pubsub
```

## Step 7 – Build

```bash
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro jazzy -y
colcon build --packages-select py_pubsub
```

## Step 8 – Run

**Terminal 1: publisher**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run py_pubsub talker
```

**Terminal 2: subscriber**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run py_pubsub listener
```

Expected output:

```
[INFO] [minimal_publisher]: Publishing: "Hello World: 0"
[INFO] [minimal_publisher]: Publishing: "Hello World: 1"
...
[INFO] [minimal_subscriber]: I heard: "Hello World: 0"
[INFO] [minimal_subscriber]: I heard: "Hello World: 1"
```

Press `Ctrl+C` in each terminal to stop.

## Step 9 – Inspect the topic (Terminal 3)

```bash
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 topic list
ros2 topic info /topic
ros2 topic echo /topic
ros2 topic hz /topic
rqt_graph
```

## Common errors

| Error | Fix |
|---|---|
| `Package 'py_pubsub' not found` | Run `source install/setup.bash` in that terminal |
| `No executable found` | Check the `entry_points` names in `setup.py`, then rebuild |
| `ModuleNotFoundError: py_pubsub.pub` | `pub.py` must be in `py_pubsub/py_pubsub/`, not in `py_pubsub/` |
| Subscriber prints nothing | Both nodes must use the same topic name (`topic`) and message type |
