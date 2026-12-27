# Episode 7. From URDF to MJCF

ROS describes a robot in URDF, MuJoCo uses MJCF. This episode loads the arm of episode 3, written as a URDF, into
MuJoCo, adds what a URDF does not have, and saves the result as MJCF.

Needs the virtual environment of episode 2 and the working copy `~/arm` of episode 3 (the two files of this
episode are already in it).

```bash
source ~/mujoco_venv/bin/activate
cd ~/arm
ls two_link_arm.urdf urdf_to_mjcf.py
```

## 1. What each format describes

| | URDF | MJCF |
|---|---|---|
| Links and joints | yes | yes (bodies inside bodies) |
| Shapes and mass | yes | yes |
| Floor and light | no | yes |
| Actuators | no | yes |
| Cameras and sensors | no | yes |
| Physics options such as the timestep | no | yes |

```bash
grep -c "" two_link_arm.xml two_link_arm.urdf        # 46 and 106 lines for the same arm
grep -n "<link \|<joint " two_link_arm.urdf          # 5 links, 4 joints (2 of them fixed)
```

## 2. The plain URDF in MuJoCo

```bash
python urdf_to_mjcf.py --raw
```

```
[two_link_arm.urdf as a plain URDF]
  body     3: ['world', 'link1', 'link2']
  joint    2: ['joint1', 'joint2']
  geom     3   (contact on: 3)
  actuator 0: []
  camera   0: []
  mass     0.70 kg
```

- Five links became three bodies: MuJoCo merges a link on a fixed joint into its parent.
- No actuator and no camera: the URDF has none.

## 3. Convert

```bash
python urdf_to_mjcf.py
```

```
[two_link_arm.urdf -> two_link_arm_from_urdf.xml]
  body     6: ['world', 'base_link', 'link1', 'link2', 'camera_link', 'camera_optical_frame']
  joint    2: ['joint1', 'joint2']
  geom     10   (contact on: 6)
  actuator 2: ['joint1_pos', 'joint2_pos']
  camera   1: ['tip_camera']
  mass     1.17 kg
  saved    /home/student/arm/two_link_arm_from_urdf.xml
```

What the script does:

| | |
|---|---|
| `<mujoco>` tag in the URDF | `fusestatic="false"` keeps the links on fixed joints, `discardvisual="false"` keeps the visual shapes |
| Collision shapes | moved to group 3: they still collide, the viewer does not draw them |
| Exclude | no contact between `base_link` and `link1` (without it the arm stops at 0.24 rad) |
| World | a floor, a light, two boxes |
| Camera | `tip_camera` on `camera_optical_frame` |
| Actuators | a position actuator for every joint, the range from the `<limit>` of the URDF |

The mass grows from 0.70 to 1.17 kg: `base_link` has no `<inertial>`, so MuJoCo computes 0.47 kg from its cylinder.
The base is fixed to the world, so this does not change the motion.

```bash
grep -n "floor\|light\|camera \|exclude\|general" two_link_arm_from_urdf.xml | cut -c 1-95
```

The actuators are saved as `<general>`: `<position>` is a short form of it, and `gainprm` is `kp`.

## 4. The viewer

```bash
python -m mujoco.viewer --mjcf=two_link_arm_from_urdf.xml
```

Open Control and move `joint1_pos`: the arm moves like the arm of episode 4. The links are cylinders here (URDF
has no capsule), and the floor is plain grey.

## 5. Code: two_link_arm.urdf (episode 7-1)

| Lines | What |
|---|---|
| 1 - 14 | The header, the `<mujoco>` tag (read by MuJoCo only), the materials |
| 16 - 61 | `base_link`, `link1`, `link2`: `<visual>` and `<collision>` are separate shapes, `<inertial>` gives mass and inertia directly |
| 63 - 75 | `camera_link` (no collision) and `camera_optical_frame`, an empty link that names a frame: z forward, x right, y down |
| 77 - 93 | `joint1`, `joint2`: `<parent>`, `<child>`, `<origin>`, `<axis>`, `<limit>`, `<dynamics damping>` |
| 95 - 106 | Two fixed joints that attach the camera; the optical frame is turned -90 degrees about z |

## 6. Code: urdf_to_mjcf.py (episode 7-2)

| Lines | What |
|---|---|
| 1 - 19 | What the script does, the imports, the paths next to the script, `KP` |
| 22 - 32 | `build`: `mujoco.MjSpec.from_file` reads the URDF, timestep, collision shapes to group 3, the exclude |
| 34 - 44 | `build`: light, floor, boxes, and the camera (`quat=[0, 1, 0, 0]` turns the optical frame 180 degrees about x) |
| 46 - 51 | `build`: `add_actuator` + `set_to_position` for every joint, `spec.compile()` |
| 54 - 62 | `report`: counts and names from the `MjModel` |
| 65 - 80 | `main`: `--raw` loads the URDF without its `<mujoco>` tag; otherwise build, report, `spec.to_xml()` |

## Next

This is the end of part 1. Episode 8 prepares ROS 2 for part 2.
