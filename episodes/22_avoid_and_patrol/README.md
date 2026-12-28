# Episode 22. Avoiding obstacles, and a round of the booth

In episode 21 Nav2 went around what is on the map. Now it has to avoid something that is not: a person
who stands on the way, then one who walks across it. After that the robot visits places by name.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start with one more person

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld nav moveit:=false actors:=$PWD/src/mobile_openarm_mujoco/worlds/actors_avoid.yaml
```

The visitor of episode 17 stands in the aisle outside the booth.

## 2. A person standing on the way

Terminal 2:

```bash
ros2 service call /warehouse/set_actor warehouse_interfaces/srv/SetActor \
  "{name: visitor_standing, operation: teleport, pose: {position: {x: 6.6, y: -3.0}, orientation: {w: 1.0}}}"
./scripts/robotworld goal 7.65 -2.82 1.5708
```

The visitor appears 1.3 m in front of the robot. In RViz a new blob appears in the costmap: the lidar
sees the legs and the obstacle layer marks them. The path is drawn around the visitor and the goal
succeeds.

## 3. A person walking across

```bash
ros2 service call /warehouse/set_actor warehouse_interfaces/srv/SetActor \
  "{name: visitor_standing, operation: set_path, waypoints: [{x: 6.3, y: -2.5}, {x: 6.3, y: -3.9}], speed: 0.3}"
./scripts/robotworld goal 5.28 -3.22 0.0
```

The blob in the costmap moves with the visitor and the cells behind are cleared. The robot slows down or
stops when the visitor is in front of it, goes on when the way is free, and plans again when it is
blocked. It takes longer than without the visitor and still succeeds.

Keep in mind what this visitor is: a shape without contact. If the robot failed to avoid it they would
pass through each other, nothing would bump. And the only thing the robot avoids with is the lidar: what
is not in its plane at 0.24 m does not get into the costmap.

## 4. Places by name

`src/warehouse_lecture/worlds/locations.yaml` gives 12 places of the booth a name and a pose to stand
at (`base_goal: [x, y, yaw]`): `home`, `drinks`, `consult_1`, `consult_2`, `info`, `table_a`, `table_b`,
`pharmacy`, `classroom_1`, `classroom_2`, `entrance`, `pole`.

```bash
python lessons/04_navigation/patrol.py
python lessons/04_navigation/patrol.py --route info,home --loops 2
```

```
patrol: 5 stops: entrance → classroom_1 → pharmacy → info → home
  1/5 entrance       15.5 s   AMCL error 0.020 m   odom error 0.001 m
  2/5 classroom_1    13.0 s   AMCL error 0.049 m   odom error 0.003 m
  ...
patrol: done (patrol done: 5 places, 105 s)
```

At every stop it compares where the robot really is (`/ground_truth`, simulator only) with what AMCL and
odometry believe. Here odometry is the better one, because the wheels of the simulation are ideal. On a
real robot it is the other way round: odometry drifts further and further, AMCL stays within a few
centimetres.

Stop the launch with Ctrl+C in terminal 1.

## 5. Reading the code (episode 22-1)

| Episode | File | Lines | What |
|---|---|---|---|
| 22-1 | `src/warehouse_skills/warehouse_skills/nav_client.py` | 1 – 117 | `NavClient`: calling Nav2 from code, `go_to` |

Lines 118 – 340 of the file (reading markers, docking) come in episodes 29-2 and 29-3.

- `NavClient` is not a node. It takes a node and creates an action client for `/navigate_to_pose`, a
  publisher for `/cmd_vel` and two subscriptions on it, all in one `ReentrantCallbackGroup`: `go_to`
  blocks, so the answers have to come in on other threads (a `MultiThreadedExecutor`).
- `go_to(x, y, yaw)` sends the goal and waits until Nav2 is done. Only when Nav2 gives up
  (`Nav2 finished with status 6`, ABORTED) the same goal is sent once more; a rejected goal, a timeout
  (180 s) and a cancel raise at once. Sending the same pose twice is harmless.
- The heading goes into the goal as a quaternion with only `z = sin(yaw / 2)` and `w = cos(yaw / 2)`.
- Every failure is a `SkillError` (`moveit_client.py`), so the caller has one thing to catch.
