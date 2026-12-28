# Episode 32. Advanced 2: picking with the position the camera found

The same transport as in episode 30, but the position of the cup now comes from the camera
(episode 31) instead of the simulator. Then two cases that do not go well: an arm in the way, and a
cup in the hand.

Needs the workspace of episode 8 with the code of episode 31. `source scripts/env.sh` in both
terminals.

## 1. Start with `locate:=vision`

Terminal 1:

```bash
CUP_FINDER_DEBUG=$HOME/cups ./scripts/robotworld start rviz:=false \
  camera_handler:=warehouse_lecture.vision.cup_finder:CupPipeline locate:=vision
```

`locate` says where object positions come from: `truth` (the default, the simulator) or `vision`
(the camera).

## 2. Carry a cup

Terminal 2:

```bash
python lessons/07_nav_pick_place/transport.py pink | tee carry.log
grep -A1 locate carry.log
```

```
   [ 25.8s] locate         at map (+7.57, -2.24,  +93deg)  driven  3.03 m
            cup_pink at dx=0.512 dy=+0.097 z=0.795
...
<< SUCCEEDED success=True phase_reached=done 132s: cup_pink placed at (6.14, -4.33, 0.765), 0.6 cm from the slot
```

Driving and docking are the same as before. After docking the head camera looks, and the arm goes to
what it found. The numbers of `locate` are relative to the robot, so the few centimetres the robot
stands off the middle line are already in them.

**What changed and what did not.** Only the position of the cup comes from the camera. Which arm to
use, which slot is free, and whether the pick and the place succeeded are still decided with what the
simulator knows (episodes 30-1 and 30-3), and so are the table and the cups in the planning scene
(episode 26).

## 3. An arm in the way

```bash
./scripts/robotworld goal 7.65 -2.82 1.5708
python lessons/06_pick_place/dock_only.py drinks
python lessons/08_vision/cup_check.py
python lessons/05_moveit/ee_control.py pose left 0.42 0.00 0.92
python lessons/08_vision/cup_check.py
```

With the left hand over the cups, the cup under the arm is found badly (in the video the error of the
blue cup goes from 2.9 to 9.8 mm) or not at all (`not seen`), depending on how much of it is still
visible. Look at `~/cups/found.png`. The arm hides its own camera while it works; that is why the skill
looks once before the arm moves and then trusts that position.

## 4. A cup in the hand

```bash
python lessons/05_moveit/ee_control.py named both transport
python lessons/06_pick_place/dock_only.py drinks --back
python lessons/06_pick_place/pick_then_place.py yellow --only pick
python lessons/08_vision/cup_check.py
python lessons/06_pick_place/pick_then_place.py yellow --only place
```

While the robot holds the cup, the finder sees no cup: the cup is at the lower edge of the picture,
half out of view and behind the fingers. Whether the cup is still in the hand on the way cannot be told
from this camera; the code relies on where the fingers stopped.

## What is simulated here

The colour and depth pictures are rendered by MuJoCo and the depth is ideal. With a real depth camera
the numbers of this episode get worse.

Stop the launch with Ctrl+C in terminal 1.

## Reading the code (episode 32-1)

No new file: the episode follows one word, `locate:=vision`, through four files read before.

| Where | Lines | What happens |
|---|---|---|
| `mobile_openarm_bringup/launch/warehouse.launch.py` | 346 – 349, 223 – 231 | the argument `locate` becomes a parameter of the PickPlace server |
| `warehouse_skills/pick_place_server.py` | 56, 63 – 67, 149 – 158 | both locators exist; `locate_object` asks the one the parameter names |
| `warehouse_lecture/vision/cup_finder.py` | 118 – 129 | the cup finder publishes label and position on `/vision/detections` |
| `warehouse_skills/locate.py` | 63 – 114 | `VisionLocator` waits for a picture taken after the question and returns three numbers |
| `warehouse_skills/pick_place_server.py` | 314 – 321, 203 – 209 | `do_pick` asks once after docking and hands the answer to `grasp` |

Both locators answer in the same form, `(dx, dy, dz)` in `base_footprint`, so not one line of the
grasping code changes.

What is not exchanged: choosing the arm (`object_offset`), choosing a free slot (`free_slot_offset`)
and checking the result call `self.truth` directly, and the planning scene is filled by `scene.py`.
Doing those with a camera too would need all cups to be watched all the time and the occlusion of
section 3 to be solved; this course stops before that.
