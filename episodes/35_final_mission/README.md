# Episode 35. The final mission

One cup to each consult table, as one plan from start to end. Then a look back at the course.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
./scripts/robotworld start rviz:=false
```

## 2. Check the plan, then run it

Terminal 2:

```bash
./scripts/robotworld mission --dry pick:cup_pink@drinks place:@consult_2 pick:cup_blue@drinks place:@consult_1
./scripts/robotworld mission pick:cup_pink@drinks place:@consult_2 pick:cup_blue@drinks place:@consult_1
```

Four steps are written; the check adds the drives, so the Task Manager runs eight:

| Step | What |
|---|---|
| 1, 2 | go to the drinks stand, pick up the pink cup |
| 3, 4 | go to consult table 2, put it down |
| 5, 6 | go to the drinks stand, pick up the blue cup |
| 7, 8 | go to consult table 1, put it down |

In the episode: `SUCCEEDED success=True steps_done=8/8`, 279 s,
`Put the pink cup on consult table 2. Put the blue cup on consult table 1.`
The time differs from run to run (a run without a window took 489 s).

## The course in one table

| Part | Episodes | What |
|---|---|---|
| 1. MuJoCo basics | 2 – 7 | install, MJCF, actuators and sensors, the Python API, cameras, URDF to MJCF |
| 2. MuJoCo and ROS 2 | 8 – 12 | a bridge from one step loop, `/clock`, TF and RViz, actions |
| 3. The PL-2M model | 13 – 15 | from xacro to a MuJoCo model; wheels, arms, grippers |
| 4. The booth world | 16 – 17 | from design data to a booth; wall graphics and people |
| 5. Driving | 18 – 22 | odometry, lidar, SLAM, Nav2 |
| 6. Arms | 23 – 26 | MoveIt, pose goals, straight paths, the planning scene |
| 7. Driving and arms | 27 – 32 | pick, place, docking, carrying; finding cups with the camera |
| 8. Missions | 33 – 35 | the Task Manager, the web page, the final mission |

## Limits

- Where a cup is, which arm takes it, where a table has a free slot and whether a pick or place
  worked: all of this uses what the simulator knows. Finding the cups with the camera is shown in
  episodes 31 and 32 only and is not part of the missions.
- The course has no person detector and no language model.
- It does not work every time. Seen failures: `No IK solution` when the same mission is repeated,
  `no free slot on consult_1 reachable by the right arm` for a second cup on consult table 1,
  and `Nav2 timed out` once.
- Everything is simulation. Nothing here was run on a real robot.

Stop the launch with Ctrl+C in terminal 1.
