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
