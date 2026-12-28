# Episode 21. Nav2: to the goal by itself

So far every velocity command was sent by hand. With Nav2 only the goal is given: finding a path,
following it and going around what is in the way is done by Nav2, the standard navigation stack of ROS 2.

| Job | Who | How |
|---|---|---|
| where am I | AMCL | matches the lidar to the map |
| where may I not go | costmaps (global, local) | obstacles grown by the size of the robot |
| which way | planner | a path on the costmap |
| follow it | controller | publishes `/cmd_vel` |

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
./scripts/robotworld nav moveit:=false
```

Many nodes start; give it half a minute. RViz shows the map of the booth that is in the repository
(`src/mobile_openarm_navigation/maps/booth.yaml`, black = walls and furniture) and, in colour, the
costmaps. People are not on the map, the lidar puts them into the costmap.

## 2. A goal

Terminal 2:

```bash
./scripts/robotworld goal 7.65 -2.82 1.5708        # in front of the drinks stand
./scripts/robotworld goal 4.96 -1.90 0.0           # in front of consult table 1
```

`x y yaw` in booth coordinates (episode 16). A green line appears in RViz, the path of the planner, and
the robot follows it. The command prints `NavigateToPose result: status=4 (SUCCEEDED=4)`: the goal is an
action, like the arm trajectory of episode 12.

A goal inside furniture is aborted (status 6). The two goals above are the `base_goal` values of the
stations in `src/mobile_openarm_mujoco/worlds/booth.yaml`.

## 3. Where is it really

```bash
ros2 topic echo /amcl_pose --once --field pose.pose.position      # what Nav2 believes
ros2 topic echo /ground_truth --once --field pose.position       # the true pose (simulator only)
ros2 node list
```

In the video the two differ by 9 cm in y. Nav2 reports success by its own estimate. That is fine for
driving and too much for picking a cup from a table: docking with markers (episode 29) closes that gap.

Stop the launch with Ctrl+C in terminal 1.

## 4. Reading the settings (episodes 21-1 to 21-3)

| Episode | File | Lines | What |
|---|---|---|---|
| 21-1 | `src/mobile_openarm_navigation/config/nav2.yaml` | 1 – 126 | `amcl`, `bt_navigator`, `controller_server` (RotationShim + DWB, the critics) |
| 21-2 | `nav2.yaml` | 127 – 266 | `local_costmap`, `global_costmap`, `planner_server`, smoother, behaviors, map server |
| 21-3 | `src/mobile_openarm_navigation/launch/navigation.launch.py` | 1 – 116 | which nodes start in which mode, the lifecycle manager |

Things worth remembering:

- AMCL is a particle filter (500 … 2000 particles, 90 of the 360 beams). Its initial pose in the yaml is
  replaced by the launch file with the pose the robot starts at.
- Arrived means within 8 cm and 0.15 rad of the goal (`goal_checker`). The check is stateful: once the
  position is inside, only the heading is checked while the robot turns.
- The controller is two plugins: RotationShim turns on the spot until the robot faces along the path,
  then DWB samples 15 × 30 velocities, simulates each for 1.7 s and scores them with seven critics.
- A parameter with a name that does not match anything is ignored without an error (see the comment
  above `ObstacleFootprint.scale`).
- The local costmap is a 5 × 5 m window in `odom` that moves with the robot; the global one covers the
  map in `map`. Obstacles are marked and cleared from `/scan` and inflated by 0.55 m around a
  0.76 × 0.64 m footprint. The costmap knows only what the lidar sees at 0.24 m: not a table top, not an
  arm that is stretched out.
- `parameters=[yaml, {...}]`: the dictionary after the file overrides values of the file
  (`initial_pose`, `yaml_filename`, the behavior tree).
- Nav2 nodes are lifecycle nodes. The lifecycle manager configures and activates them in order; that is
  the half minute at the start.
