# Episode 30. Carrying a cup across the booth

The pieces of the last episodes in one go: drive to the drinks stand, dock, pick the pink cup, carry it
to consult table 2, dock again and put it down. One command.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld build
./scripts/robotworld start rviz:=false
```

(`build` once, because a comment in the action definition changed.)

## 2. The action

Terminal 2:

```bash
ros2 interface show warehouse_interfaces/action/PickPlace
```

```
string object            # a name (cup_pink) or a colour (pink|blue|yellow)
string from_station      # a station name of locations.yaml
string to_station
string arm               # left | right | empty = automatic
string phase             # '' or all: everything | pick: ... | place: ...
---
bool success
string message
string phase_reached
float32 duration_s
---
string phase             # navigate_pick | locate | pre_grasp | grasp | lift | carry | navigate_place | place | retreat
float32 progress         # 0..1
string detail
```

The goal says what, from where, to where. The feedback is the line by line progress the examples of
episodes 27 to 29 printed.

## 3. Carry

```bash
python lessons/07_nav_pick_place/transport.py pink
```

or, the same action from the command line: `./scripts/robotworld pick pink drinks consult_2`.

| What happens | Seen before in |
|---|---|
| Nav2 to the pre-dock pose of the drinks stand | episodes 21, 22 |
| docking on markers 0 and 1 | episode 29 |
| locate, pre-grasp, grasp, lift | episodes 24, 25, 27 |
| carry pose (the cup is attached in the planning scene), back out, Nav2 to consult table 2 | episode 26 |
| docking on markers 4 and 5, free slot, lower, release, retreat | episode 28 |

At the end the example prints how long every phase took and how far the robot drove in it:

```
<< SUCCEEDED success=True phase_reached=done 136s: cup_pink placed at (6.14, -4.31, 0.765), 1.7 cm from the slot
   phase            start   time  driven
   navigate_pick     1.2   14.7   2.42 m
   dock             15.9    9.7   0.63 m
   pre_grasp        25.7    9.2   0.00 m
   grasp            34.9    4.1   0.00 m
   lift             39.0    3.7   0.00 m
   carry            42.7   12.7   0.81 m
   navigate_place   55.4   40.7   3.45 m
   dock             96.1    9.0   0.57 m
   place           105.1    9.8   0.00 m
   retreat         114.9   20.7   0.79 m
   total                   135.5   8.67 m
