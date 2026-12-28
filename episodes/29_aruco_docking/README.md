# Episode 29. ArUco docking

In episodes 27 and 28 the robot moved up to the table before it used an arm. That last step is docking.
Where Nav2 stops is too far away and not exact enough for an arm, so the table itself becomes the
reference: two markers on its front, seen by the camera of the robot.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start and drive to the stand

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld start rviz:=false
```

Terminal 2:

```bash
./scripts/robotworld goal 7.65 -2.82 1.5708
```

Nav2 reports success within 8 cm and 0.15 rad of the goal (episode 21-1). The arm needs the robot
0.43 m in front of the table, good to a centimetre or two. At 1 m a heading error of 0.15 rad alone is
15 cm sideways.

## 2. The markers

The front of the drinks stand carries two ArUco markers (ids 0 and 1, 15 cm squares). The robot knows
their size; from how large and how skewed a square looks in the picture it gets the distance and the
direction. With two markers the direction of the table comes from the line between them, which is much
steadier than the normal of one marker.

To see what the robot sees, click into the MuJoCo viewer and press `]` eight times: the eighth camera
is `base_camera`. `Esc` goes back to the free camera.

The picture is rendered by MuJoCo: no blur, no noise, no lens distortion. A real camera is harder.

## 3. Dock

```bash
python lessons/06_pick_place/dock_only.py drinks
```

```
before
   truth   edge 1.066 m ahead, base +0.053 m left of the axis, heading +1.8 deg
   camera  edge 1.063 m ahead, base +0.098 m left of the axis, heading -0.5 deg   (markers [0, 1])
docking: stop 0.43 m in front of the marker plane
      visual dock: along=1.063 side=-0.098 lateral=-0.098 turn=+0.5deg
      ...
      blind segment +0.292 m (last fix along=0.786, side=-0.047, driven since fix 0.064)
   docked  edge 0.430 m ahead, base +0.047 m left of the axis   (last camera fix + odometry; heading not measured)
after
   truth   edge 0.431 m ahead, base +0.045 m left of the axis, heading +1.3 deg
```

- `truth` lines use the pose only the simulator knows. They are there to check the result; the docking
  does not use them.
- `camera` is the same three numbers from the two markers. The distance is good to millimetres; the
  sideways value at 1 m, from a small picture, can be several centimetres off and settles as the robot
  comes closer.
- `visual dock`: the robot drives slowly (at most 0.10 m/s) and corrects its heading from every new fix.
- `blind segment`: closer than 0.80 m the markers leave the picture. The rest is driven straight,
  measured with odometry from the last fix.
- The result: the distance is right to a millimetre or so. The few centimetres to the side are not
  removed, but known (`docked` against `truth`), and handed to the arm: that is the `dy` of the slot in
  episode 28.

Your numbers will differ from run to run; the sideways rest is usually 2 to 5 cm.

## 4. Once more

```bash
python lessons/06_pick_place/dock_only.py drinks --back
python lessons/06_pick_place/dock_only.py drinks
```

`--back` drives 0.75 m backwards, out of the dock.

Stop the launch with Ctrl+C in terminal 1.

## 5. Reading the code (episodes 29-1 to 29-3)

| Episode | File | Lines | What |
|---|---|---|---|
| 29-1 | `src/warehouse_lecture/warehouse_lecture/vision/aruco.py` | 118 | from the picture to marker poses in `base_footprint` |
| 29-2 | `src/warehouse_skills/warehouse_skills/nav_client.py` | 118 – 225 | measuring where the table is from the markers |
| 29-3 | `nav_client.py` | 226 – 340 | `dock`, and moving by odometry |

From 29-1:

- `detect` finds the four corners and the id of every marker (`detectMarkers`). The size of a marker is
  known, so `solvePnP` can say where the camera must be for the square to look like that: the position
  (`tvec`) and the orientation of the marker in the camera frame.
- `base_from_optical` is the fixed mounting of the camera on the robot; with it the pose goes from the
  camera frame to `base_footprint`. Nothing the simulator knows about the markers is used.
- The detector runs inside the simulator process (no image topics) in three steps: `prepare` takes what
  belongs to the moment of the picture, `process` computes in a worker thread, `publish` sends
  `/vision/markers` with the time the picture was taken as its stamp, so that the receiver can look up
  where the robot was at that time.

From 29-2:

- A marker value is used only when it is fresh in two ways: the message arrived a short while ago, and
  the picture was taken after a given time. On a loaded PC a picture can arrive seconds after it was
  taken and still show the robot while it was turning.
- `geometry` turns one or two marker positions into three numbers: `along` (distance to the marker
  plane), `side` (how far the robot is off the middle line of the table) and `turn` (how far to turn to
  be parallel to that line). With two markers the direction of the table edge is the line from one to
  the other; the point halfway is where the middle line meets the plane.
- `wait_markers` accepts only pictures taken after the robot stopped. If the markers are not in view it
  turns left and right to look for them, and when it sees them it stops and measures again standing
  still.

From 29-3:

- `dock` drives while both markers are in view: forward in proportion to the distance left
  (0.03 … 0.10 m/s), turning by how far it is off the middle line (divided by the distance, so stronger
  when close) plus how far it is from parallel.
- Only fixes with both markers count. One marker alone gives a direction that can be 20 degrees off at
  this picture size; a fix whose sideways value jumps by more than 8 cm is taken as a wrongly found
  corner and its sideways value is not used.
- From 0.80 m on the rest is the blind segment: turn to be parallel, then drive
  `last distance - driven since that picture - target` straight, measured with odometry at 0.06 m/s.
- `dock` returns the sideways rest instead of hiding it; the arm uses it.
- `turn` and `drive` measure with wheel odometry. Their time limits are in simulation time: with a
  wall-clock limit a slow simulator cut a 90 degree turn short.
