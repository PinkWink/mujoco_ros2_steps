# Episode 34. Web FMS

The same robot, watched and commanded from a web page: the map with the robot on it, go to a place,
drive by hand, the cameras, stop, and a mission (one cup to one table). The page is small and made for
one robot; "FMS" (fleet management system) is the usual name for this kind of screen.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
./scripts/robotworld start rviz:=false
```

Terminal 2:

```bash
./scripts/robotworld fms
```

Open `http://localhost:8080` in a browser on the same PC.

## 2. The page

| Part | What it shows or does |
|---|---|
| Booth map | the map, the robot (blue square, the triangle points forward), the Nav2 path, lidar points, named places, the three cups |
| Robot status | pose (AMCL), speed, Nav2 state, mission step, where the page believes the cups are |
| Manual driving | the robot moves only while a button is held down |
| Go to a place | one button per named place: a Nav2 goal |
| Camera | off by default; head camera or base camera |
| Mission | choose a cup and a table, Run: a step list goes to the Task Manager of episode 33 |
| Stop | cancels the Nav2 goal, the mission and manual driving |

## 3. What the episode does

1. `the info desk` button: the path is drawn, the status shows the distance left, then `arrived`.
2. Camera on: head camera, base camera, off again.
3. Click on the map and drag to the left: the robot goes there and ends facing left (180 degrees).
4. Manual driving: forward, turn left, forward.
5. `the entrance`, and Stop on the way: Nav2 `cancelled`, speed 0.
6. Mission `the blue cup` to `consult table 1`: four steps (the two drives are added automatically),
   about 130 s, the log ends with `Put the blue cup on consult table 1.`
7. The same mission again: refused with `the blue cup is already at consult table 1`,
   before anything is sent to the Task Manager.

## Limits

- The cup dots on the map are the true positions from the simulator (`/warehouse/object_poses`),
  not something the robot has seen.
- The `Cups` line is a ledger the page keeps from the results of its own missions. It starts again
  when the server is restarted and does not notice a cup that was moved in another way
  (for example by the command line of episode 33).
- The camera pictures are written by a handler inside the simulator process (`fms/frame_tap.py`).
  On a real robot the server would have to subscribe to image topics instead.
- The page has no login. By default it is open on this PC only (`127.0.0.1`);
  `--host 0.0.0.0` opens it to the network and was not used in the episode.
- Not shown in the episode: the W A S D keys, zooming the map with the wheel, Stop during a mission.
- A place button sends a Nav2 goal only. The base moves only while both arms are in a driving pose
  (a rule of the simulator of this course); the arms are in one after a start and after a finished mission.

Stop with Ctrl+C in terminal 2, then in terminal 1.