```

Most of the time is driving; the accuracy comes from docking and the arm. Your times depend on how fast
your PC runs the simulation.

As in episodes 27 and 28, the position of the cup, the choice of a free slot and the `cm from the slot`
at the end use what the simulator knows. Episode 31 starts replacing that with a camera.

Stop the launch with Ctrl+C in terminal 1.

## 4. Reading the code (episodes 30-1 to 30-6)

| Episode | File | Lines | What |
|---|---|---|---|
| 30-1 | `src/warehouse_skills/warehouse_skills/pick_place_server.py` | 1 – 159 | places and objects: names, which arm, where to stand, where to put |
| 30-2 | `pick_place_server.py` | 160 – 293 | drive and dock, grasp, place |
| 30-3 | `pick_place_server.py` | 294 – 473 | one action from start to end, recovering from a failure |
| 30-4 | `src/mobile_openarm_bringup/launch/warehouse.launch.py` | 1 – 105 | reading the settings |
| 30-5 | `warehouse.launch.py` | 106 – 252 | which nodes start, in which order |
| 30-6 | `warehouse.launch.py` | 253 – 357 | where the robot starts, all launch arguments |

From 30-1:

- The server owns one `MoveItClient`, one `NavClient` and two locators, and takes one goal at a time
  (a second one is rejected while it works).
- Every table has its own frame: the origin is the middle of the edge the robot faces, x points into
  the table, y to the left of the robot. So the same code works for a table in any direction.
- An object can be named (`cup_pink`) or given by its colour (`pink`); a place by its name or an alias
  of `locations.yaml`.
- The arm is the one on the side of the object. The robot docks on the middle line unless the object
  is more than 25 cm off it. The slot is the first free one on the side of the arm.
- Which arm and which slot are decided from the object positions the simulator knows, also when
  `locate` is set to `vision`.

From 30-2:

- `navigate_and_dock`: Nav2 to the pre-dock pose, then the markers. A sideways error above 5 cm is
  removed with a side-step (turn, drive, turn back) before docking, because docking itself hardly
  reduces it; above 10 cm the skill gives up. It returns where the robot stands in the frame of the
  table, including the sideways rest.
- `grasp`: the hand goes to a point behind the cup and then straight to it. The arm configuration is
  chosen so that the straight path also continues through what comes after: lift, pull back, the carry
  point. So the cup stays upright all the way. Then the gripper closes; a finger that stops between
  16 and 28 mm holds the cup, anything else is a miss.
- `place`: the height is table top + 4 mm + half the cup + 2 cm. Behind and above the slot, over it,
  straight down, open, detach, pull back. A failed pull-back is not a failed place: the cup is already
  on the table.
- Every step has a second way when the first fails: a shorter approach, lifting only and letting the
  planner find the rest.

From 30-3:

- `do_pick` and `do_place` are the two halves; `execute` joins them, or runs one alone when the goal
  says `phase: pick` or `phase: place` (the server remembers what it holds).
- After docking the arm is chosen once more from where the cup really is relative to the robot, because
  docking leaves a few centimetres to the side.
- The hand is pulled to the carry point on a straight line, so that its orientation, and the cup, stay
  as they are. The arm ends exactly in the carry pose: the bridge only drives while the arms are in a
  driving pose.
- Every phase reports through `feedback`, which also checks for a cancel request.
- After a failure `recover` opens the gripper, detaches the cup in the planning scene, pulls the hand
  back and folds the arm, so that the next goal does not start in collision or with an arm stretched
  out.
- Whether the pick or the place succeeded is checked with the cup position the simulator knows (lifted
  more than 2 cm; within 8 cm of the slot and on the table). A real robot needs a sensor for that.

From 30-4:

- Every `./scripts/robotworld start | drive | slam | nav | moveit` runs the same launch file,
  `warehouse.launch.py`.
- Settings come in three layers: a launch argument beats `sim_config.yaml` (in the workspace root),
  which beats the defaults of the profile. The file is read again at every start, so a change needs no
  build.
- `profile: low` is the easy way for a slower PC: the robot is drawn as simple shapes, camera images
  have no shadows and RViz redraws 10 times a second.
- A wrong value stops the launch with a message that names the setting, the values it may have and the
  file.

From 30-5:

- `setup` first takes a lock file (`~/.cache/mobile_openarm/run.lock`): a second simulator would
  publish on the same topics, so a second start ends with `already running`.
- The simulator is an ordinary process, `python -m mobile_openarm_mujoco.bridge ...`, started with the
  Python of the virtual environment because that is where `mujoco` is installed. One URDF file,
  expanded from xacro at every start, is shared by the simulator, `robot_state_publisher` and MoveIt.
- When the simulator exits, the whole launch shuts down.
- On top of it, by mode and arguments: `navigation.launch.py` (unless `drive`), `moveit.launch.py`
  (when `moveit:=true`), and with both the PickPlace server and the Task Manager.
- The launch file does not wait for anything. Every node waits for what it needs itself
  (`NavClient.ready`, `MoveItClient.ready`, the lifecycle manager).

From 30-6:

- `spawn:=` takes nothing (the start pose of the world file), `X,Y,YAW`, or the name of a place in
  `locations.yaml` (its `base_goal`). The same pose is given to AMCL as its initial pose.
- The launch file (and `scripts/env.sh`) keep ROS traffic on this PC. The two yellow `[WARN] ... 
  ROS_LOCALHOST_ONLY is deprecated ...` lines every command prints come from setting the old and the
  new variables together; they are harmless.
- The arguments and their defaults:

| Argument | Default | Meaning |
|---|---|---|
| `mode` | `nav` | `drive`, `slam` or `nav` |
| `map` | the booth map of the package | the map for `nav` |
| `moveit` | `true` | start MoveIt (and its RViz) |
| `config` | empty | another settings file instead of `sim_config.yaml` |
| `profile`, `viewer`, `rviz`, `viewer_shadows`, `viewer_meshes`, `camera_shadows`, `rviz_fps` | empty | empty follows `sim_config.yaml` and the profile |
| `camera_handler` | `fms/frame_tap.py:FmsPipeline` | what processes camera pictures in the simulator; `none` turns the cameras off |
| `camera_fps`, `camera_names`, `camera_size` | empty | empty follows the settings |
| `camera_depth`, `camera_segmentation` | `true` | also render depth and per-pixel body ids |
| `actors` | empty | a file with people; `none` removes people and props |
| `skills` | `true` | start the PickPlace server |
| `locate` | `truth` | where object positions come from: `truth` (simulator) or `vision` (camera) |
| `spawn` | empty | where the robot starts |
