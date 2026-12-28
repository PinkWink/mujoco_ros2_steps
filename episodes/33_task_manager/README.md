# Episode 33. Task Manager

One layer above the PickPlace skill: give a list of steps (go, pick, place, ...) and the Task Manager
runs them in order. The list is written by hand on the command line; no language model is used.

| Who | Does what |
|---|---|
| Plan | only a list of steps (command line here, the web page in episode 34) |
| Task Manager | order, feedback, stopping, what to do when a step fails |
| Nav2, PickPlace, MoveIt | move the robot |

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
./scripts/robotworld start rviz:=false
```

The Task Manager has been part of this launch since episode 8.

## 2. The action and how to write a plan

Terminal 2:

```bash
ros2 interface show warehouse_interfaces/action/ExecutePlan
./scripts/robotworld mission --dry pick:cup_pink@drinks place:@consult_2
./scripts/robotworld mission --dry place:@consult_2
```

One step is `action[:target][@place]`. `--dry` only checks and prints the plan.

```
>> plan:
   1. Go to the drinks stand (added automatically)
   2. Pick up the pink cup at the drinks stand
   3. Go to consult table 2 (added automatically)
   4. Put it down at consult table 2
```

```
not executable: nothing is held but the plan places (a pick step is needed first)
```

## 3. Missions

```bash
./scripts/robotworld mission navigate:info
./scripts/robotworld mission pick:cup_pink@drinks place:@consult_2
```

Every line shows `[time step/total action/phase]`. The last lines are the result:

```
<< SUCCEEDED success=True steps_done=4/4 failed_step=-1 (178 s)
   spoken: Put the pink cup on consult table 2.
```

Pick and place are two separate calls of the PickPlace skill here (`phase=pick`, `phase=place`); the
Task Manager drives between them.

## 4. A step that fails

```bash
./scripts/robotworld mission navigate:home detect:person report
```

```
<< ABORTED success=False steps_done=1/3 failed_step=1 (21 s)
   spoken: Finished up to step 1, then failed: Step 2 (Look for a person) failed: the cameras do not see a person
