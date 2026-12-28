# Episode 23. MoveIt: the parts

In episode 15 the arms got joint angles directly. To bring a hand somewhere you need the angles for it
(inverse kinematics) and a way there that touches nothing. That is what MoveIt does. This episode starts
it, looks at what it is made of and moves the arms from RViz.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld moveit
```

MuJoCo, MoveIt and RViz start (no Nav2). RViz has a `MotionPlanning` panel on the left; the robot it
draws is what MoveIt knows from `/joint_states`. The one that really moves is in the MuJoCo viewer.

## 2. What MoveIt reads

All of it is in `src/mobile_openarm_moveit_config/config`:

| File | What |
|---|---|
| the URDF of episode 13 | shape and joints of the robot |
| `mobile_openarm.srdf` | planning groups, named poses, link pairs left out of the collision check |
| `kinematics.yaml` | how inverse kinematics is solved (KDL) |
| `ompl_planning.yaml` | how a path is searched (OMPL) |
| `joint_limits.yaml` | speed and acceleration limits |
| `moveit_controllers.yaml` | which action a planned path is sent to |

## 3. Nodes and actions

Terminal 2:

```bash
ros2 node list
ros2 action list
```

`/move_group` is the node that does the work. `/warehouse_planning_scene` tells MoveIt about tables and
other obstacles (episode 26).

```
/execute_trajectory
/left_gripper_controller/gripper_cmd
/left_joint_trajectory_controller/follow_joint_trajectory
/move_action
/right_gripper_controller/gripper_cmd
/right_joint_trajectory_controller/follow_joint_trajectory
```

`/move_action` and `/execute_trajectory` belong to `move_group`: requests to plan and to execute arrive
there. The other four are the actions of the bridge (episode 15). MoveIt sends the path it found to
them; that is all "connecting the controllers" means.

## 4. Plan and execute in RViz

In the `Planning` tab:

1. `Planning Group`: five groups: `left_arm`, `right_arm` (seven joints each), `left_gripper`,
   `right_gripper`, `both_arms`. Choose `right_arm`.
2. `Goal State`: the named poses of the SRDF: `home`, `hands_up`, `carry`, `transport`, `ready`.
   Choose `hands_up`.
3. `Plan`: the path is shown in the picture, the robot has not moved yet.
4. `Execute`: the right arm of the robot in MuJoCo goes up (slowly: `Velocity Scaling` is 0.10).

Then choose `left_arm`, `hands_up` again and press `Plan & Execute`.

`both_arms` has no named poses of its own in the list. From a terminal both arms go back to the driving
pose in one plan:

```bash
./scripts/robotworld arm both transport
```

```
MoveIt both_arms/transport: status=4, error_code=1
```

`status=4` is a succeeded action, `error_code=1` is MoveIt's SUCCESS. The code of this command is read
in episode 24-1.

Stop the launch with Ctrl+C in terminal 1.
