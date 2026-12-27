# Episode 15. Moving the joints: wheels, arms, grippers

Episode 14 moved PL-2M with the sliders of the viewer. This episode moves it through ROS 2, in the booth.

| What | How | Why |
|---|---|---|
| wheels | topic `/cmd_vel` (`geometry_msgs/msg/Twist`) | a velocity is sent all the time |
| arms | action `FollowJointTrajectory`, one per arm | a motion with an end (episode 12) |
| grippers | action `GripperCommand`, one per gripper | a position and a force limit |

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. The bridge

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld drive rviz:=false
```

The MuJoCo viewer opens with the booth and PL-2M in it. `Tab` and `Shift+Tab` fold the two panels, the
mouse wheel moves the view closer. The robot stands in its start pose `transport` (elbows at 1.2 rad).

The text on the booth walls is English. Posters and monitor screens are photos of the real booth and are
in Korean.

## 2. What is there

Terminal 2:

```bash
ros2 node list       # /mobile_openarm_mujoco (the bridge), /robot_state_publisher
ros2 action list     # two follow_joint_trajectory, two gripper_cmd
ros2 topic list
```

In: `/cmd_vel`. Out: `/joint_states`, `/odom`, `/scan`, `/tf`, `/clock`.

## 3. The wheels

```bash
ros2 topic pub -r 10 -t 50 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.12}}"     # 5 s forward
ros2 topic pub -r 10 -t 50 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.4}}"     # 5 s turning
```

The bridge sets the velocity to 0 when no command arrives for 0.5 s, so a single message only makes the
robot twitch. It also accepts `/cmd_vel` only while both arms are in one of the drive poses.

```bash
ros2 topic echo /odom --once --field pose.pose.position        # x: 0.63
ros2 topic echo /ground_truth --once --field pose.position     # x: 5.93, y: -3.20
```

`/odom` is computed from the wheel angles and starts at 0. `/ground_truth` is the true pose in the
simulator (the robot started at x 5.3): a real robot does not have it.

## 4. An arm

```bash
ros2 action send_goal /right_joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: [openarm_right_joint1, openarm_right_joint2, openarm_right_joint3, openarm_right_joint4, openarm_right_joint5, openarm_right_joint6, openarm_right_joint7], points: [{positions: [0, 0, 0, 2.0, 0, 0, 0], time_from_start: {sec: 4}}]}}"
```

The right elbow bends to 2.0 rad in 4 seconds. `error_code: 0`, `SUCCEEDED`.

## 5. A gripper

```bash
ros2 action send_goal /right_gripper_controller/gripper_cmd control_msgs/action/GripperCommand \
  "{command: {position: 0.04, max_effort: 20.0}}"
```

```
Result:
    position: 0.0408
effort: -7.66
stalled: false
reached_goal: true
```

The gripper opens from 0.025 m to 0.04 m. When it closes on a cup it cannot reach the position and the
result says `stalled: true` instead: that is how the sender knows it holds something.

Stop the launch with Ctrl+C in terminal 1.

## 6. Reading the code: bridge.py (episodes 15-1 to 15-4)

`src/mobile_openarm_mujoco/mobile_openarm_mujoco/bridge.py`, 447 lines.

| Episode | Lines | What |
|---|---|---|
| 15-1 | 1 – 135 | `Bridge`: subscribers, publishers, the action servers, `receive_command`, `set_actor` |
| 15-2 | 136 – 236 | `advance` (one tick) and `publish_state` |
| 15-3 | 237 – 341 | the arguments of `main`, building `Physics` and the node |
| 15-4 | 342 – 447 | cameras, the viewer, the loop, shutting down |

One tick of the loop (100 Hz):

1. `rclpy.spin_once` up to 8 times: velocity commands and action goals come in
2. `advance()`: `controllers.update()` → may the base drive? → `physics.step()` → `/clock`
3. every 2nd tick `publish_state()`: `/odom`, TF `odom → base_footprint`, `/joint_states`, `/ground_truth`
4. every 10th tick: `/scan`, the object poses, the actors
5. cameras (only with a camera handler), `viewer.sync()` every 3rd tick, sleep until the deadline

The base drives only when no arm goal is running, both arms are in a drive pose and the last command is
younger than 0.5 s.

Camera images are not published as topics: a handler (a Python function or class given with
`--camera-handler`) receives them inside the bridge process.

Most arguments are set by the launch file from `sim_config.yaml` in the workspace root (`profile: high`
or `low`, `viewer`, `rviz`, ...). On a slow PC try `profile: low`.
