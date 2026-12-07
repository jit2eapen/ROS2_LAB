# Exp 9 – micro-ROS on ESP32: Hello Publisher and Ultrasonic Sensor

**Aim:**

1. Run a ROS 2 node on an ESP32 microcontroller with **micro-ROS**.
2. Connect it to ROS 2 Jazzy on the PC through the **micro-ROS agent**, over USB serial.
3. Publish a text message, then real sensor data from an HC-SR04 ultrasonic sensor, and read them in ROS 2.

| File | What it is |
| --- | --- |
| `esp32_hello_publisher/esp32_hello_publisher.ino` | ESP32 sketch: publishes `"Hello from ESP32"` on `/chatter` (`std_msgs/String`) every 1 s |
| `esp32_ultrasonic_publisher/esp32_ultrasonic_publisher.ino` | ESP32 sketch: reads an HC-SR04 and publishes the distance in cm on `/distance` (`std_msgs/Float32`) every 100 ms |
| `ros2_subscriber/sub.py` | ROS 2 Python node on the PC that subscribes to `/chatter` and prints each message |
| `launch/esp32.launch.py` | Starts the micro-ROS agent and the subscriber together |

---

## What is micro-ROS?

A microcontroller like the ESP32 is too small to run full ROS 2. **micro-ROS** is a cut-down ROS 2 for microcontrollers. The ESP32 runs a micro-ROS node, and a program on the PC called the **micro-ROS agent** passes its messages into the normal ROS 2 network.

```
ESP32 (micro-ROS node)  ──USB serial──▶  micro-ROS agent (PC)  ──▶  ROS 2 topics: /chatter, /distance
```

The ESP32 code uses the C library **rclc** instead of `rclcpp` or `rclpy`, but the ideas are the same: a node, a publisher, a timer and an executor.

---

## Part A – Set up the PC

### A1. Serial port permissions (one time)

```bash
sudo usermod -a -G dialout $USER
sudo usermod -a -G tty $USER
sudo apt remove brltty -y
sudo reboot
```

| Command | Why |
| --- | --- |
| `usermod -a -G dialout $USER` and `-G tty` | Lets your user open serial ports like `/dev/ttyUSB0` without `sudo` |
| `apt remove brltty` | `brltty` (a Braille display driver) grabs USB-serial chips and makes the ESP32's port disappear |
| `reboot` | The new group permissions take effect after logging in again |

After the reboot, plug in the ESP32 and check that its port appears:

```bash
ls /dev/ttyUSB* /dev/ttyACM*
```

You should see `/dev/ttyUSB0` or `/dev/ttyACM0`. "No such file or directory" means the board isn't detected: check the USB cable (some only charge) and Step A1.

### A2. Install packages

```bash
sudo apt update
source /opt/ros/jazzy/setup.bash
sudo apt install -y ros-jazzy-rmw-cyclonedds-cpp
sudo apt install -y python3-colcon-common-extensions
sudo apt install -y python3-serial
sudo apt install -y libfuse2
sudo apt install -y unzip
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
```

`libfuse2` is needed to run the Arduino IDE AppImage, and `unzip` for the zip version.

### A3. Build the micro-ROS agent (one time)

```bash
mkdir -p ~/microros_ws/src
cd ~/microros_ws/src
git clone -b jazzy https://github.com/micro-ROS/micro_ros_setup.git
git clone -b jazzy https://github.com/micro-ROS/micro-ros-agent.git
cd ~/microros_ws
colcon build
```

If `colcon build` fails, clone the message package as well and build again:

```bash
cd ~/microros_ws/src
git clone -b jazzy https://github.com/micro-ROS/micro_ros_msgs.git
cd ~/microros_ws
colcon build
```

Then source it, now and in every new terminal:

```bash
source install/setup.bash
echo "source ~/microros_ws/install/setup.bash" >> ~/.bashrc
```

---

## Part B – Set up the Arduino IDE

### B1. Install the Arduino IDE

**Option A: AppImage**

```bash
cd ~/Downloads
wget https://downloads.arduino.cc/arduino-ide/arduino-ide_2.3.2_Linux_64bit.AppImage
chmod +x arduino-ide_2.3.2_Linux_64bit.AppImage
./arduino-ide_2.3.2_Linux_64bit.AppImage
```

**Option B: zip, installed to /opt**

