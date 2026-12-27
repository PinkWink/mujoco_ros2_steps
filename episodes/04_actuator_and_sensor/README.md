# Episode 4. Actuators and sensors

The arm of episode 3 has two position actuators. This episode looks at how such an actuator pushes a joint,
lowers its `kp` to see the arm sag, and then reads angles, torques and a position through sensors.

Needs the virtual environment of episode 2 and the working copy `~/arm` of episode 3.

```bash
source ~/mujoco_venv/bin/activate
cd ~/arm
cp ~/mujoco_ros2_steps/lessons/01_mujoco_ros2/two_link_arm.xml .     # undo the changes of episode 3
```

## 1. The actuator section

```bash
grep -n -A3 "<actuator" two_link_arm.xml
```

- Two `position` actuators, one on each joint.
- `ctrlrange`: the range of the target angle (rad). `kp`: 30 for joint1, 20 for joint2.

A position actuator applies

```
torque = kp * (target angle - angle now)
```

The target angle is what you write into `ctrl`. Holding a leaning arm against gravity needs a torque, and this
torque only exists while the angle is off the target. So the arm stops a little past the target, on the side
gravity pulls to. The smaller `kp`, the larger that difference.

## 2. kp 30 and kp 5 in the viewer

```bash
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

Control panel: move the `joint1_pos` slider to about 0.83. The arm leans forward and stops. Quit the viewer.

```bash
sed -i 's/kp="[0-9]*"/kp="5"/' two_link_arm.xml
grep -n kp= two_link_arm.xml
python -m mujoco.viewer --mjcf=two_link_arm.xml
```

The same slider move: the arm stops clearly lower. Same target, different resting place.

```bash
cp ~/mujoco_ros2_steps/lessons/01_mujoco_ros2/two_link_arm.xml .     # kp back to 30 and 20
```

## 3. A file with sensors

```bash
tail -n 15 two_link_arm_sensors.xml
```

- `<include file="two_link_arm.xml"/>` pastes the other file in. The arm is not written again; this file only adds
  the `<sensor>` section.
- `jointpos`: joint angle. `jointvel`: joint speed. `actuatorfrc`: the torque of an actuator.
  `framepos`: the position of a body in the world, here the arm tip `camera_link`.

## 4. Read the sensors

```bash
python read_sensors.py --target 0.83 0
python read_sensors.py --target 0.83 0 --kp 5
python read_sensors.py --target 0.83 0 --kp 200
python read_sensors.py --target 0.83 0 --kp 5000
```

The script sets the targets, steps the simulation for 3 seconds and prints every sensor. Seven sensors give nine
numbers (a position is three). MuJoCo writes them into `data.sensordata` on every step.

| kp | joint1 angle | difference | joint1 torque |
|---|---|---|---|
| 30 (file) | 0.879 | -0.049 | -1.47 = 30 x -0.049 |
| 5 | 1.184 | -0.354 | -1.77 = 5 x -0.354 |
| 200 | 0.837 | -0.007 | -1.40 |
| 5000 | unstable | | |

- The weight to hold is about the same, so a smaller `kp` needs a larger difference.
- `--kp` sets both actuators, so with 5 joint2 sags too (0.077 rad).
- With 5000 MuJoCo prints `WARNING: Nan, Inf or huge value in QACC ... The simulation is unstable` and resets
  the simulation; that is why every number is 0. It also writes the warning to `MUJOCO_LOG.TXT` in the current
  folder. `kp` is a choice between sag and stability.

## Next

Episode 5 uses the Python API directly: `MjModel`, `MjData` and `mj_step`.
