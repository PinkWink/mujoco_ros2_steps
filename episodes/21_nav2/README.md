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
