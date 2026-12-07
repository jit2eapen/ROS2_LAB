# micro-ROS on ESP32

**Aim:** Run a micro-ROS node on an ESP32, connect it to ROS 2 Jazzy through the micro-ROS agent over USB serial, and read its data on the PC.

| Folder | What it is |
|---|---|
| `esp32_hello_publisher/` | ESP32 sketch: publishes `"Hello from ESP32"` on `/chatter` (`std_msgs/String`) every 1 s |
| `esp32_ultrasonic_publisher/` | ESP32 sketch: reads an HC-SR04 (TRIG = GPIO 5, ECHO = GPIO 18) and publishes the distance in cm on `/distance` (`std_msgs/Float32`) every 100 ms |
| `ros2_subscriber/sub.py` | ROS 2 Python node that subscribes to `/chatter` |

> **Note:** HC-SR04 ECHO outputs 5 V, but ESP32 pins take 3.3 V. Use a voltage divider on ECHO, for example 1 kΩ + 2 kΩ.

## 1. Serial port permissions (one time)

```bash
sudo usermod -a -G dialout $USER
sudo usermod -a -G tty $USER
sudo apt remove brltty -y
sudo reboot
```

After the reboot, plug in the ESP32 and check that the port shows up:

```bash
ls /dev/ttyUSB* /dev/ttyACM*
```

## 2. Install packages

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

## 3. Install the Arduino IDE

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

## 4. Set up the Arduino IDE for ESP32 and micro-ROS

1. **File → Preferences → Additional boards manager URLs**: paste
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
2. **Tools → Board → Boards Manager**: search `ESP32` and install **esp32 by Espressif**.
3. **Sketch → Include Library → Manage Libraries**: search `micro_ros_arduino` and install **micro_ros_arduino by micro-ROS**.
4. **Tools**:
   - Board → **ESP32 Dev Module**
   - Port → `/dev/ttyUSB0` (or `/dev/ttyACM0`)
   - Upload Speed → `115200`
5. Open `esp32_hello_publisher/esp32_hello_publisher.ino` and upload it.

## 5. Build the micro-ROS agent (one time)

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

```bash
source install/setup.bash
echo "source ~/microros_ws/install/setup.bash" >> ~/.bashrc
```

## 6. Run the agent

```bash
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash
unset RMW_IMPLEMENTATION
unset ROS_DOMAIN_ID
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM0 -b 115200
```

Press the ESP32's **EN/RESET** button if it doesn't connect.

## 7. Check the topic (new terminal)

```bash
source /opt/ros/jazzy/setup.bash
source ~/microros_ws/install/setup.bash
unset RMW_IMPLEMENTATION
unset ROS_DOMAIN_ID
ros2 topic list
ros2 topic echo /chatter
```

For the ultrasonic sketch, use `ros2 topic echo /distance`.

## 8. ROS 2 subscriber node

```bash
cd ~/microros_ws/src
ros2 pkg create --build-type ament_python second --dependencies rclpy std_msgs
```

1. Copy `ros2_subscriber/sub.py` into `second/second/`.
2. In `second/setup.py`, add the entry point:

   ```python
   entry_points={
       'console_scripts': [
           'chatter = second.sub:main',
       ],
   },
   ```

Build and run (keep the agent running):

```bash
cd ~/microros_ws
colcon build --packages-select second
source install/setup.bash
unset RMW_IMPLEMENTATION
ros2 run second chatter
```
