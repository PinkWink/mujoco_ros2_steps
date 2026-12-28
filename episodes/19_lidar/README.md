# Episode 19. Lidar

Odometry cannot repair itself (episode 18). To repair it the robot has to look outside, and its eye for
that is the lidar.

The lidar of this simulation is an imitation: 360 MuJoCo rays in one horizontal plane about 0.24 m above
the floor, one per degree, 0.05 … 20 m, 10 times a second. No noise, no intensities: an ideal sensor.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Viewer and RViz side by side

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
./scripts/robotworld drive
```

This time RViz opens too: a top view with the robot model and white dots. Every dot is one ray: the
distance the lidar measured in that direction. Rows of dots are walls and the sides of furniture, small
arcs are table posts and legs.

## 2. The message

Terminal 2:

```bash
ros2 topic echo /scan --once --no-arr
ros2 topic hz /scan
```

| Field | Value |
|---|---|
| `frame_id` | `laser_link` |
| `angle_min`, `angle_increment` | -π, 0.01745 rad (1°) |
| `range_min`, `range_max` | 0.05, 20.0 m |
| `ranges` | 360 distances; `inf` outside the range |
| `intensities` | empty |

`hz` may show less than 10: it measures with the PC clock, the bridge publishes every 0.1 s of simulation
time. 8.7 Hz means the simulation runs at 0.87 of real time.

## 3. Move

```bash
ros2 topic pub -r 10 -t 60 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.5}}"
ros2 topic pub -r 10 -t 40 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"
```

The robot model turns in RViz and the dots stay where they are: the fixed frame of RViz is `odom`, so
the scan is drawn where odometry says the robot is. Driving on, hidden places come into view and others
disappear. Putting these views together gives a map: SLAM, episode 20.

## What this lidar sees

- One plane at 0.24 m, nothing above or below it.
- A table is its post, not its top. A person is two legs. The robot believes the space under a table is
  free; that its arms can hit the table top is something the lidar cannot tell.
- One ray per degree: 5 m away the dots are about 9 cm apart, so a thin post far away may be hit by one
  ray or by none.

Stop the launch with Ctrl+C in terminal 1.
