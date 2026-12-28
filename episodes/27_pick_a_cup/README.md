# Episode 27. Picking a cup

Part 7 puts driving and the arms together. With what part 6 showed, a cup can be picked up: bring the
hand behind the cup, go to it on a straight line, close the gripper, lift. This episode runs that once
and reads what happened in every step.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start in front of the drinks stand

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld start spawn:=drinks rviz:=false
```

`spawn:=drinks` puts the robot one metre in front of the drinks stand. Three cups stand on it: pink,
blue, yellow.

## 2. Pick the pink cup

Terminal 2:

```bash
python lessons/06_pick_place/pick_then_place.py pink --only pick
```

The example sends a goal to the action `/pick_place` and prints the feedback:

```
   [ 11.9s dock          ] docked: plane dx=0.430, axis dy=-0.001 (lateral residual -0.001)
   [ 11.9s locate        ] cup_pink at dx=0.513 dy=+0.150 z=0.795
   [ 12.0s pre_grasp     ] planning to pre-grasp (-0.10 m behind the object)
   [ 20.4s pre_grasp     ] at pre-grasp
   [ 20.4s grasp         ] approaching
   [ 23.9s grasp         ] holding at 27.0 mm per finger
   [ 24.5s lift          ] lifting
   [ 28.1s lift          ] retreated
   [ 28.1s carry         ] carry pose with object
<< SUCCEEDED success=True phase_reached=done 40s: cup_pink held in the left hand, 0.089 m above the table
```

| Step | What happens |
|---|---|
| `dock` | the robot moves up to the stand, guided by the two markers on its front (episode 29) |
| `locate` | where the cup is, seen from the robot |
| `pre_grasp` | a pose goal: the hand 10 cm behind the cup (episode 24) |
| `grasp` | a straight line to the cup, then the gripper closes (episode 25) |
| `lift`, `carry` | up, back, and in to the carry pose; the hand keeps its orientation, so the cup stays upright |

**Where the cup position comes from.** `locate` uses the position the simulator knows, not a camera.
From episode 31 on a camera finds the cup.

**How the robot knows it holds the cup.** The gripper was told to close to 12 mm and stopped at 27 mm:
the cup is in the way. A finger that stops between 16 and 28 mm counts as holding; one that closes all
the way has missed.

## 3. The planning scene

```bash
python lessons/05_moveit/scene_check.py list
```

```
world objects: 11 (frame odom)
...
attached to the robot: 1
   cup_pink           on openarm_left_hand, may touch 4 links
```

The cup left the world objects and is attached to the hand: what episode 26 showed with a box happened
with a real cup.

Leave everything running for episode 28.

## 4. Reading the code (episode 27-1)

| Episode | File | Lines | What |
|---|---|---|---|
| 27-1 | `src/warehouse_skills/warehouse_skills/locate.py` | 114 | where an object is, seen from the robot |

- Both locators return the same thing: `(dx, dy, dz)` in `base_footprint` (forward, left, height). The
  skill does not care where the numbers come from, so the source can be exchanged.
- `RobotPose.relative` turns a point of the world into robot coordinates: subtract the position of the
  robot, then rotate back by its heading.
- `TruthLocator` uses `/ground_truth` and `/warehouse/object_poses`: what the simulator knows. This is
  what episodes 27 and 28 run with (`locate:=truth`, the default).
- `VisionLocator` takes the detections of the camera (episode 31 on). They arrive in map coordinates
  that were made with the AMCL transform, so they are brought back to the robot with the same
  transform: the localization error cancels and only the camera error is left. It waits for a picture
  taken after the call, so that a picture from before docking is not used.
