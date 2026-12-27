# Episode 13. A look at PL-2M

Part 3 starts with the robot of this course. PL-2M is a differential-drive base with two 7-joint arms on a
column. The packages keep the name `mobile_openarm_*`; the videos call the robot PL-2M.

This episode does not start the simulator: it reads the description files and looks at the robot in RViz.

| Part | Package | What |
|---|---|---|
| base | `vicpinky_description` | two wheels (differential drive), four casters, a lidar |
| arms | `openarm_description` | OpenArm v1.0 (Enactic, Apache-2.0): 7 joints and a gripper per arm |
| the whole | `mobile_openarm_description` | joins the two, adds four cameras and the logo |

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. The files

```bash
cd ~/mujoco_ros2_steps
git pull
ls src
ls src/mobile_openarm_description/urdf/
grep -o "find .*xacro" src/mobile_openarm_description/urdf/mobile_openarm.urdf.xacro
```

xacro is URDF split over several files, with macros. `mobile_openarm.urdf.xacro` includes four files:

```
find vicpinky_description)/urdf/robot_core.xacro
find openarm_description)/assets/robot/openarm_v1.0/urdf/robot/openarm_robot.xacro
find mobile_openarm_description)/urdf/cameras.xacro
find mobile_openarm_description)/urdf/branding.xacro
```

## 2. One URDF

```bash
xacro src/mobile_openarm_description/urdf/mobile_openarm.urdf.xacro > /tmp/pl2m.urdf
wc -l /tmp/pl2m.urdf                  # 1073
check_urdf /tmp/pl2m.urdf | head -24
```

`check_urdf` prints the tree of links: `base_footprint` → `base_link` → `openarm_mount` →
`openarm_body_link0` (the column) → `openarm_left_link0` … `openarm_left_link7` → the two fingers, the hand
and the wrist camera. The right arm follows further down.

| | Count | |
|---|---|---|
| links | 47 | |
| joints | 46 | |
| fixed | 26 | cameras, lidar, casters, mounts |
| continuous | 2 | the wheels |
| revolute | 14 | 7 per arm |
| prismatic | 4 | 2 fingers per hand; one of each pair mimics the other |

20 joints move, 18 are commanded on their own.

## 3. RViz and the sliders

```bash
./scripts/robotworld display
```

This is `ros2 launch mobile_openarm_description display.launch.py`: `robot_state_publisher`,
`joint_state_publisher_gui` and RViz, the same arrangement as in episode 11 without a simulator.

- RViz shows the robot model and the name and axes of every frame. Untick **TF** in the Displays panel to
  see the robot itself.
- The Joint State Publisher window has one slider per moving joint.

| Slider | What moves | Range |
|---|---|---|
| `openarm_left_joint4` | the left elbow | 0 … 2.44 rad |
| `openarm_left_joint1` | the left shoulder | -3.49 … 1.40 rad |
| `openarm_right_joint1` | the right shoulder (mirrored) | -1.40 … 3.49 rad |
| `openarm_left_finger_joint1` | the left gripper (the other finger follows) | 0 … 0.044 m |

**Center** puts every joint back to zero, the pose the robot starts in.

Only the picture moves. There is no physics and no collision here: an arm passes straight through the
body. Do not run `display` together with the simulator, both would publish `/joint_states` and `/tf`.

## 4. What publishes

Terminal 2:

```bash
ros2 node list
ros2 topic echo /joint_states --once --field name
```

`/joint_state_publisher` is where the bridge was in episode 11: it turns the sliders into `/joint_states`.
The message has 20 names: 2 wheels, 7 + 7 arm joints, 4 fingers. From episode 15 on the MuJoCo bridge
publishes the same names with values from the simulation.

Stop the launch with Ctrl+C in terminal 1.
