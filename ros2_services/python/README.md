# Exp 2 – ROS 2 Services: Server and Client (Python)

**Aim:** Write a service server and a service client in Python. The client sends two integers and the server replies with their sum.

| File | Node | What it does |
|---|---|---|
| `server.py` | `minimal_service` | Offers the service `add_two_ints` and returns `a + b` |
| `client.py` | `minimal_client_async` | Reads two numbers from the command line, calls `add_two_ints` and prints the result |

Service type: `example_interfaces/srv/AddTwoInts`

```
int64 a
int64 b
---
int64 sum
```

The part above `---` is the **request** and the part below is the **response**.

---

## Step 1 – Create a workspace (skip if you already have one)

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

## Step 2 – Create the package

```bash
ros2 pkg create --build-type ament_python --license Apache-2.0 py_srvcli --dependencies rclpy example_interfaces
```

`--dependencies rclpy example_interfaces` adds the needed lines to `package.xml` for you.

## Step 3 – Add the code

Copy `server.py` and `client.py` into the inner folder `py_srvcli/py_srvcli/` (the one next to `__init__.py`).

```bash
cd ~/ros2_ws/src/py_srvcli/py_srvcli
gedit server.py   # paste the server code
gedit client.py   # paste the client code
```

## Step 4 – Check `package.xml`

Open `~/ros2_ws/src/py_srvcli/package.xml`. Because of `--dependencies`, it should already have:

```xml
<depend>rclpy</depend>
<depend>example_interfaces</depend>
```

If they are missing, add them after the `<license>` line. Fill in `<description>`, `<maintainer>` and `<license>`.

## Step 5 – Edit `setup.py` (`entry_points`)

Open `~/ros2_ws/src/py_srvcli/setup.py` and change `entry_points` to:

```python
entry_points={
    'console_scripts': [
        'server = py_srvcli.server:main',
        'client = py_srvcli.client:main',
    ],
},
```

`server` and `client` are the names you type after `ros2 run`.

## Step 6 – Build

```bash
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro jazzy -y
colcon build --packages-select py_srvcli
```

## Step 7 – Run

**Terminal 1: server**

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run py_srvcli server
```

**Terminal 2: client** (give two numbers)

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run py_srvcli client 5 8
```

Expected output:

```
# Terminal 1 (server)
[INFO] [minimal_service]: Incoming request
a: 5 b: 8

# Terminal 2 (client)
[INFO] [minimal_client_async]: Result of add_two_ints: for 5 + 8 = 13
```

The client exits after one answer. The server keeps running, so you can call it again with other numbers. Press `Ctrl+C` to stop the server.

## Step 8 – Inspect the service (Terminal 3)

```bash
source /opt/ros/jazzy/setup.bash
ros2 service list
ros2 service type /add_two_ints
ros2 interface show example_interfaces/srv/AddTwoInts
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 2, b: 3}"
```

`ros2 service call` sends a request from the terminal without writing a client.

## Topic vs Service

| | Topic (Exp 1) | Service (Exp 2) |
|---|---|---|
| Pattern | Publish / subscribe | Request / response |
| Direction | One way | Two way |
| Timing | Continuous stream | Only when called |
| Example | Sensor data | "Add these two numbers", "Spawn a turtle" |

## Common errors

| Error | Fix |
|---|---|
| Client keeps printing `service not available, waiting again...` | Start the server first, and use the same service name (`add_two_ints`) in both |
| `IndexError: list index out of range` | Give two numbers: `ros2 run py_srvcli client 5 8` |
| `No executable found` | Check the `entry_points` names in `setup.py`, then rebuild |
| `ModuleNotFoundError: example_interfaces` | Run `sudo apt install ros-jazzy-example-interfaces` |
| `Package 'py_srvcli' not found` | Run `source install/setup.bash` in that terminal |
