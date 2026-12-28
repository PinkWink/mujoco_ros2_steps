# Episode 20. SLAM: a map of the booth

A lidar sees only what is visible from where the robot stands (episode 19). Putting together what it sees
from many places gives a map. Nav2 (episode 21) plans its paths on such a map.

SLAM does two things at once: it builds the map and finds the robot's place in it. Here `slam_toolbox`
takes `/scan` and the odometry transform and publishes `/map` and the transform `map → odom`.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
./scripts/robotworld slam
```

The viewer and RViz open. RViz draws the map as it grows: light grey is free, black is occupied, the dark
colour is unknown. At first there is only what the lidar sees from the start; behind furniture and people
the map has shadows.

## 2. Drive

Terminal 2:

```bash
ros2 topic pub -r 10 -t 140 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.5}}"    # turn on the spot
ros2 topic pub -r 10 -t 50 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"      # 1 m forward
ros2 topic pub -r 10 -t 140 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.5}}"
```

Or drive with `./scripts/robotworld teleop` (episode 18). The shadows shrink when the robot looks from
another place: a good map needs many viewpoints. Places the robot never looks into stay unknown.

## 3. Save

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_booth
ls -l ~/my_booth.*
cat ~/my_booth.yaml
```

| File | What |
|---|---|
| `my_booth.pgm` | the picture: white free, black occupied, grey unknown |
| `my_booth.yaml` | how to read it: `resolution` 0.05 m per pixel, `origin` = map coordinates of the lower left corner, the two thresholds |

The repository already has two maps: `lessons/03_slam/my_booth.*` (made like this) and
`src/mobile_openarm_navigation/maps/booth.*` (made from the design data; Nav2 uses it by default).

This map is cleaner than a real one: the lidar has no noise and the people in the booth stand still. In a
real hall, people walking by leave smears.

## 4. The correction

```bash
ros2 run tf2_ros tf2_echo map odom
```

About a centimetre and no rotation: the odometry of this simulation hardly drifts. When the wheels slip
(episode 18), `slam_toolbox` matches the scan to the map and puts the difference into this transform, so
the robot's place in `map` is right again. Odometry is left as it is, and a correction is put in front
of it: `map → odom → base_footprint`.

Stop the launch with Ctrl+C in terminal 1.

## 5. Reading the settings: slam.yaml (episode 20-1)

`src/mobile_openarm_navigation/config/slam.yaml`, 32 lines.

| Lines | What |
|---|---|
| 1 – 14 | the frame of a ROS 2 parameter file, the Ceres solver, `mode: mapping`, the frame names (`odom`, `map`, `base_footprint`) and the scan topic |
| 15 – 24 | cell size (`resolution` 0.05 m), lidar range, when a scan is added (after 5 cm or 0.05 rad), how often the transform (50 Hz) and the map picture (1 s) are published |
| 25 – 32 | scan matching, loop closing, when a cell counts as occupied |

Where to look first: if the map is twisted, the frame names and `use_scan_matching`; if it is coarse,
`resolution`.
