# Episode 3. Reading MJCF: body, joint, geom

A MuJoCo model is an XML file in the MJCF format. This episode reads the MJCF of a 2-link arm and changes it in
two places, opening the viewer after each change.

Needs the virtual environment of episode 2 (`source ~/mujoco_venv/bin/activate`).

## 1. Get the files

```bash
source ~/mujoco_venv/bin/activate
cd ~
git clone https://github.com/PinkWink/mujoco_ros2_steps.git
cp -r mujoco_ros2_steps/lessons/01_mujoco_ros2 arm
cd arm
ls
```

The small examples of parts 1 and 2 are in `lessons/01_mujoco_ros2`. Work in the copy `~/arm`, so the clone stays as it is.
The file of this episode is `two_link_arm.xml` (46 lines; episode 3-1 reads all of it).

## 2. The sections of an MJCF file

Everything is inside one `<mujoco>` element.

| Section | What is in it |
|---|---|
| `compiler`, `option` | Units (radian), timestep, gravity |
| `asset` | Textures and materials |
| `default` | Values shared by many elements, grouped in a `class` |
| `worldbody` | The robot and the things around it: body, joint, geom, camera, light |
| `actuator` | What moves the joints |

## 3. The body tree

```bash
grep -n -E "<body|</body|<joint" two_link_arm.xml
```

- The indentation is the structure: `base_link` contains `link1`, which contains `link2`, which contains `camera_link`.
  A body inside another body hangs on it and moves with it.
- **body**: a frame. Its `pos` is given in the frame of the body around it.
- **joint**: written inside a body; how that body moves against the body around it. `hinge` turns about one axis
  (`axis="0 1 0"` is y). A body without a joint is fixed: `base_link` and `camera_link`.
- **geom**: a shape on a body. What you see and what collides are geoms.

## 4. Open it

```bash
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

- Blue is `link1`, orange is `link2`, the black box is `camera_link`.
- Control panel: two actuators, one for each joint. Move both sliders near the right end: the arm lies down
  forward and the orange link disappears. It went through the floor. This arm collides with nothing.

## 5. Change 1: let link2 collide

```bash
grep -n contype two_link_arm.xml
sed -i 's/class="arm" name="link2_geom"/name="link2_geom"/' two_link_arm.xml
grep -n -o '<geom [^>]*_geom"' two_link_arm.xml
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

- Line 16: geoms of the class `arm` have `contype="0" conaffinity="0"`. Two geoms collide only when the `contype`
  of one and the `conaffinity` of the other have a bit in common. With 0 there is nothing in common.
  (The arm is built that way because its capsules overlap at the joints.)
- Without the class, `link2_geom` uses the defaults 1 and 1, like the floor and the boxes.
- The same slider moves again: the orange link now stops on the floor.

## 6. Change 2: a longer link2

```bash
sed -i 's/0 0 0 0 0 0.25/0 0 0 0 0 0.40/' two_link_arm.xml
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

The link is longer, but the camera box is now in the middle of it: only the geom changed. `camera_link` is a body
of its own, still at `pos="0 0 0.26"`.

```bash
sed -i 's/name="camera_link" pos="0 0 0.26"/name="camera_link" pos="0 0 0.41"/' two_link_arm.xml
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

Now the camera is at the tip. The shape comes from the geom, the place from the `pos` of the body: change both.

To start over: `cp ~/mujoco_ros2_steps/lessons/01_mujoco_ros2/two_link_arm.xml ~/arm/`

## Next

Episode 3-1 reads `two_link_arm.xml` from the first line to the last.
