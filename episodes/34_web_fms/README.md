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

## Reading the code

`fms/server.py` (451 lines). One process: a ROS node in a background thread keeps the newest state,
Flask serves the page and that state. The browser never talks to ROS.

### Episode 34-1: state and manual driving (lines 1 – 160)

| Lines | What |
|---|---|
| 1 – 15 | how to run it, the five functions, one process |
| 17 – 48 | imports: Flask; the ROS messages and the two actions (NavigateToPose, ExecutePlan); `load_world` of the simulator package |
| 50 – 57 | the folder of the camera pictures, the latched QoS, words for the Nav2 result |
| 60 – 93 | `Fms`: the state dictionary `s`, six subscriptions, two action clients, a 0.1 s timer, the cup ledger and the mission lock |
| 96 – 109 | `put` (update under the lock); pose and standard deviation from AMCL, speed from odometry, every third point of the path |
| 111 – 121 | `on_scan`: lidar ranges to points in `map` (every third ray, closer than 8 m) |
| 123 – 135 | `on_map`: the occupancy grid as a grey PNG with size and origin; `on_cups` |
| 138 – 141 | `say`: one line of the log, at most 200 |
| 144 – 159 | `drive` and `teleop_tick`: publish the speed while requests keep coming (dead-man 0.4 s), then one zero command |

- The names and colours of the cups come from the world definition of the simulator (`load_world`), and
  their positions on the map from `/warehouse/object_poses`, the true poses the simulator publishes.
- `--host 0.0.0.0` lets every PC on the network move the robot; use it only on a network you trust.

### Episode 34-2: go, cancel, missions, camera (lines 161 – 299)

| Lines | What |
|---|---|
| 162 – 198 | `go_to`: refused while a mission runs; cancels the goal before; sends a Nav2 goal and returns at once, callbacks write `moving`, the distance left and `arrived` / `failed` / `cancelled` |
| 200 – 213 | `cancel_nav`; `cancel_all` (the Stop button and manual driving): the Nav2 goal and the goal of the mission |
| 216 – 251 | `execute_plan`: send the plan to the Task Manager and wait (in the thread of the mission); feedback becomes the step in the status and one log line per step |
| 253 – 267 | `plan_for`: pick where the ledger says the cup is, place at the chosen table; `validate_world` adds the drives, `world_state.check` compares with the ledger |
| 269 – 287 | `mission`: one at a time; afterwards the ledger is updated by the number of finished steps and the sentence of the Task Manager goes to the log |
| 289 – 298 | `set_camera`: create or remove the file `enabled` in the frame folder |

- `go_to` sends a Nav2 goal only; it does not move the arms (see the interlock note above).
- Tested without a window: Stop during the first drive of a mission ended the mission within 1 s
  (`Cancelled.`, speed 0, ledger unchanged). Stop while the arm moved to the cup ended it after 12 s
  (`Cancelled after step 1.`), and the ledger then says `the pink cup: unknown (needs checking)`;
  `plan_for` makes no plan for such a cup. The pose of the arm after that stop was not checked.
- The ledger is written from the result of the Task Manager; the cup is not looked at again.
- The camera switch is a file in a folder that the server and the simulator share on one PC.

### Episode 34-3: Flask routes and main (lines 300 – 451)

| Lines | What |
|---|---|
| 301 – 314 | `places` (the named places for the page) and `snapshot` (a copy of the state plus sim time, map version and the ledger as one line) |
| 317 – 328 | `make_app`: the Flask app, the answers `ok` / `fail`, `/` serves the page |
| 330 – 336 | `GET /api/stream`: one snapshot every 0.2 s as Server-Sent Events |
| 338 – 352 | `GET /api/static_info`, `/api/map` (size and origin), `/api/map.png` |
| 354 – 376 | `POST /api/drive`; `POST /api/goal` with a place name (aliases work) or `x, y, yaw`; 400 for missing values, 409 when `go_to` refuses |
| 378 – 393 | `POST /api/stop`; `POST /api/mission`: make the plan, start one thread for the mission, answer with the step list |
| 395 – 421 | `POST /api/camera`, `GET /api/cameras`, `GET /camera/<name>.mjpg` (one JPEG whenever the file changes) |
| 426 – 447 | `main`: ROS spins in a background thread (four threads), Flask runs in front and gets Ctrl+C |

- This is the development server that comes with Flask (the warning in the terminal says so) and there
  is no login. It is made for a classroom, not for the open network.
- A goal by alias (`{"place": "info desk"}`) was tested; the 409 answer during a mission was only read in the code.
