# Episode 28. Placing a cup

This episode continues where episode 27 stopped: the robot holds the pink cup in its left hand in front
of the drinks stand. Putting it down starts with one decision: where.

## 1. A free slot

Every table has fixed slots. The drinks stand has three: the middle, and 15 cm to the left and to the
right of it. The skill looks at the slots on the side of the arm that holds the cup first (left arm:
left slot, then the middle) and takes the first one that no other cup is closer to than 9 cm. The
positions of the other cups are, again, what the simulator knows.

## 2. Place

If the launch of episode 27 was stopped in between, get back to that state first: start it again and
pick the cup (`source scripts/env.sh` in both terminals).

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
./scripts/robotworld start spawn:=drinks rviz:=false
```

Terminal 2:

```bash
python lessons/06_pick_place/pick_then_place.py pink --only pick
```

Now the place step. Terminal 2:

```bash
python lessons/06_pick_place/pick_then_place.py pink --only place
```

```
   [ 13.6s dock          ] docked: plane dx=0.430, axis dy=+0.030 (lateral residual +0.030)
   [ 13.6s place         ] slot at dx=0.490 dy=+0.180; planning to pre-place
   [ 15.4s place         ] lowering
   [ 18.7s place         ] released
   [ 21.4s retreat       ] back to transport
<< SUCCEEDED success=True phase_reached=done 40s: cup_pink placed at (7.47, -1.75, 0.795), 2.9 cm from the slot
```

- The robot docks again, with the cup in the hand.
- The hand goes to a point behind and above the slot, on a straight line over the slot and straight
  down. The cup is let go 4 mm above the table.
- The gripper opens, the cup is detached in the planning scene, and the hand is pulled back, not
  lifted: the fingers are beside the cup.
- `dy=+0.180` is the left slot (0.15) plus the 3 cm the robot stands off the middle.
- The `2.9 cm from the slot` at the end is measured with the cup position the simulator knows.

## 3. The planning scene

```bash
python lessons/05_moveit/scene_check.py list
```

Twelve world objects again and nothing attached: the cup is an obstacle again, at its new place.

Stop the launch with Ctrl+C in terminal 1.
