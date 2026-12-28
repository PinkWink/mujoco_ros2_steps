# Episode 30. Carrying a cup across the booth

The pieces of the last episodes in one go: drive to the drinks stand, dock, pick the pink cup, carry it
to consult table 2, dock again and put it down. One command.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld build
./scripts/robotworld start rviz:=false
```

(`build` once, because a comment in the action definition changed.)

## 2. The action

Terminal 2:

```bash
ros2 interface show warehouse_interfaces/action/PickPlace
```

```
string object            # a name (cup_pink) or a colour (pink|blue|yellow)
string from_station      # a station name of locations.yaml
string to_station
string arm               # left | right | empty = automatic
string phase             # '' or all: everything | pick: ... | place: ...
---
bool success
string message
string phase_reached
float32 duration_s
---
string phase             # navigate_pick | locate | pre_grasp | grasp | lift | carry | navigate_place | place | retreat
float32 progress         # 0..1
string detail
```

The goal says what, from where, to where. The feedback is the line by line progress the examples of
episodes 27 to 29 printed.

## 3. Carry

```bash
python lessons/07_nav_pick_place/transport.py pink
```

or, the same action from the command line: `./scripts/robotworld pick pink drinks consult_2`.

| What happens | Seen before in |
|---|---|
| Nav2 to the pre-dock pose of the drinks stand | episodes 21, 22 |
| docking on markers 0 and 1 | episode 29 |
| locate, pre-grasp, grasp, lift | episodes 24, 25, 27 |
| carry pose (the cup is attached in the planning scene), back out, Nav2 to consult table 2 | episode 26 |
| docking on markers 4 and 5, free slot, lower, release, retreat | episode 28 |

At the end the example prints how long every phase took and how far the robot drove in it:

```
<< SUCCEEDED success=True phase_reached=done 136s: cup_pink placed at (6.14, -4.31, 0.765), 1.7 cm from the slot
   phase            start   time  driven
   navigate_pick     1.2   14.7   2.42 m
   dock             15.9    9.7   0.63 m
   pre_grasp        25.7    9.2   0.00 m
   grasp            34.9    4.1   0.00 m
   lift             39.0    3.7   0.00 m
   carry            42.7   12.7   0.81 m
   navigate_place   55.4   40.7   3.45 m
   dock             96.1    9.0   0.57 m
   place           105.1    9.8   0.00 m
   retreat         114.9   20.7   0.79 m
   total                   135.5   8.67 m
```

Most of the time is driving; the accuracy comes from docking and the arm. Your times depend on how fast
your PC runs the simulation.

As in episodes 27 and 28, the position of the cup, the choice of a free slot and the `cm from the slot`
at the end use what the simulator knows. Episode 31 starts replacing that with a camera.

Stop the launch with Ctrl+C in terminal 1.