```

The plan stops at the failed step (`failed_step` counts from 0) and later steps do not start.

**Why this one always fails here.** `detect` waits 10 s for a detection with that label on
`/vision/detections`. Nothing in this course publishes the label `person` (the person detector of the
original project needs a model file that is not in this repository), and the cup finder of episode 31
uses other labels (`parcel_<colour>`). The step is used here only to show what a failure looks like.

## Limits

- The Task Manager does not remember where the cups are. Send the same carry plan twice and the second
  one fails at the pick step, because the cup is no longer on the drinks stand. After such a failed pick
  the robot may stay close to the table; restart the launch if the next drive does not start. The web
  page of episode 34 keeps track of the cups and refuses such a plan before sending it.
- Where the cup is, which arm, the free slot and the success check use what the simulator knows, as in
  episode 30.

Stop the launch with Ctrl+C in terminal 1.

## Reading the code

`src/warehouse_lecture/warehouse_lecture/commands/task_manager.py` (199 lines).

### Episode 33-1: `execute_plan` (lines 1 – 104)

| Lines | What |
|---|---|
| 1 – 15 | the roles (plan, Task Manager, Nav2 / MoveIt) and the kinds of steps |
| 30 – 39 | `TaskManager(CommandExecutor)`: adds `held` (the name of the cup picked last) and the action server `/execute_plan`, which rejects a goal while another one runs |
| 42 – 52 | take the lock `busy`, or answer "busy" |
| 53 – 73 | check the plan again, then run step after step; `feedback()` publishes the step number and raises when a cancel was requested |
| 74 – 92 | on failure or cancel: `failed_step`, the sentence in `spoken`, "Still holding ..." when a cup is held; `finally` releases the lock |
| 94 – 103 | `summarize`: the sentence of the place / report steps first, then detections, then arrivals; at most the last two |

`held` is only what the Task Manager remembers after a successful pick step; the hand is not checked
again, and after a failure the cup is not put down.

### Episode 33-2: the step functions (lines 105 – 199)

| Lines | What |
|---|---|
| 106 – 121 | `run_step`: navigate, detect, pick and place go to the functions below; other actions use `do_<action>` of the parent class |
| 123 – 129 | `step_navigate`: with empty hands the arms fold to `transport` first; while a cup is held only the base drives |
| 131 – 146 | `step_detect`: wait up to 10 s for a detection with the label of the target (always fails in this course, see above; lines 142 – 146 are never reached here) |
| 148 – 158 | `step_pick`: PickPlace with `phase="pick"`; on success `held` gets the name of the cup |
| 160 – 169 | `step_place`: PickPlace with `phase="place"` for the cup in `held`; `held` is cleared only after success |
| 171 – 180 | pass the feedback of the skill on, once per new text |
| 183 – 195 | `main`: a multi-threaded executor, because `execute_plan` blocks while callbacks must keep running |

`src/warehouse_lecture/warehouse_lecture/commands/executor.py` (394 lines), the parent class.
It is a node of its own too: the action server `/execute_command` takes one command
(`intent`, `target`, `destination`). The Task Manager calls the same `__init__`, so it serves
both `/execute_command` and `/execute_plan`.

### Episode 33-3: the action server (lines 1 – 132)

| Lines | What |
|---|---|
| 1 – 15 | the action, an example goal, and the eight intents; one command at a time, except `stop` |
| 18 – 46 | imports (action client and action server together); `CommandError`, the one exception for everything that does not work |
| 49 – 57 | action clients: Nav2, the PickPlace skill, MoveIt, both grippers; a `/cmd_vel` publisher for stopping |
| 58 – 70 | the last detections, TF, the locations, the SRDF; `arm_pose_name`, the lock `busy`, `active` and `cancel_flag`; the action server |
| 73 – 81 | `on_goal`: `stop` is always accepted, other goals only while the lock is free; `on_cancel` only sets the flag |
| 83 – 95 | `execute`: `stop` runs `stop_everything` without the lock; other commands take the lock |
| 97 – 109 | `feedback()` publishes, logs and raises on cancel; the command is checked and `do_<intent>` is called |
| 110 – 120 | `CommandError` becomes `Failed: <reason>`; canceled or aborted; `finally` releases the lock |
| 122 – 131 | `stop_everything`: set the flag, cancel the goal of the action being called, publish zero on `/cmd_vel` three times |

- The interlock in line 8 (the base takes `/cmd_vel` only while both arms are in a driving pose) is a
  rule of the simulator bridge of this course (`mobile_openarm_mujoco`), not a function of a real robot.
- `stop` cancels action goals. Tested: `stop` sent 6 s after `go_to entrance`; `stop` succeeded and the
  driving command ended as aborted with the message `cancelled`. A stop while an arm moves was not tested.

### Episode 33-4: calling other actions, arms, driving (lines 133 – 296)

| Lines | What |
|---|---|
| 134 – 163 | `call`: wait for the server (10 s), send the goal, keep the goal handle in `active`, then poll every 0.05 s: cancel flag → cancel the goal and raise `cancelled`; past the timeout → cancel and raise `timed out` |
| 165 – 169 | `wait`: sleep until a future is done or the time is over (no exception) |
| 172 – 195 | `arms_to`: skip when the pose is the one commanded last; a MoveGroup goal with one joint constraint per joint of the SRDF `group_state`; 90 s |
| 197 – 208 | `nav_goal` (x, y, yaw in `map`) and `navigate` (arms to `transport`, then `drive_to`) |
| 210 – 239 | `drive_to`: go; go again after 5 s; then a point 0.6 m short of the goal (only when more than 0.8 m away); 180 s each |
| 241 – 246 | `robot_xy`: `map` → `base_footprint` from TF, or `None` |
| 248 – 259 | `matching_detections`: detections with the label of the target, a position and the same attributes |
| 261 – 288 | `world_state`: the nearest place of the robot, people, cups (`cup_...`), other objects; the same label within 0.5 m counts once |
| 290 – 295 | `narrate`: one sentence from that state |

- `arm_pose_name` is only the name of the pose commanded last; the joints are not read again. After the
  PickPlace skill has moved the arms the Task Manager clears it (task_manager.py, lines 153 and 164).
- The retry and the fallback point of `drive_to` are for people who walk onto the goal. A default start has
  no moving people (`worlds/actors.yaml` is empty; episode 22 added a walking person), so they were not seen at work here.
- Tested: `stop` sent while driving. The log showed `the goal is blocked, retrying after 5 s` and only then
  `go_to failed: cancelled`: the goal was cancelled at once, but the command ended 5 s later.
  A mission also failed once with `Nav2 timed out`; the cause was not found.
- Nothing in this course publishes the labels `person` or `cup_...` (the cup finder of episode 31 publishes
  `parcel_<colour>` in `base_footprint`), so the people and cups of `world_state` stay empty.
  `report` answered `I am at the home position. People seen: 0.`

### Episode 33-5: one function per intent (lines 297 – 394)

| Lines | What |
|---|---|
| 298 – 314 | `do_move_object`: arms to `transport`, then the PickPlace skill with `phase="all"` (900 s); the source is `drinks` when none is given |
| 316 – 318 | `do_go_to`: `navigate`, then `Arrived at ...` |
| 320 – 351 | `do_find`: look at the detections; else drive the patrol waypoints and cancel the drive as soon as the target is seen |
| 353 – 360 | `do_report` and `do_answer`: the sentence of `narrate`; `answer` returns the reply carried by the command when there is one |
| 362 – 375 | `do_arm_pose` (`arms_to`) and `do_gripper` (0.044 open, 0.012 closed, left then right, 15 s each) |
| 378 – 394 | `main`: a multi-threaded executor with six threads (the launch file of this course starts `task_manager`, which has the same `main`) |

Sent one by one to `/execute_command` in a headless test:

| Command | Answer |
|---|---|
| `go_to` info, home | `Arrived at the info desk.`, `Arrived at the home position.` |
| `go_to` without a destination | `Failed: no destination` |
| `arm_pose` hands_up | `Moved the arms to the hands_up pose.` |
| `arm_pose` wave | `Failed: unknown arm pose 'wave' (ready, hands_up, transport, home)` |
| `gripper` close, open | `Closed the grippers.`, `Opened the grippers.` |
| `report`, `answer` at home | `I am at the home position. People seen: 0.` |
| `move_object` cup_yellow to consult_2 | `Moved the yellow cup to consult table 2.` |
| `report` after that | `I am at an unknown place. People seen: 0.` |
| `find` person, cup_yellow | `Failed: could not find ... on the patrol route` |

- `find` cannot succeed in this course: `worlds/locations.yaml` has no patrol waypoints, and nothing publishes
  a matching label. The robot does not move; lines 330 – 346 never ran here.
- Line 311 writes down `transport` after the skill has finished; the joints are not read.
- `gripper` close failed once with `left gripper rejected the goal` (after `go_to`, `arm_pose`, `go_to`);
  it did not happen again in a fresh start and the cause was not found.