```bash
cd ~/Downloads
wget https://downloads.arduino.cc/arduino-ide/arduino-ide_2.3.3_Linux_64bit.zip
unzip arduino-ide_2.3.3_Linux_64bit.zip
sudo mv arduino-ide_2.3.3_Linux_64bit /opt/arduino-ide
sudo chown root:root /opt/arduino-ide/chrome-sandbox
sudo chmod 4755 /opt/arduino-ide/chrome-sandbox
sudo ln -sf /opt/arduino-ide/arduino-ide /usr/local/bin/arduino-ide

arduino-ide
```

### B2. Add the ESP32 board and the micro-ROS library

1. **File → Preferences → Additional boards manager URLs**: paste
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
2. **Tools → Board → Boards Manager**: search `ESP32` and install **esp32 by Espressif**.
3. **Sketch → Include Library → Manage Libraries**: search `micro_ros_arduino` and install **micro_ros_arduino by micro-ROS**.
4. **Tools**:
   - Board → **ESP32 Dev Module**
   - Port → `/dev/ttyUSB0` (or `/dev/ttyACM0`)
   - Upload Speed → `115200`

---

## Part C – Program 1: Hello publisher (`esp32_hello_publisher.ino`)

The ESP32 publishes `"Hello from ESP32"` on `/chatter` once a second.

| Part of the code | What it does |
| --- | --- |
| `#include <micro_ros_arduino.h>`, `<rcl/rcl.h>`, `<rclc/rclc.h>` | The micro-ROS library and the C version of the ROS 2 API |
| `set_microros_transports()` | Sends micro-ROS messages over the USB serial port, to the agent |
| `rclc_support_init(...)` | Starts micro-ROS. It needs the agent to be running, or it fails |
| `rclc_node_init_default(&node, "esp32", "", &support)` | Creates a node named `esp32` |
| `rclc_publisher_init_default(..., String, "chatter")` | A publisher on `/chatter` of type `std_msgs/String` |
| `msg.data.data = (char*)malloc(50)`, `msg.data.capacity = 50` | Room for a text of up to 50 characters. In C, the string memory must be set up by hand |
| `rclc_timer_init_default(..., RCL_MS_TO_NS(1000), timer_callback)` | Calls `timer_callback` every 1000 ms |
| `sprintf(msg.data.data, "Hello from ESP32")` and `rcl_publish(...)` | Fills the message and sends it |
| `rclc_executor_spin_some(...)` in `loop()` | Runs the timer. Without it, nothing is published |

### C1. Upload

Open `esp32_hello_publisher/esp32_hello_publisher.ino` in the Arduino IDE and click **Upload** (→). Wait for "Done uploading". Close the Serial Monitor if it is open: the agent needs the port.

### C2. Run the agent (Terminal 1)

```bash
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash
unset RMW_IMPLEMENTATION
unset ROS_DOMAIN_ID
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 -b 115200
```

Use `/dev/ttyUSB0` if that is your port. Press the ESP32's **EN/RESET** button. The agent prints lines such as `create_client`, `create_topic` and `create_publisher` when the ESP32 connects.

`unset RMW_IMPLEMENTATION` and `unset ROS_DOMAIN_ID` make sure the agent and your other terminals use the same default ROS 2 settings, so they can see each other.

### C3. Check the topic (Terminal 2)

```bash
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash
unset RMW_IMPLEMENTATION
unset ROS_DOMAIN_ID
ros2 topic list
ros2 topic echo /chatter
```

Expected output:

```
data: Hello from ESP32
---
data: Hello from ESP32
---
```

`ros2 node list` shows `/esp32`, a ROS 2 node running on the microcontroller.

---

## Part D – Program 2: Ultrasonic distance (`esp32_ultrasonic_publisher.ino`)

The ESP32 measures distance with an HC-SR04 and publishes it in centimetres on `/distance`, 10 times a second.

### D1. Wiring

| HC-SR04 pin | ESP32 pin |
| --- | --- |
| VCC | VIN (5 V) |
| GND | GND |
| TRIG | GPIO 5 |
| ECHO | GPIO 18, **through a voltage divider** |

> **Note:** HC-SR04 ECHO outputs 5 V, but ESP32 pins take only 3.3 V. Use a voltage divider on ECHO, for example 1 kΩ from ECHO to GPIO 18, and 2 kΩ from GPIO 18 to GND.

### D2. How the code works

