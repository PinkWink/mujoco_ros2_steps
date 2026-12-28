# Episode 8. ROS 2 setup

Part 2 connects MuJoCo to ROS 2. This episode prepares the workspace: install, check, and the environment of a
terminal.

Needs Ubuntu 24.04 and ROS 2 Jazzy (`ros-jazzy-desktop`), installed by the official guide:
https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html

The commands of that guide, as they were used for this course (the video does not show them):

```bash
sudo apt update
sudo apt install -y software-properties-common curl
sudo add-apt-repository -y universe
V=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F tag_name | cut -d\" -f4)
curl -sL -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${V}/ros2-apt-source_${V}.$(. /etc/os-release && echo $UBUNTU_CODENAME)_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-dev-tools
```

The last line downloads a lot and takes several minutes. If the official page has changed, follow the page.

```bash
ls /opt/ros                     # jazzy
cd ~/mujoco_ros2_steps          # the clone of episode 3 (or: git clone https://github.com/PinkWink/mujoco_ros2_steps)
git pull
```

## 1. Install

```bash
./scripts/install.sh
```

| Step (the `==` lines of the output) | What |
|---|---|
| ROS 2 Jazzy | checks that `/opt/ros/jazzy` exists |
| apt packages | installs what is missing from `scripts/apt_packages.txt` (asks for the sudo password) |
| rosdep | checks the dependencies of the `package.xml` files |
| Python venv | makes `.venv` and installs `requirements.txt` (mujoco 4.2.0) |
| build | `colcon build`, 11 packages |

The script is safe to run again. Afterwards the folder has `build`, `install`, `log` and `.venv`. The `.venv` is a
virtual environment on top of the system Python, so `rclpy` of ROS is used as it is.

A `WARN` line about `pynacl` and `cffi` is about apt packages outside the course and is ignored.

## 2. Check

```bash
./scripts/robotworld doctor
```

It checks the PC, ROS 2, Python and the venv, the build, leftover processes and MuJoCo rendering, and ends with

```
✅ Ready (0 warnings)
Saved: artifacts/doctor_report.txt
```

A line with ❌ says what to do; fix it and run the check again.

## 3. The environment of a terminal

`./scripts/robotworld` sets up its environment itself. To use `ros2` commands directly, source `env.sh` in every
terminal:

```bash
source scripts/env.sh
# robotworld env: domain 44, rmw rmw_cyclonedds_cpp, venv /home/<you>/mujoco_ros2_steps/.venv
echo $ROS_DOMAIN_ID $ROS_AUTOMATIC_DISCOVERY_RANGE          # 44 LOCALHOST
ros2 pkg list | grep "openarm_\|warehouse_\|robotworld"     # the packages of this workspace
```

The packages that start with `mobile_openarm_` are the PL-2M. (`warehouse_ros` in that list belongs to MoveIt.)

## 4. ROS domain

ROS 2 nodes on one network find each other by themselves. `ROS_DOMAIN_ID` splits them into groups: only nodes
with the same number see each other. `env.sh` uses 44 and limits discovery to this PC.

Terminal 1:

```bash
source scripts/env.sh
ros2 topic pub /hello std_msgs/msg/String "data: hi"
```

Terminal 2:

```bash
source scripts/env.sh
ros2 topic echo /hello --once             # data: hi
ROS_DOMAIN_ID=45 ros2 topic list          # /hello is not there
```

Every `ros2` command prints two `WARN` lines about `ROS_LOCALHOST_ONLY` being deprecated. They are notices;
everything works.

## Next

Episode 9 turns the step loop of MuJoCo into a ROS 2 node: the smallest bridge.
