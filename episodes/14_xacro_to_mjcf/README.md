# Episode 14. From xacro to MJCF

Episode 13 showed the URDF of PL-2M in RViz: a picture without physics. This episode turns that URDF into
a MuJoCo model and puts it on a floor.

In episode 7 the MuJoCo compiler read the URDF and the missing parts were added afterwards. PL-2M needs
too many additions for that, so the package writes the MJCF itself: `build_model` in
`mobile_openarm_mujoco/model.py` reads the URDF and writes

1. the settings: `compiler`, `option` (angle unit, timestep, solver)
2. the world: a floor (or the booth) and the objects
3. the link tree, from `base_footprint` down: a body per link with its joint, inertial and geoms
4. `contact`: the pairs of bodies that must not collide with each other
5. `equality`: the mimic fingers
6. `actuator`: velocity for the wheels, position for the arms and grippers

Needs the workspace of episode 8. `source scripts/env.sh` in the terminal.

## 1. Build and count

```bash
cd ~/mujoco_ros2_steps
git pull
python lessons/02_pl2m_model/build_pl2m.py
```

```
model       /tmp/pl2m/warehouse.xml
bodies      47
joints      21 {'free': 1, 'hinge': 16, 'slide': 4}
geoms       visual 45, collision 32
actuators   18 {'velocity': 2, 'position': 16}
equality    2   contact excludes 110
cameras     ['left_wrist_camera', 'right_wrist_camera', 'head_camera', 'base_camera']
mass        90.2 kg
```

- 47 bodies: one per URDF link.
- 16 hinge joints (2 wheels, 14 arm joints) and 4 slide joints (the fingers) are the 20 moving joints of
  episode 13. The free joint lets the whole robot move in the world; without it the wheels could not
  drive it anywhere.
- 18 actuators: the two mimic fingers have none, an equality ties each to its partner.

The example builds the robot on an empty floor (`empty_world.yaml`), without the booth.

## 2. The files

```bash
ls /tmp/pl2m | tail -6
grep "<velocity" /tmp/pl2m/warehouse.xml
```

`warehouse.xml` is the MJCF (the package uses this name whatever the world). The expanded URDF is kept next
to it, and the meshes are converted to `.obj`.

The wheel actuators are velocity actuators: `ctrl` is the angular velocity of the wheel, up to 8 rad/s, with
at most 18 N·m. The values come from `src/mobile_openarm_mujoco/config/mujoco.yaml`.

## 3. In the viewer

```bash
python lessons/02_pl2m_model/build_pl2m.py --viewer
```

The robot stands on its two wheels and four casters. Open **Control** on the right: 18 sliders, the first
two are the wheels.

- Raise `left_motor`: only the left wheel turns and the robot pivots about the right one. Friction between
  wheel and floor moves the robot, unlike the sliders of episode 13.
- **Clear all** sets every control to 0.
- Raise `openarm_left_joint4_position`: the position actuator drives the left elbow to that angle.

Close the window with **Quit** (File section).

## 4. The collision shapes

```bash
python lessons/02_pl2m_model/build_pl2m.py --viewer --collision
```

The example paints the collision shapes green and hides the visual ones. In the model they are
transparent.

| Part | Collision shape |
|---|---|
| base, adapter plate | box |
| casters | sphere |
| wheels | ellipsoid (rolls on one contact point; a cylinder would touch along a line) |
| column, arms, hands, lidar | simplified mesh |

MuJoCo computes contacts with these shapes only. Visual geoms are in group 2, collision geoms in group 1,
the floor and the objects in group 0. The lidar rays of the bridge look at group 0 only.

## 5. Reading the code: model.py (episodes 14-1 to 14-4)

`src/mobile_openarm_mujoco/mobile_openarm_mujoco/model.py`, 599 lines.

| Episode | Lines | What |
|---|---|---|
| 14-1 | 1 – 89 | small helpers (`share`, `vector`, `numbers`, `origin`), the five yaml files, `rotation` |
| 14-2 | 90 – 248 | `build_model`: arguments, `compiler`, `option`, defaults, the world, objects, actors |
| 14-3 | 249 – 445 | `geometry` and `link` (the walk down the link tree), contact excludes, equality, actuators |
| 14-4 | 446 – 599 | `Physics`: `step` (differential drive, odometry), `scan` (lidar), `pose` |

Things worth remembering:

- `compiler eulerseq="XYZ"` makes MuJoCo read Euler angles the way URDF writes `rpy`, so origins are
  copied as they are. `fusestatic="false"` keeps one body per link.
- URDF sizes are full lengths, MJCF sizes are half lengths (`box`, `cylinder`).
- Visual geoms: group 2, `contype 0`. Collision geoms: group 1, `contype 2`, transparent.
  World geoms and objects: group 0, `contype 1`.
- Meshes are converted to `.obj` once, with the scale baked into the vertices (the right arm uses
  mirrored meshes of the left one).
- Casters slide instead of rolling (friction 0.002); the wheels are ellipsoids with friction 1.2.
- The gripper force is the smaller of the URDF effort (333) and `gripper.max_force` (30 N).
- `Physics.step()` advances 5 simulation steps (0.01 s), limits the acceleration of the base, and
  computes odometry from the wheel angles, like an encoder: it drifts when a wheel slips.
- `Physics.scan()` casts 360 rays with `mj_multiRay` at geom group 0 only: an ideal lidar without
  noise that does not see the robot itself.
