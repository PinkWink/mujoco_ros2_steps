# Episode 24. Moving to a goal pose

There are two ways to tell MoveIt where an arm should go: the joint angles, or the place of the hand.
This episode uses a small Python example for both and looks at inverse kinematics (IK), which sits
between them.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld moveit rviz:=false
```

## 2. Where the hands are, and a joint goal

Terminal 2:

```bash
python lessons/05_moveit/ee_control.py where
```

```
left  TCP: x=0.375 y=+0.153 z=0.549   (shoulder y=+0.093)
right TCP: x=0.375 y=-0.153 z=0.549   (shoulder y=-0.093)
```

The TCP is the point between the two fingers. The numbers are in `base_footprint`: x forward, y to the
left, z up, in metres.

```bash
python lessons/05_moveit/ee_control.py named both ready
```

A named pose of the SRDF is a joint goal: the seven angles are the goal, MoveIt only has to find a path
from the present angles to them that touches nothing.

## 3. IK only

```bash
python lessons/05_moveit/ee_control.py ik left 0.45 0.20 0.95
```

Seven joint angles are printed and the arm does not move. Only three numbers are needed because the
example fixes the orientation of the hand: fingers forward and horizontal.

With seven joints the same pose of the hand can be reached by more than one shape of the arm, so the
angles you get can differ from run to run and from the video.

## 4. A pose goal

```bash
python lessons/05_moveit/ee_control.py pose left 0.45 0.20 0.95
python lessons/05_moveit/ee_control.py where
```

```
left: plan to TCP (0.45, 0.2, 0.95) (forward horizontal grasp)
   reached x=0.450 y=+0.202 z=0.951, error 1.8 mm
```

A pose goal is IK followed by a joint goal. The plan is made in the space of the joint angles, so the
hand does not travel on a straight line; that comes in episode 25.

A place the arm cannot reach fails before anything moves:

```bash
python lessons/05_moveit/ee_control.py pose left 0.90 0.20 0.95
```

```
error: No IK solution for left arm at (0.90, 0.20, 0.95)
```

Back to the driving pose:

```bash
python lessons/05_moveit/ee_control.py named both transport
```

Stop the launch with Ctrl+C in terminal 1.

## 5. Reading the code (episodes 24-1 and 24-2)

| Episode | File | Lines | What |
|---|---|---|---|
| 24-1 | `src/mobile_openarm_moveit_config/launch/moveit.launch.py` | 57 | how MoveIt is started |
| 24-1 | `src/mobile_openarm_moveit_config/mobile_openarm_moveit_config/joint_goal.py` | 88 | the smallest MoveIt client (`./scripts/robotworld arm`) |
| 24-2 | `src/warehouse_skills/warehouse_skills/moveit_client.py` | 1 – 141 | poses and IK |

From 24-1:

- MoveIt has no configuration files of its own at run time: `config.py` reads the URDF, the SRDF and
  the yaml files into one dictionary and `move_group` (and RViz) get it as ROS parameters.
- A client sends a `MoveGroup` goal to `/move_action`: the group name, limits for planning (8 s, 5
  attempts, 30 % speed) and the goal as constraints. A joint goal is one `JointConstraint` per joint
  (the value, ± 0.01 rad).
- `both` puts the constraints of both arms into one goal for the group `both_arms`; that is why
  `both_arms` needs no named poses of its own.
- Success needs two things: the action status 4 (SUCCEEDED) and MoveIt's `error_code` 1 (SUCCESS).

From 24-2:

- A pose is a position and an orientation. The orientation is built from the three axes of the hand
  (`quat_from_axes`); `GRASP_FORWARD` points the approach axis of the hand forward (+x) and the closing
  axis of the fingers to the left (+y). `make_pose(xyz)` puts the two together.
- `MoveItClient` takes a node and opens what it needs on it: `/joint_states`, the services
  `/compute_ik`, `/compute_cartesian_path`, `/apply_planning_scene` and the actions `/move_action`,
  `/execute_trajectory` and one gripper action per arm.
- `ik_solutions` asks `/compute_ik` several times (12 times from the present joint angles, 3 times from
  every extra seed), keeps the answers that differ by more than 0.05 rad in some joint and sorts them by
  distance from the present angles. `solve_ik` takes the first, the one that moves the arm least, and
  raises `No IK solution` when there is none.
