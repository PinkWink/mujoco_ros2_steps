# Episode 25. Straight paths and the gripper

A pose goal (episode 24) fixes where the hand ends, not how it gets there. Right above a cup that is not
good enough: the hand has to come down on a straight line. This episode moves the hand on Cartesian
paths and opens and closes the gripper.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld moveit rviz:=false
```

## 2. Straight down, straight forward

Terminal 2:

```bash
python lessons/05_moveit/ee_control.py pose left 0.45 0.20 0.95
python lessons/05_moveit/ee_control.py cartesian left 0 0 -0.10
python lessons/05_moveit/ee_control.py cartesian left 0.10 0 0
```

```
left: straight line from (0.450, +0.200, 0.950) by (0.0, 0.0, -0.1)
   followed 100 %, now x=0.450 y=+0.200 z=0.851
```

The three numbers of `cartesian` are how far to move from where the hand is now (metres, in
`base_footprint`). MoveIt (`/compute_cartesian_path`) cuts the line into points 1 cm apart and solves IK
for one after the other, each close to the one before. Where it cannot go on (the arm is stretched out,
a joint is at its limit, something is in the way) it stops, and the answer says which fraction of the
line it covers.

## 3. A line that is too long

```bash
python lessons/05_moveit/ee_control.py cartesian left 0 0 -0.60
```

```
error: Cartesian path covers only 8% (error_code=1)
```

The arm does not move. The client refuses a path that covers less than 90 % of the line
(`cartesian_min_fraction`): better not to start than to stop halfway.

## 4. The gripper

```bash
python lessons/05_moveit/ee_control.py gripper left close
python lessons/05_moveit/ee_control.py gripper left open
```

```
left gripper close: finger at 11.3 mm (stalled=False, reached=True)
left gripper open: finger at 44.8 mm (stalled=False, reached=True)
```

`close` of the example goes to 12 mm, not all the way. `reached` says the finger got to the position
that was asked for, `stalled` that something stopped it before. With nothing in the hand it is
`reached`; with a cup it is the other way round (episode 27).

## 5. Up again and back

```bash
python lessons/05_moveit/ee_control.py cartesian left 0 0 0.10
python lessons/05_moveit/ee_control.py named both transport
```

Down, close, up: these three are the skeleton of picking something up.

Stop the launch with Ctrl+C in terminal 1.

## 6. Reading the code (episode 25-1)

| Episode | File | Lines | What |
|---|---|---|---|
| 25-1 | `src/warehouse_skills/warehouse_skills/moveit_client.py` | 142 – 300 | moving: joints, straight lines, gripper, attach |

- `move_joints` is the base of every motion: a `MoveGroup` goal with one `JointConstraint` per joint,
  ± 0.001 rad (ten times tighter than `joint_goal.py`, because 0.01 rad per joint is several
  millimetres at the hand). `move_named` and `move_pose` only find the angles and call it.
- When MoveIt answers `CONTROL_FAILED` the goal is sent once more after 1.5 s: the bridge refuses arm
  trajectories while the base is still moving.
- A straight line is planned (`plan_cartesian`) and executed (`move_cartesian`, through
  `/execute_trajectory`) in two steps, so the code knows whether a line is possible before anything
  moves.
- `move_pose_then_cartesian` uses that: for every IK solution of the pose it plans the line from there
  and takes a solution from which the line (and what follows: lifting, retreating) goes through. This is
  what picking and placing are built on (episodes 27 and 28).
- `attach` tells MoveIt about the object in the hand: a box fixed to the hand link, with `touch_links`
  for the hand and the fingers that may touch it. From then on plans keep the object away from
  everything else too. `detach` removes it after placing.
