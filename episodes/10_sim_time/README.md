# Episode 10. Simulation time: /clock and use_sim_time

There are two clocks: the clock of the PC, and the clock of the simulation (`data.time` of MuJoCo, which advances
by one timestep per `mj_step`). The bridge publishes the simulation time on `/clock` at every step. A ROS 2 node
reads the clock of the PC, unless its parameter `use_sim_time` is true: then its clock is whatever arrives on
`/clock`.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. /clock

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
python lessons/01_mujoco_ros2/minimal_bridge.py           # no viewer this time
```

Terminal 2:

```bash
ros2 topic echo /clock --once        # the simulation time since the bridge started
ros2 topic hz /clock                 # average rate: 500   (timestep 0.002 s: once per step)   Ctrl+C
```

## 2. use_sim_time

```bash
ros2 param get /minimal_bridge use_sim_time                     # Boolean value is: True
ros2 topic echo /joint_states --once --field header.stamp       # simulation time, not the time of the PC
```

## 3. Keeping real time

Computing a step takes far less than 0.002 s (episode 5: two seconds of simulation were over at once). After
every step the bridge compares with the clock of the PC and sleeps for as long as it is ahead, so one second of
simulation takes one second. Episode 10-1 reads that code.

## 4. The clock of a node

`sim_time_check.py` prints the clock of its node once per second of the PC.

```bash
python lessons/01_mujoco_ros2/sim_time_check.py
# use_sim_time = False
# PC   1 s    node clock   1798383610.422 s        the clock of the PC (seconds since 1970)
```

```bash
python lessons/01_mujoco_ros2/sim_time_check.py --ros-args -p use_sim_time:=true
# use_sim_time = True
# PC   1 s    node clock           93.422 s        simulation time
# PC   2 s    node clock           94.422 s        one second per second: the bridge keeps real time
```

While it runs:

- Stop the bridge in terminal 1 (Ctrl+C): the node clock stands still. Without `/clock` its time does not
  advance, and a timer that waits on this clock waits too.
- Start the bridge again: the node clock jumps back to about 0. A new simulation starts at 0, so time can go
  backwards when a simulation is restarted.

All nodes that work with a simulation need the same setting, or their times do not match.

## 5. Code: minimal_bridge.py, the loop (episode 10-1)

`lessons/01_mujoco_ros2/minimal_bridge.py`, lines 90 - 142 of 142.

| Lines | What |
|---|---|
| 90 - 97 | `publish_camera`: `update_scene`, `render`, an `Image` message (`rgb8`, `step = width * 3`, the array as bytes) |
| 99 - 106 | `spin`: 1. `mj_step`, 2. `data.time` to `/clock` |
| 107 - 111 | 3. joint states and TF when `t >= next_joint` (50 Hz), 4. the camera when `t >= next_camera` (5 Hz), 5. `rclpy.spin_once(timeout_sec=0)` delivers a waiting `/cmd` |
| 112 - 116 | `viewer.sync()`, then 6. `lag = wall0 + t - time.monotonic()`: sleep while ahead of the PC clock, never when behind |
| 119 - 138 | `main`: the options; `SignalHandlerOptions.NO` turns Ctrl+C into `KeyboardInterrupt`; at the end the viewer and the renderer are closed before the node |

The periods are counted in simulation time. A command comes in between two steps, never inside one.

## Next

Episode 11 leaves the TF to `robot_state_publisher` and looks at the arm in RViz.
