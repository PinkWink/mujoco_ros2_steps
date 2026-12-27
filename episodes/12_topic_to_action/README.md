# Episode 12. Taking commands: from a topic to an action

A topic carries a value and nothing comes back: the sender cannot tell whether the command arrived, was
accepted, or was carried out. An action answers three times.

| | When | What |
|---|---|---|
| goal | at once | accepted or rejected |
| feedback | while it runs | where the joints should be, where they are, the error |
| result | at the end | success, or why not |

`FollowJointTrajectory` is the action ROS 2 uses to move an arm (MoveIt sends it). Its goal is a trajectory:
points with joint angles and the time from the start at which they have to be reached. The receiver fills in
the motion between the points.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. The limit of a topic

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
python lessons/01_mujoco_ros2/action_bridge.py --viewer
```

Terminal 2:

```bash
ros2 topic pub -1 /cmd std_msgs/msg/Float64MultiArray "{data: [0.6]}"      # one value for two joints
```

The sender only sees `publishing #1`. The warning `/cmd ignored: need 2 finite values, got [0.6]` appears in
the terminal of the bridge and nowhere else.

## 2. A goal

```bash
ros2 action list -t
ros2 action send_goal --feedback /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: [joint1, joint2], points: [{positions: [0.6, 1.5], time_from_start: {sec: 3}}]}}"
```

The arm bends smoothly over 3 seconds (a `/cmd` message makes it jump). Feedback scrolls by, and the output
ends with

```
Result:
    error_code: 0
Goal finished with status: SUCCEEDED
```

## 3. A goal that is rejected

```bash
ros2 action send_goal /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: [joint1, joint2], points: [{positions: [3.0, 0.0], time_from_start: {sec: 2}}]}}"
# Goal was rejected.
```

The bridge logs the reason: `goal rejected: joint1: 3.0 outside [-1.57, 1.57]`. The arm does not move.

## 4. Tolerances

| Tolerance | Meaning | Default of this example |
|---|---|---|
| path | on the way: abort when a joint is further than this from where it should be | 0.35 rad |
| goal | at the end: every joint must be this close to the last point | 0.05 rad |
| goal time | time allowed after the end of the trajectory to get there | 2 s |

A goal can carry its own values:

```bash
ros2 action send_goal /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: [joint1, joint2], points: [{positions: [0.6, 1.5], time_from_start: {sec: 1}}]}, goal_tolerance: [{name: joint1, position: 0.01}]}"
```

```
Result:
    error_code: -5
error_string: did not reach the goal in time
Goal finished with status: ABORTED
```

Because of the sag of episode 4, joint 1 stops at 0.64 rad instead of 0.6. With 0.05 rad that is a success, with
0.01 rad it is not.

## The example

`lessons/01_mujoco_ros2/action_bridge.py` (153 lines) is `urdf_bridge.py` plus the action. Checking a goal and
interpolating between the points are done by `mobile_openarm_mujoco/trajectory.py`, the code of the PL-2M bridge.

## Next

Episode 12-1 reads `actions.py`, the action code of the PL-2M bridge.