| Part of the code | What it does |
| --- | --- |
| `#define TRIG_PIN 5`, `#define ECHO_PIN 18` | The ESP32 pins the sensor is wired to |
| `digitalWrite(TRIG_PIN, HIGH)` for 10 µs | Tells the sensor to send an ultrasonic pulse |
| `pulseIn(ECHO_PIN, HIGH)` | Measures how long, in µs, the echo takes to come back |
| `duration * 0.034 / 2` | Sound travels 0.034 cm per µs. The pulse goes there and back, so divide by 2 to get the distance in cm |
| `rclc_node_init_default(&node, "esp32_sensor", ...)` | A node named `esp32_sensor` |
| `rclc_publisher_init_default(..., Float32, "distance")` | A publisher on `/distance` of type `std_msgs/Float32` |
| `RCL_MS_TO_NS(100)` | Measures and publishes every 100 ms (10 Hz) |

### D3. Upload and run

1. Open `esp32_ultrasonic_publisher/esp32_ultrasonic_publisher.ino` and click **Upload**.
2. Start the agent as in C2, and press **EN/RESET** on the ESP32.
3. In Terminal 2:

```bash
ros2 topic echo /distance
ros2 topic hz /distance          # about 10 Hz
```

Expected output, changing as you move your hand in front of the sensor:

```
data: 23.46
---
data: 22.88
---
```

---

## Part E – ROS 2 subscriber on the PC (`sub.py`)

A normal ROS 2 Python node that receives the ESP32's `/chatter` messages.

| Part of the code | What it does |
| --- | --- |
| `create_subscription(String, 'chatter', self.listener_callback, 10)` | Subscribes to `/chatter`, the topic the ESP32 publishes on |
| `listener_callback(self, msg)` | Runs for every message and prints `Received: "..."` |

### E1. Create the package

```bash
cd ~/microros_ws/src
ros2 pkg create --build-type ament_python second --dependencies rclpy std_msgs
cd second/second
gedit sub.py      # paste sub.py
```

### E2. Edit `setup.py` (`entry_points`)

```python
entry_points={
    'console_scripts': [
        'chatter = second.sub:main',
    ],
},
```

### E3. Build and run

Upload the hello publisher (Part C) and keep the agent running, then:

```bash
cd ~/microros_ws
colcon build --packages-select second
source install/setup.bash
unset RMW_IMPLEMENTATION
ros2 run second chatter
```

Expected output:

```
[INFO] [esp32_subscriber]: ESP32 Subscriber Node has been started
[INFO] [esp32_subscriber]: Received: "Hello from ESP32"
[INFO] [esp32_subscriber]: Received: "Hello from ESP32"
```

**Try it:** write a second subscriber for `/distance`. Use `from std_msgs.msg import Float32`, subscribe to `'distance'`, and print `msg.data`. Add a warning when the distance is less than 10 cm.

---

## Part F – Launch the agent and the subscriber together

### F1. Add the launch file

```bash
cd ~/microros_ws/src/second
mkdir launch
gedit launch/esp32.launch.py     # paste the launch code
```

### F2. Edit `setup.py` (`data_files`)

```python
data_files=[
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/esp32.launch.py']),
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
],
```

### F3. Build and launch

```bash
cd ~/microros_ws
colcon build --packages-select second
source install/setup.bash
unset RMW_IMPLEMENTATION
unset ROS_DOMAIN_ID
ros2 launch second esp32.launch.py                      # uses /dev/ttyACM0
ros2 launch second esp32.launch.py dev:=/dev/ttyUSB0    # another port
```

Press **EN/RESET** on the ESP32 after the launch starts. The agent's messages and `Received: "Hello from ESP32"` appear in the same terminal.

---

## Common errors

| Problem | Fix |
| --- | --- |
| `ls /dev/ttyUSB* /dev/ttyACM*` shows nothing | Use a data USB cable, remove `brltty` (A1), and check the board appears in `dmesg` |
| `Permission denied: '/dev/ttyUSB0'` | You aren't in the `dialout` group yet. Do A1 and reboot |
| Upload fails with `Failed to connect to ESP32` | Hold the **BOOT** button while uploading, and close the Serial Monitor and the agent |
| Agent runs but shows nothing when the ESP32 resets | Wrong port or baud rate. Use the port from `ls /dev/tty*` and `-b 115200` |
| ESP32 connects, but `ros2 topic list` doesn't show `/chatter` | Run `unset RMW_IMPLEMENTATION` and `unset ROS_DOMAIN_ID` in every terminal, and source both `setup.bash` files |
| `Package 'micro_ros_agent' not found` | Build the agent (A3) and run `source ~/microros_ws/install/setup.bash` |
| `/distance` always shows 0 | ECHO isn't reaching GPIO 18: check the wiring and the voltage divider |
| Agent stops working after you open the Serial Monitor | Only one program can use the port. Close the Serial Monitor and restart the agent |
