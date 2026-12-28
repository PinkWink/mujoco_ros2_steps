# Episode 31. Advanced 1: finding the cups with the depth camera

Since episode 27 the positions of the cups came from the simulator. From here on a camera finds them:
the colour picture and the depth picture of the head camera, turned into a position the arm can use.

Needs the workspace of episode 8, with the new code:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld build
```

`source scripts/env.sh` in both terminals.

## 1. Start with the cup finder

Terminal 1:

```bash
CUP_FINDER_DEBUG=$HOME/cups ./scripts/robotworld start spawn:=drinks rviz:=false \
  camera_handler:=warehouse_lecture.vision.cup_finder:CupPipeline
```

`camera_handler` chooses the code that processes the camera pictures inside the simulator (episode
30-5). `CupPipeline` is the marker detector for docking plus the cup finder. `CUP_FINDER_DEBUG` makes
the finder save what it sees to that folder: `rgb.png`, `depth.png`, `found.png`.

## 2. Dock, then look

Terminal 2:

```bash
python lessons/06_pick_place/dock_only.py drinks
python lessons/08_vision/cup_check.py
```

```
picture of head_camera: 3 cup(s) found   (x forward, y left, z up, in base_footprint)
   pink   camera  x=0.512 y=+0.151 z=0.794   truth  x=0.513 y=+0.150 z=0.795   error  1.4 mm
   blue   camera  x=0.516 y=-0.000 z=0.797   truth  x=0.513 y=-0.000 z=0.795   error  3.2 mm
   yellow camera  x=0.512 y=-0.150 z=0.796   truth  x=0.513 y=-0.150 z=0.795   error  1.8 mm
```

`camera` is what the finder got from the pictures. `truth` is what the simulator knows; it is printed
to check the result and is not used for finding.

Open the three pictures in `~/cups` to see what the camera saw.

## 3. How a cup is found

1. **Colour.** Pixels inside the HSV range of the cup colour. Colour alone is not enough: the arm of a
   person behind the stand is the same blue as the blue cup, and the pink cup stands on a pink table.
2. **Distance.** Every pixel becomes a 3D point; only points within 0.8 m in front of the robot and at
   about table height are kept. The blue arm is gone.
3. **Blob.** Among the connected blobs only one that stands up at least 3 cm counts. Flat patches of the
   table top are gone.
4. **Position.** The middle pixel of the blob and its depth, with the intrinsics `K`, give a point in
   the camera frame; the mounting of the camera on the robot turns it into `base_footprint`. The same
   computation as for the markers in episode 29-1.

What the finder knows beforehand: the colour ranges, the size of a cup, the region where a cup can be,
and the camera (K and mounting). Not where the cups are.

## 4. Too far away

```bash
python lessons/06_pick_place/dock_only.py drinks --back
python lessons/08_vision/cup_check.py
```

```
picture of the camera: 0 cup(s) found
   pink   camera  not seen                      truth  x=1.263 y=+0.150 z=0.795
```

The cups are still in the picture; they are outside the 0.8 m rule. The rule is narrow on purpose, so
that things further back cannot be taken for a cup. That is why the robot docks first and looks then.

## What is simulated here

The colour and depth pictures are rendered by MuJoCo. The depth is ideal: no noise, no holes. A real
depth camera has both, and errors of centimetres rather than millimetres are to be expected.

Stop the launch with Ctrl+C in terminal 1.

## Reading the code (episode 31-1)

| Episode | File | Lines | What |
|---|---|---|---|
| 31-1 | `src/warehouse_lecture/warehouse_lecture/vision/cup_finder.py` | 148 | the cup finder |

- `points_in_base` turns every pixel into a 3D point: `K⁻¹ · (u, v, 1)` is the direction of the pixel,
  times the depth it is the point in the camera frame, and the mounting of the camera takes it to
  `base_footprint`.
- `find_cups` builds a mask for each colour (HSV range and inside `REACH`), groups it into connected
  blobs and takes the largest one that stands up at least 3 cm.
- The camera sees the surface of the cup. The centre is half a diameter further along the same ray; the
  height is the highest point of the blob (the rim) minus half the cup height.
- `floor_from_optical` adds 2 cm to the height: in the simulator the body called `base_footprint` rides
  2 cm above the floor, and heights on a table are used from the floor.
- `CupFinder` has the same three steps as the marker detector of episode 29-1 and publishes
  `/vision/detections` with the label `parcel_<colour>`. `CupPipeline` is the marker detector and the
  cup finder together, because there is only one `camera_handler`.
