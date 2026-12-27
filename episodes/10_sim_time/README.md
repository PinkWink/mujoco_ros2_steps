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

## Next

Episode 10-1 reads the second half of `minimal_bridge.py`: the loop.
