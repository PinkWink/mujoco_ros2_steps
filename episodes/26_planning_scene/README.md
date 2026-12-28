# Episode 26. The planning scene

So far the arms moved in free space and MoveIt only kept the robot from touching itself. In front of a
table the table has to be avoided too. What MoveIt knows about the surroundings is the planning scene.
This episode looks into it, lets the table stop a path, and puts an object into the hand.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start everything

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld start
```

Nav2 and MoveIt start together. Zoom out in RViz: the green shapes are the obstacles MoveIt knows.

## 2. What is in the scene

Terminal 2:

```bash
python lessons/05_moveit/scene_check.py list
```

```
world objects: 12 (frame odom)
   consult_1_chair    box      0.50 x 0.50 x 0.90
   ...
   cup_blue           box      0.05 x 0.05 x 0.09
   drink_stand        box      0.62 x 0.42 x 0.75
   pillar             box      0.24 x 0.90 x 3.00
   warehouse_floor    box      24.00 x 18.00 x 0.10
attached to the robot: 0
```

Boxes and cylinders only: simple shapes keep collision checks fast. People and walls are not in it,
only what an arm could reach.

**Where this comes from.** The node `warehouse_planning_scene` fills the scene. The furniture comes from
the world file of the booth, the cups from poses the simulator publishes (`/warehouse/object_poses`).
A real robot has no such source: it has to see the objects with a camera or have them measured
beforehand. In this course the cups are found with a camera from episode 31 on.

## 3. To the drinks stand

```bash
./scripts/robotworld goal 7.65 -2.30 1.5708
```

Half a metre closer than in episode 22, so that the arm reaches over the stand.

## 4. The table stops a straight path

```bash
python lessons/05_moveit/ee_control.py pose left 0.60 0.25 0.95
python lessons/05_moveit/ee_control.py cartesian left 0 0 -0.30
```

```
error: Cartesian path covers only 42% (error_code=1)
```

The top of the stand is at 0.75 m. The line would go into it, so MoveIt stops before, and the client
does not move at all. Ten centimetres are fine:

```bash
python lessons/05_moveit/ee_control.py cartesian left 0 0 -0.10
python lessons/05_moveit/ee_control.py cartesian left 0 0 0.10
```

If `pose` answers `MoveIt joint motion failed (error_code=-2)`, the planner did not find a path in its
time this once: run the same command again.

## 5. Something in the hand

```bash
python lessons/05_moveit/scene_check.py attach left
python lessons/05_moveit/scene_check.py list
python lessons/05_moveit/ee_control.py cartesian left 0 0 -0.10
```

```
attached to the robot: 1
   demo_box           on openarm_left_hand, may touch 4 links
...
error: Cartesian path covers only 18% (error_code=1)
```

`attach` puts a box of 5 x 5 x 20 cm into the left hand, in MoveIt only (nothing appears in MuJoCo).
The same 10 cm that worked a moment ago are refused now: the bottom of the box would reach the stand
first. Without attaching what the hand holds, MoveIt would plan paths that knock the cup against the
table.

```bash
python lessons/05_moveit/scene_check.py detach left
python lessons/05_moveit/ee_control.py named both transport
```

Stop the launch with Ctrl+C in terminal 1.

## 6. Reading the code (episode 26-1)

| Episode | File | Lines | What |
|---|---|---|---|
| 26-1 | `src/mobile_openarm_moveit_config/mobile_openarm_moveit_config/scene.py` | 144 | the node that fills the planning scene |

- Every 0.5 s the node sends the obstacles to MoveIt through `/apply_planning_scene`: the furniture and
  the floor from the world file, the cups from the poses the simulator publishes.
- MoveIt believes the robot is where odometry says, in the `odom` frame. When odometry has drifted, an
  obstacle at its true place would be at the wrong distance from the robot. So every obstacle is moved
  with the same transform that takes the true pose of the robot to its odometry pose
  (`angle`, `dx`, `dy`): seen from the robot, the obstacles are then where they really are.
- An object that was attached to a hand is removed from the world once (`remove_once`) and no longer
  mirrored, so that MoveIt holds it only once.
- The node depends on `/ground_truth` and `/warehouse/object_poses`, which only a simulator can give.
  On a real robot the furniture would be measured beforehand, the cups found with a camera
  (episode 31 on) and the drift corrected by localization or markers (episode 29).
