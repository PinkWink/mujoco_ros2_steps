# Episode 11. TF and RViz: leave it to robot_state_publisher

The bridge of episode 9 computed the TF itself, with body names typed by hand. A larger robot cannot be done
that way. Here the work is split:

| Who | What |
|---|---|
| `urdf_bridge.py` | what only the simulator knows: `/joint_states`, `/clock`, the camera image |
| `robot_state_publisher` | the URDF + `/joint_states` → `/tf` and `/tf_static` for every link |
| RViz | draws the shapes of the URDF at the places of `/tf` |

Everything starts from the same URDF: the MuJoCo model is built from it (episode 7), so the simulator and the
TF agree.

Needs the workspace of episode 8. `source scripts/env.sh` in all three terminals.

## 1. The bridge

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
python lessons/01_mujoco_ros2/urdf_bridge.py --viewer
# [INFO] [urdf_bridge]: bridge up: joints ['joint1', 'joint2'], 2 actuators, cmd on /cmd
```

Terminal 2:

```bash
ros2 topic list          # /joint_states is there, /tf is not; /tip_pose is the camera pose computed by MuJoCo
```

## 2. robot_state_publisher and RViz

Terminal 2:

```bash
ros2 launch lessons/01_mujoco_ros2/view_urdf.launch.py sim:=true
```

`sim:=true` sets `use_sim_time` for both nodes (episode 10). RViz shows the arm with the axes and the name of
every link, and the camera image at the top left. With the arm upright the camera looks at the empty sky, so the
image is black.

(Without `sim:=true` and without a bridge, the launch file starts sliders that publish `/joint_states`.)

## 3. A command

Terminal 3:

```bash
ros2 topic pub -1 /cmd std_msgs/msg/Float64MultiArray "{data: [0.6, 1.5]}"
```

The arm bends in RViz and in the MuJoCo viewer, and the two boxes come into the camera image. MuJoCo moved;
RViz follows `/joint_states`. The image is drawn by MuJoCo: an ideal sensor without noise.

## 4. TF next to the simulator

```bash
ros2 node list                                                   # /robot_state_publisher /rviz /urdf_bridge
ros2 topic list | grep tf                                        # /tf (moving joints), /tf_static (fixed joints)
ros2 run tf2_ros tf2_echo base_link camera_optical_frame         # Translation: [0.404, 0.000, 0.151]   Ctrl+C
ros2 topic echo /tip_pose --once --field pose.position           # x 0.404, y 0.0, z 0.151
```

The transform computed from the URDF and the pose inside MuJoCo are the same.

Stop the launch and the bridge with Ctrl+C. RViz may print an `[ERROR]` line while it closes; nothing is wrong.

## 5. Code: urdf_bridge.py (episode 11-1)

`lessons/01_mujoco_ros2/urdf_bridge.py`, 151 lines. The frame is that of `minimal_bridge.py` (episodes 9-1 and
10-1); what differs:

| Lines | What |
|---|---|
| 1 - 33 | No `/tf`, a new `/tip_pose`; `build` is imported from `urdf_to_mjcf.py` (episode 7-2) |
| 41 - 65 | The model comes from `build()`; joint names and their places in `qpos` / `qvel` are read from the model; the viewer opens without its panels |
| 67 - 74 | `on_cmd` warns about a wrong number of values or values that are not finite |
| 76 - 98 | `publish_joints` also sends `effort` (`qfrc_actuator`) and computes no TF; `publish_tip_pose` sends the pose of `camera_optical_frame` seen from `base_link`, the answer the simulator knows |
| 100 - 107 | The image is stamped with `camera_optical_frame` |
| 109 - 147 | `spin` and `main` as in episode 10-1; the option is `--state-hz` |

## 6. Code: view_urdf.launch.py (episode 11-2)

`lessons/01_mujoco_ros2/view_urdf.launch.py`, 32 lines: the frame of every launch file.

| Lines | What |
|---|---|
| 1 - 5 | Two ways to start it: with sliders, or with `sim:=true` next to a bridge |
| 6 - 15 | The parts of a launch file: `LaunchDescription`, `DeclareLaunchArgument`, `LaunchConfiguration`, `UnlessCondition`, `Node`, `ParameterValue` |
| 18 - 21 | `generate_launch_description()` is what `ros2 launch` calls; `sim` stands for a value that is known only at start; `use_sim_time` takes it as a bool |
| 22 - 32 | The argument `sim`; `robot_state_publisher` with the URDF text as `robot_description`; the sliders unless `sim`; RViz with its config file |

Two publishers of `/joint_states` (the bridge and the sliders) would make the robot jump between two values, so
the sliders start only without a simulator.

## Next

Episode 12 takes commands as an action instead of a topic.
