# Episode 9. The smallest bridge: one step loop

Episode 5 ran the step loop of MuJoCo in Python. This episode adds ROS 2 to that loop: the state of MuJoCo goes
out as topics, and a command comes in as a topic. Such a program is called a bridge.

Needs the workspace of episode 8.

| Topic | Direction | What |
|---|---|---|
| `/clock` | out | simulation time |
| `/joint_states` | out | joint angles and velocities (`qpos`, `qvel`), 50 Hz |
| `/tf` | out | `base_link` → `link1` → `link2` → `camera_link` |
| `/tip_camera/image_raw` | out | the picture of the tip camera (the `Renderer` of episode 6), 5 Hz |
| `/cmd` | in | target angles of the two joints, written to `data.ctrl` |

## 1. Start the bridge

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
source scripts/env.sh
python lessons/01_mujoco_ros2/minimal_bridge.py --viewer
# [INFO] [minimal_bridge]: bridge up: 2 joints, camera 320x240 @ 5.0 Hz, cmd on /cmd
```

`--viewer` opens the viewer window as well. Stop with Ctrl+C in this terminal.

## 2. Topics

Terminal 2 (`source scripts/env.sh` first):

```bash
ros2 topic list
ros2 topic hz /joint_states              # average rate: 50.0   (Ctrl+C)
ros2 topic echo /joint_states --once     # name joint1, joint2; position 0.0, 0.0
```

The simulation makes 500 steps a second, so the joint states go out on every tenth step. The stamp is simulation
time.

## 3. A command

```bash
ros2 topic pub -1 /cmd std_msgs/msg/Float64MultiArray "{data: [0.6, 1.5]}"
ros2 topic echo /joint_states --once --field position      # about 0.641 and 1.517
```

The arm bends in the viewer. The positions are the values of episode 5 with the same `ctrl`; the difference to
the command is the sag of episode 4.

## 4. TF

```bash
ros2 run tf2_ros tf2_echo base_link camera_link            # Translation: [0.396, 0.000, 0.156]   (Ctrl+C)
```

This is the `xpos` of `camera_link` from episode 5, now as a transform of ROS.

## 5. The camera image

```bash
ros2 topic echo /tip_camera/image_raw --once --no-arr      # height 240, width 320, encoding rgb8, 230400 bytes
ros2 topic hz /tip_camera/image_raw                        # average rate: 5.0
```

The picture is drawn by MuJoCo: an ideal sensor without noise. The picture of a real camera is not this clean.
Pictures are expensive (episode 6), so they are sent less often than the joint states.

The two `WARN` lines of every `ros2` command are the notice of episode 8.

## 6. Code: minimal_bridge.py, the node and its publishers (episode 9-1)

`lessons/01_mujoco_ros2/minimal_bridge.py`, lines 1 - 88 of 142. The rest (camera, loop, main) is episode 10-1.

| Lines | What |
|---|---|
| 1 - 13 | What the bridge does: four topics out, one in |
| 14 - 36 | Imports (one message type per topic), the MJCF path, `stamp()`: seconds to a ROS `Time` |
| 39 - 45 | `MinimalBridge(Node)` with `use_sim_time=True`; it owns `MjModel` and `MjData`; the joint and body names |
| 47 - 59 | Publishers, the `TransformBroadcaster`, the subscription to `/cmd`, the `Renderer`, the periods, the passive viewer |
| 61 - 64 | `on_cmd`: the right number of values, clipped to `ctrlrange`, written to `data.ctrl` |
| 66 - 88 | `publish_joints`: `qpos[qposadr]` and `qvel[dofadr]` to `/joint_states`; body poses to `/tf` |

MuJoCo gives the pose of every body in the world frame (`xpos`, `xquat`). A transform of ROS is the pose of the
child seen from its parent, so the bridge computes `q_rel = conj(q_parent) * q_child` and rotates the position
difference into the parent frame (`mju_negQuat`, `mju_mulQuat`, `mju_rotVecQuat`).

## Next

Episode 10 is about `/clock` and simulation time.
